"""
8.4 (backlog de Mauricio) · Suavizado temporal de la corrección, como post-proceso.
=====================================================================================
Cada hora se predice por separado, pero la corrección (predicción − GFS interpolado) es suave en el tiempo.
Para cada hora evaluada t (salvo 00 UTC, donde el WRF se reinicia):
    r'(t) = (1 − 2a)·r(t) + a·[r(t−1) + r(t+1)]      (vecinos del mismo día UTC; si falta uno, se usa el otro)
El peso a se elige POR VARIABLE en un fold y se mide en el otro (F2→F3 y F3→F2); se adopta solo si gana en ambos.
Requiere un modelo corrido con `m7_unet_residual.py --pred-todas` (claves oof_all_* y test_all_*).
Uso:
    python experiments/m_suavizado.py --cv oof/g_t3c_todas.npz [--final oof/g_t3c_final_test.npz --salida oof/t3c_suav.npz]
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

AS = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 1 / 3]


def suavizar(idx_all, P_all, G_all, t_all, idx_eval, a):
    """Devuelve la predicción suavizada en idx_eval. a: (4,) peso por variable."""
    pos = {k: i for i, k in enumerate(idx_all)}
    ts = pd.to_datetime(np.asarray(t_all, dtype=str), format="%Y%m%d%H")
    clave = {t: i for i, t in enumerate(ts)}
    R = P_all - G_all
    out = np.empty((len(idx_eval),) + P_all.shape[1:], np.float32)
    for j, k in enumerate(idx_eval):
        i = pos[k]; t = ts[i]; r = R[i]
        if t.hour == 0:
            out[j] = P_all[i]; continue
        vec = [clave.get(t + pd.Timedelta(hours=L)) for L in (-1, 1)]
        vec = [v for v in vec if v is not None and ts[v].normalize() == t.normalize()]
        if not vec:
            out[j] = P_all[i]; continue
        rv = np.mean([R[v] for v in vec], 0)
        rs = (1 - 2 * a) * r + 2 * a * rv
        out[j] = G_all[i] + rs
    return D.recorte_fisico(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cv", required=True); ap.add_argument("--final", default=None); ap.add_argument("--salida", default=None)
    a = ap.parse_args()
    d = D.cargar()
    abrir = lambda r: dict(np.load(r if os.path.isabs(r) else os.path.join(AQUI, r)))
    o = abrir(a.cv)
    G_tr = D._feature("gfs", "train")[0]
    idx_all, P_all = o["oof_all_idx"], o["oof_all_P"]
    folds = {f["nombre"]: f for f in D.folds()}
    res = {}
    for f in ("F2", "F3"):
        ev = folds[f]["val_eval"]; m = np.isin(idx_all, folds[f]["val"])
        Y = d["Ytr"][ev]
        tabla = []
        for aa in AS:
            Ps = suavizar(idx_all[m], P_all[m], G_tr[idx_all[m]], d["ttr"][idx_all[m]], ev, np.full(4, aa))
            e = np.sqrt(((Ps - Y) ** 2).mean((0, 1, 2))) / D.CONST
            tabla.append(e)
        res[f] = np.array(tabla)                                  # (len(AS), 4) rmse/c
        print(f"{f}: score sin suavizar {1 - res[f][0].mean():.4f} | por a: " +
              " ".join(f"{aa:.2f}→{1 - res[f][i].mean():.4f}" for i, aa in enumerate(AS)), flush=True)
    # validación cruzada: a por variable elegido en un fold, medido en el otro
    sc = {}
    for tr, te in (("F2", "F3"), ("F3", "F2")):
        a_v = np.array([AS[res[tr][:, k].argmin()] for k in range(4)])
        e = np.array([res[te][AS.index(a_v[k]), k] for k in range(4)])
        sc[te] = (1 - e.mean(), 1 - res[te][0].mean(), a_v)
        print(f"a elegido en {tr} {np.round(a_v, 2).tolist()} → {te}: {sc[te][0]:.4f} (sin suavizar {sc[te][1]:.4f}, "
              f"{sc[te][0] - sc[te][1]:+.4f})")
    gana = all(v[0] > v[1] for v in sc.values())
    a_fin = np.array([AS[(res["F2"][:, k] + res["F3"][:, k]).argmin()] for k in range(4)])
    print(f"¿gana en F2 y F3? {gana} | a final por variable (F2+F3): {np.round(a_fin, 2).tolist()}")
    if a.salida and gana:
        ev = np.concatenate([folds[f]["val_eval"] for f in ("F2", "F3")])
        m = np.isin(idx_all, np.concatenate([folds[f]["val"] for f in ("F2", "F3")]))
        out = {"oof_idx": ev, "oof_P": suavizar(idx_all[m], P_all[m], G_tr[idx_all[m]], d["ttr"][idx_all[m]], ev, a_fin)}
        if a.final:
            of = abrir(a.final)
            G_te = D._feature("gfs", "test")[0]
            ti = of["test_all_idx"]; te_ev = ti[np.isin(D.hora(d["tte"][ti]), D.EVAL_H)]
            out.update(test_idx=te_ev, test_P=suavizar(ti, of["test_all_P"], G_te[ti], d["tte"][ti], te_ev, a_fin))
        np.savez_compressed(a.salida if os.path.isabs(a.salida) else os.path.join(AQUI, a.salida), **out)
        print("Guardado", a.salida)


if __name__ == "__main__":
    main()
