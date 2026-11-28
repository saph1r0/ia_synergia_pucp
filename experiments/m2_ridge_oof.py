"""
M2 (Sophia) · Predicciones del mejor ridge (M1) para los modelos residuales y el ensamble.
=========================================================================================
Ridge M1: por (hora evaluada, píxel), GFS t−2..t+2, λ=10 para RH y T, λ=100 para U y V.

Para que LightGBM y la U-Net aprendan el residuo REAL del ridge, las predicciones del ridge sobre
su propio train se hacen por cross-fitting: el train de cada contexto se parte en bloques de
BLOQUE_DIAS días y cada bloque se predice con un ridge ajustado sin ese bloque (± EMB_H horas).

Contextos: F1, F2, F3 (train del fold → val del fold) y 'final' (todo el train → test).
Guarda experiments/oof/ridge_M1.npz con, para cada contexto c:
    {c}_trn_idx, {c}_trn_P   predicción cross-fit en las horas evaluadas del train del contexto
    {c}_val_idx, {c}_val_P   predicción en val (F1–F3) o test ('final'), ridge ajustado con todo su train
y además oof_idx/oof_P (val de F1–F3 juntos) para el ensamble y D12.
Uso: python experiments/m2_ridge_oof.py
"""
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from fase2_validacion import fit_mos, pred_mos  # noqa: E402

LAGS = (-2, -1, 0, 1, 2)
LAM = {"RH": 10.0, "T": 10.0, "U": 100.0, "V": 100.0}
BLOQUE_DIAS = 7
EMB_H = 24
SALIDA = os.path.join(AQUI, "oof", "ridge_M1.npz")


HORAS = list(D.EVAL_H)          # --todas-horas: las 24 horas (más datos para la U-Net)


def _fit(Y, F, h, lam):
    """Igual que fase2_validacion.fit_mos, pero para las horas de HORAS."""
    out = {}
    for k in HORAS:
        m = h == k; Fk, Yk = F[m].astype(np.float64), Y[m].astype(np.float64)
        mu, sd = Fk.mean(0), Fk.std(0) + 1e-6
        Z = np.concatenate([np.ones(Fk.shape[:-1] + (1,)), (Fk - mu) / sd], -1)
        A = np.einsum("nijp,nijq->ijpq", Z, Z)
        A += lam * np.eye(Z.shape[-1])[None, None] * np.r_[0, np.ones(Z.shape[-1] - 1)][None, None, :, None]
        out[k] = (np.linalg.solve(A, np.einsum("nijp,nijv->ijpv", Z, Yk)), mu, sd)
    return out


def _pred(M, F, h):
    P = np.empty(F.shape[:3] + (4,), np.float32)
    for k in HORAS:
        m = h == k
        if m.any():
            beta, mu, sd = M[k]
            Z = np.concatenate([np.ones(F[m].shape[:-1] + (1,)), (F[m] - mu) / sd], -1)
            P[m] = np.einsum("nijq,ijqv->nijv", Z, beta)
    return P


def ridge_fit_predict(Ya, Xa, ha, Xb, hb):
    """Ajusta el ridge M1 (λ por variable) y predice Xb. RH recortada a [0, 100]."""
    P = np.empty(Xb.shape[:3] + (4,), np.float32)
    for lam in sorted(set(LAM.values())):
        cols = [k for k, v in enumerate(D.VARS) if LAM[v] == lam]
        if HORAS == list(D.EVAL_H):            # camino original (idéntico a la submission #1)
            P[..., cols] = pred_mos(fit_mos(Ya, Xa, ha, lam=lam), Xb, hb)[..., cols]
        else:
            P[..., cols] = _pred(_fit(Ya, Xa, ha, lam), Xb, hb)[..., cols]
    P[..., 0] = np.clip(P[..., 0], 0, 100)
    return P


def cross_fit(X, Y, h, t):
    """Predicción fuera de bloque sobre (X, Y): bloques de BLOQUE_DIAS días con embargo EMB_H."""
    ts = pd.to_datetime(t, format="%Y%m%d%H")
    b = np.asarray((ts - ts.min()) / pd.Timedelta(days=BLOQUE_DIAS)).astype(int)
    P = np.empty_like(Y)
    for k in np.unique(b):
        en = b == k
        ini, fin = ts[en].min(), ts[en].max()
        lejos = np.asarray((ts < ini - pd.Timedelta(hours=EMB_H)) | (ts > fin + pd.Timedelta(hours=EMB_H)))
        P[en] = ridge_fit_predict(Y[lejos], X[lejos], h[lejos], X[en], h[en])
    return P


def main():
    global HORAS, SALIDA
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--todas-horas", action="store_true")
    if ap.parse_args().todas_horas:
        HORAS = list(range(24)); SALIDA = SALIDA.replace(".npz", "_24h.npz")
    d = D.cargar()
    kw = dict(features=("gfs_ventana",), lags=LAGS, normalizar=False, solo_eval=HORAS == list(D.EVAL_H))
    out, filas = {}, []
    contextos = [(f["nombre"], f) for f in D.folds()] + [("final", None)]
    for nombre, f in contextos:
        Xa, Ya, ma = D.pedir("train", fold=f, **kw)
        ha, ta = ma["hora_utc"].to_numpy(), ma["time"].to_numpy()
        Pcf = cross_fit(Xa, Ya, ha, ta)
        Pin = ridge_fit_predict(Ya, Xa, ha, Xa, ha)               # in-sample, solo para comparar
        if f is not None:
            Xv, Yv, mv = D.pedir("val", fold=f, **kw)
        else:
            Xv, Yv, mv = D.pedir("test", **kw)
        Pv = ridge_fit_predict(Ya, Xa, ha, Xv, mv["hora_utc"].to_numpy())
        out[f"{nombre}_trn_idx"], out[f"{nombre}_trn_P"] = ma["idx"].to_numpy(), Pcf
        out[f"{nombre}_val_idx"], out[f"{nombre}_val_P"] = mv["idx"].to_numpy(), Pv
        fila = {"contexto": nombre,
                "train in-sample": D.score(Pin, Ya)["score_oficial"],
                "train cross-fit": D.score(Pcf, Ya)["score_oficial"]}
        if Yv is not None:
            ev = np.isin(mv["hora_utc"].to_numpy(), D.EVAL_H)            # se puntúa solo en horas evaluadas
            Pv_, Yv_ = Pv[ev], Yv[ev]
            fila["val"] = D.score(Pv_, Yv_)["score_oficial"]
            fila.update({f"val_rmse_{v}": D.score(Pv_, Yv_)[f"rmse_{v}"] for v in D.VARS})
        filas.append(fila)
        print(fila)
    out["oof_idx"] = np.concatenate([out[f"F{k}_val_idx"] for k in (1, 2, 3)])
    out["oof_P"] = np.concatenate([out[f"F{k}_val_P"] for k in (1, 2, 3)])
    out["test_idx"], out["test_P"] = out["final_val_idx"], out["final_val_P"]
    np.savez_compressed(SALIDA, **out)
    R = pd.DataFrame(filas).set_index("contexto")
    print("\n" + R.round(4).to_string())
    cv = R.loc[["F1", "F2", "F3"], "val"]
    print(f"\nCV ridge M1 = {cv.mean():.4f} ± {cv.std():.4f} | F3 {cv['F3']:.4f}")
    print(f"Guardado {SALIDA}")
    # sanidad del test
    Pt = D.recorte_fisico(out["test_P"])
    print("test: RH media por mes",
          pd.Series(Pt[..., 0].mean((1, 2)), index=pd.to_datetime(d["tte"][out["test_idx"]], format="%Y%m%d%H").month)
          .groupby(level=0).mean().round(2).to_dict())


if __name__ == "__main__":
    main()
