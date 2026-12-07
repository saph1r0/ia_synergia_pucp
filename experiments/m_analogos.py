"""
P1 (backlog de Mauricio, `feat/mauricio:docs/modelo/mejoras_bibliografia.md`) · Predictor por análogos.
=========================================================================================================
Delle Monache et al. (2013): para cada hora, buscar en el histórico las k horas cuyo GFS más se parece y usar
lo que realmente pasó en ellas. Aquí, en versión residual (anclada al GFS actual, para extrapolar al test seco):
    P(t) = GFS_interp(t) + Σ_i w_i · (Y_i − GFS_interp_i),   w_i ∝ 1 / distancia_i
- Descriptor de cada hora: GFS crudo 17×13×4 en t−1, t, t+1, estandarizado por canal con el train del contexto y
  reducido con PCA (ajustada solo con el train del contexto).
- Búsqueda restringida a la MISMA hora UTC (el WRF se reinicia a las 00 UTC; el ciclo diario domina).
- Sin fuga: en el train de cada contexto, cross-fit por bloques de 7 días con embargo de 24 h (como m2_ridge_oof);
  en val/test, los análogos salen solo del train del contexto.
Salida con el formato de m2 (para usarlo como base o entrada de la U-Net con `--ridge`):
    oof/analogos_24h.npz: {c}_trn_idx/_P, {c}_val_idx/_P para c ∈ {F2, F3, final}; oof_idx/oof_P (val evaluadas F2+F3).
Uso: python experiments/m_analogos.py [--k 20] [--pca 30]
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

BLOQUE_DIAS, EMB_H = 7, 24


def descriptores(X, t):
    """GFS crudo en t−1, t, t+1 → (n, 17·13·4·3)."""
    return np.concatenate([X[D.indice_lag(t, L)[0]] for L in (-1, 0, 1)], -1).reshape(len(t), -1).astype(np.float64)


def ajustar_pca(Z, n):
    mu, sd = Z.mean(0), Z.std(0) + 1e-6
    U, S, Vt = np.linalg.svd((Z - mu) / sd, full_matrices=False)
    return mu, sd, Vt[:n]


def proyectar(Z, pca):
    mu, sd, V = pca
    return ((Z - mu) / sd) @ V.T


def predecir(Zq, hq, Gq, Zp, hp, Rp, k, excluir=None, tq=None, tp=None, ventana=None):
    """Análogos de la misma hora UTC. excluir(i_query) -> máscara booleana sobre el pool (True = no usar)."""
    P = np.empty(Gq.shape, np.float32)
    for h in np.unique(hq):
        qi = np.where(hq == h)[0]
        pi = np.where(hp == h)[0]
        d = np.sqrt(((Zq[qi, None, :] - Zp[None, pi, :]) ** 2).sum(-1))          # (nq, np)
        for a, q in enumerate(qi):
            dd = d[a].copy()
            if excluir is not None:
                dd[excluir(q)[pi]] = np.inf
            if ventana:                                   # recencia: solo análogos a ≤ ventana días de la consulta
                dd[np.abs(tq[q] - tp[pi]) > np.timedelta64(int(ventana * 24), "h")] = np.inf
            sel = np.argsort(dd)[:k]
            sel = sel[np.isfinite(dd[sel])]
            w = 1.0 / (dd[sel] + 1e-6); w = w / w.sum()
            P[q] = Gq[q] + np.tensordot(w, Rp[pi[sel]], axes=1)
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=20)
    ap.add_argument("--pca", type=int, default=30)
    ap.add_argument("--ventana", type=float, default=None, help="días: análogos solo a ≤ ventana días de la consulta")
    ap.add_argument("--contextos", default="F2,F3,final", help="p. ej. F1,F2,F3,final (F1 para la regla de 46 días)")
    ap.add_argument("--salida", default=os.path.join(AQUI, "oof", "analogos_24h.npz"))
    a = ap.parse_args()
    d = D.cargar()
    G_tr, G_te = D._feature("gfs", "train")[0], D._feature("gfs", "test")[0]
    Z_tr_all, Z_te_all = descriptores(d["Xtr"], d["ttr"]), descriptores(d["Xte"], d["tte"])
    h_tr, h_te = D.hora(d["ttr"]), D.hora(d["tte"])
    ts = pd.to_datetime(d["ttr"], format="%Y%m%d%H")
    out, filas = {}, []
    folds = {f["nombre"]: f for f in D.folds()}
    for c in a.contextos.split(","):
        trn = folds[c]["trn"] if c != "final" else np.arange(len(d["ttr"]))
        pca = ajustar_pca(Z_tr_all[trn], a.pca)
        Zp = proyectar(Z_tr_all[trn], pca)
        Rp = (d["Ytr"][trn] - G_tr[trn]).astype(np.float32)
        # cross-fit dentro del train del contexto: excluir el bloque de 7 días de la consulta ± 24 h
        tsp = ts[trn]
        blo = np.asarray((tsp - tsp.min()) / pd.Timedelta(days=BLOQUE_DIAS)).astype(int)
        ini = pd.Series(tsp).groupby(blo).transform("min").to_numpy()
        fin = pd.Series(tsp).groupby(blo).transform("max").to_numpy()
        tsp_np = tsp.to_numpy()
        lim_ini = ini - np.timedelta64(EMB_H, "h"); lim_fin = fin + np.timedelta64(EMB_H, "h")

        def excluir(q):
            return (tsp_np >= lim_ini[q]) & (tsp_np <= lim_fin[q])

        tt = ts.to_numpy(); tte = pd.to_datetime(d["tte"], format="%Y%m%d%H").to_numpy()
        kv = dict(tp=tt[trn], ventana=a.ventana)
        P_trn = predecir(Zp, h_tr[trn], G_tr[trn], Zp, h_tr[trn], Rp, a.k, excluir, tq=tt[trn], **kv)
        if c == "final":
            vidx = np.arange(len(d["tte"]))
            P_val = predecir(proyectar(Z_te_all, pca), h_te, G_te, Zp, h_tr[trn], Rp, a.k, tq=tte, **kv)
        else:
            vidx = folds[c]["val"]
            P_val = predecir(proyectar(Z_tr_all[vidx], pca), h_tr[vidx], G_tr[vidx], Zp, h_tr[trn], Rp, a.k, tq=tt[vidx], **kv)
        P_trn[..., 0] = np.clip(P_trn[..., 0], 0, 100); P_val[..., 0] = np.clip(P_val[..., 0], 0, 100)
        out[f"{c}_trn_idx"], out[f"{c}_trn_P"] = trn, P_trn
        out[f"{c}_val_idx"], out[f"{c}_val_P"] = vidx, P_val
        fila = {"contexto": c, "train cross-fit": D.score(D.recorte_fisico(P_trn), d["Ytr"][trn])["score_oficial"]}
        if c != "final":
            ev = folds[c]["val_eval"]; pos = {k: i for i, k in enumerate(vidx)}
            Pe = D.recorte_fisico(P_val[[pos[i] for i in ev]])
            s = D.score(Pe, d["Ytr"][ev]); fila.update(val=s["score_oficial"], **{f"rmse_{v}": s[f"rmse_{v}"] for v in D.VARS})
        filas.append(fila); print(fila, flush=True)
    ev = np.concatenate([folds[c]["val_eval"] for c in ("F2", "F3")])
    pv = {c: {k: i for i, k in enumerate(out[f"{c}_val_idx"])} for c in ("F2", "F3")}
    out["oof_idx"] = ev
    out["oof_P"] = np.concatenate([out[f"{c}_val_P"][[pv[c][i] for i in folds[c]["val_eval"]]] for c in ("F2", "F3")])
    np.savez_compressed(a.salida, **out)
    print(pd.DataFrame(filas).set_index("contexto").round(4).to_string())
    print(f"Guardado {a.salida}")


if __name__ == "__main__":
    main()
