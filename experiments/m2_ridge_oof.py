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
VIDA_MEDIA = None               # --vida-media N: peso 0.5**(días de distancia / N) (el clima cambia con la estación)


def pesos_recencia(t, ref):
    """Peso de cada hora de `t` según su distancia en días a `ref`. None si no hay vida media."""
    if VIDA_MEDIA is None:
        return None
    ts = pd.to_datetime(np.asarray(t, dtype=str), format="%Y%m%d%H")
    dist = np.abs(np.asarray((ts - ref) / pd.Timedelta(days=1), dtype=np.float64))
    return 0.5 ** (dist / VIDA_MEDIA)


def _fit(Y, F, h, lam, w=None):
    """Igual que fase2_validacion.fit_mos, pero para las horas de HORAS y con pesos opcionales por muestra.
    Con pesos, medias y desviaciones son ponderadas y λ se escala por el peso medio (comparable al ridge sin pesos)."""
    out = {}
    for k in HORAS:
        m = h == k; Fk, Yk = F[m].astype(np.float64), Y[m].astype(np.float64)
        wk = np.ones(int(m.sum())) if w is None else w[m]
        W = wk[:, None, None, None]
        mu = (W * Fk).sum(0) / wk.sum()
        sd = np.sqrt((W * (Fk - mu) ** 2).sum(0) / wk.sum()) + 1e-6
        Z = np.concatenate([np.ones(Fk.shape[:-1] + (1,)), (Fk - mu) / sd], -1)
        A = np.einsum("nijp,nijq->ijpq", Z * W, Z)
        A += lam * wk.mean() * np.eye(Z.shape[-1])[None, None] * np.r_[0, np.ones(Z.shape[-1] - 1)][None, None, :, None]
        out[k] = (np.linalg.solve(A, np.einsum("nijp,nijv->ijpv", Z * W, Yk)), mu, sd)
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


def ridge_fit_predict(Ya, Xa, ha, Xb, hb, w=None):
    """Ajusta el ridge M1 (λ por variable, pesos opcionales) y predice Xb. RH recortada a [0, 100]."""
    P = np.empty(Xb.shape[:3] + (4,), np.float32)
    for lam in sorted(set(LAM.values())):
        cols = [k for k, v in enumerate(D.VARS) if LAM[v] == lam]
        if HORAS == list(D.EVAL_H) and w is None:   # camino original (idéntico a la submission #1)
            P[..., cols] = pred_mos(fit_mos(Ya, Xa, ha, lam=lam), Xb, hb)[..., cols]
        else:
            P[..., cols] = _pred(_fit(Ya, Xa, ha, lam, w), Xb, hb)[..., cols]
    P[..., 0] = np.clip(P[..., 0], 0, 100)
    return P


def cross_fit(X, Y, h, t):
    """Predicción fuera de bloque sobre (X, Y): bloques de BLOQUE_DIAS días con embargo EMB_H.
    Con VIDA_MEDIA, el ridge de cada bloque pondera por la distancia en días al centro de ESE bloque
    (en val/test pesan más los datos cercanos en el tiempo; así el residuo de entrenamiento se parece al real)."""
    ts = pd.to_datetime(t, format="%Y%m%d%H")
    b = np.asarray((ts - ts.min()) / pd.Timedelta(days=BLOQUE_DIAS)).astype(int)
    P = np.empty_like(Y)
    for k in np.unique(b):
        en = b == k
        ini, fin = ts[en].min(), ts[en].max()
        lejos = np.asarray((ts < ini - pd.Timedelta(hours=EMB_H)) | (ts > fin + pd.Timedelta(hours=EMB_H)))
        w = pesos_recencia(np.asarray(t)[lejos], ini + (fin - ini) / 2)
        P[en] = ridge_fit_predict(Y[lejos], X[lejos], h[lejos], X[en], h[en], w)
    return P


def main():
    global HORAS, SALIDA, VIDA_MEDIA, LAGS
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--todas-horas", action="store_true")
    ap.add_argument("--vida-media", type=float, default=None, help="días; pondera más los datos recientes (C3)")
    ap.add_argument("--lags", default=None, help="p. ej. -2,-1,0 para un ridge sin horas futuras (C7)")
    ap.add_argument("--solo-final", action="store_true", help="solo el contexto final (todo el train → test); para el notebook")
    a = ap.parse_args()
    if a.vida_media:
        VIDA_MEDIA = a.vida_media; SALIDA = SALIDA.replace("ridge_M1", "ridge_M1w")
    if a.lags:
        LAGS = tuple(int(x) for x in a.lags.split(",")); SALIDA = SALIDA.replace(".npz", "_sinfut.npz")
    if a.todas_horas:
        HORAS = list(range(24)); SALIDA = SALIDA.replace(".npz", "_24h.npz").replace("_sinfut_24h", "_24h_sinfut")
    if a.solo_final:                      # no pisa los archivos con OOF que usa la CV
        SALIDA = SALIDA.replace(".npz", "_final.npz")
    d = D.cargar()
    kw = dict(features=("gfs_ventana",), lags=LAGS, normalizar=False, solo_eval=HORAS == list(D.EVAL_H))
    out, filas = {}, []
    contextos = ([] if a.solo_final else [(f["nombre"], f) for f in D.folds()]) + [("final", None)]
    for nombre, f in contextos:
        Xa, Ya, ma = D.pedir("train", fold=f, **kw)
        ha, ta = ma["hora_utc"].to_numpy(), ma["time"].to_numpy()
        Pcf = cross_fit(Xa, Ya, ha, ta)
        # val/test: pesos según la distancia al final del train del contexto
        w = pesos_recencia(ta, pd.to_datetime(max(ta), format="%Y%m%d%H"))
        Pin = ridge_fit_predict(Ya, Xa, ha, Xa, ha, w)            # in-sample, solo para comparar
        if f is not None:
            Xv, Yv, mv = D.pedir("val", fold=f, **kw)
        else:
            Xv, Yv, mv = D.pedir("test", **kw)
        Pv = ridge_fit_predict(Ya, Xa, ha, Xv, mv["hora_utc"].to_numpy(), w)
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
    if not a.solo_final:
        out["oof_idx"] = np.concatenate([out[f"F{k}_val_idx"] for k in (1, 2, 3)])
        out["oof_P"] = np.concatenate([out[f"F{k}_val_P"] for k in (1, 2, 3)])
    out["test_idx"], out["test_P"] = out["final_val_idx"], out["final_val_P"]
    np.savez_compressed(SALIDA, **out)
    R = pd.DataFrame(filas).set_index("contexto")
    print("\n" + R.round(4).to_string())
    if not a.solo_final:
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
