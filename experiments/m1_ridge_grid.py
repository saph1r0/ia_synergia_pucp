"""
M1 (Sophia) · Grilla del ridge por (hora, píxel): λ de 0.1 a 100 (escala log) × ventana del GFS.
Juez: datos.folds() + datos.score() (constantes oficiales, horas evaluadas).
Elige por CV medio y F3. Uso: python experiments/m1_ridge_grid.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos as D  # noqa: E402
from fase2_validacion import fit_mos, pred_mos  # noqa: E402

LAMS = [0.1, 0.3, 1, 3, 10, 30, 100]
VENTANAS = {"t-1..t+1": (-1, 0, 1), "t-2..t+2": (-2, -1, 0, 1, 2)}


def cv_ridge(lags, lams):
    """Devuelve {λ: [score por fold, ...], ...} y RMSE por variable. Ajusta una vez por λ y fold."""
    filas = []
    for f in D.folds():
        kw = dict(features=("gfs_ventana",), lags=lags, normalizar=False)
        Xa, Ya, ma = D.pedir("train", fold=f, **kw)
        Xv, Yv, mv = D.pedir("val", fold=f, **kw)
        for lam in lams:
            P = pred_mos(fit_mos(Ya, Xa, ma["hora_utc"].to_numpy(), lam=lam), Xv, mv["hora_utc"].to_numpy())
            P[..., 0] = np.clip(P[..., 0], 0, 100)
            filas.append({"fold": f["nombre"], "lam": lam, **D.score(P, Yv)})
    return pd.DataFrame(filas)


def main():
    D.cargar()
    res = []
    for nombre, lags in VENTANAS.items():
        r = cv_ridge(lags, LAMS); r["ventana"] = nombre; res.append(r)
    R = pd.concat(res)
    g = R.groupby(["ventana", "lam"])
    T = g[["rmse_RH", "rmse_T", "rmse_U", "rmse_V", "score_oficial"]].mean()
    T["std"] = g["score_oficial"].std()
    T["F3"] = R[R.fold == "F3"].set_index(["ventana", "lam"])["score_oficial"]
    T = T.rename(columns={"score_oficial": "CV"})
    print(T.round(4).to_string())
    # λ óptimo por variable (el ridge resuelve las 4 salidas juntas, pero λ puede ser distinto por variable)
    print("\nRMSE por variable / c_v (menor es mejor), mejor λ por variable:")
    for v, c in zip(D.VARS, D.CONST):
        s = (T[f"rmse_{v}"] / c)
        print(f"  {v}: {s.idxmin()} -> {s.min():.4f}")
    T.round(4).to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "oof", "m1_grilla.tsv"), sep="\t")


if __name__ == "__main__":
    main()
