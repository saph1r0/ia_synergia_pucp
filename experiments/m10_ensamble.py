"""
M10 (Angelo) · Ensamble ridge + LightGBM + U-Net con pesos por variable optimizados sobre las OOF.
=================================================================================================
Pesos: para cada variable, combinación convexa (pesos ≥ 0 que suman 1) que minimiza el RMSE OOF en
F1–F3 (búsqueda en grilla de paso PASO). Score HONESTO: los pesos de cada fold se eligen con los
otros dos (no con el fold evaluado). Los pesos finales (todos los folds) se aplican al test.

Uso:
    python experiments/m10_ensamble.py ridge=oof/ridge_M1.npz lgbm=oof/lgbm_M3.npz unet=oof/unet_X.npz \
        [--csv submissions/sub_02.csv]
Cada .npz debe tener oof_idx/oof_P (val de F1–F3) y, para el CSV, test_idx/test_P.
"""
import argparse
import itertools
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

PASO = 0.05
FOLDS = ("F1", "F2", "F3")


def grilla(n):
    pasos = np.round(np.arange(0, 1 + 1e-9, PASO), 4)
    return [w + (round(1 - sum(w), 4),) for w in itertools.product(pasos, repeat=n - 1) if sum(w) <= 1 + 1e-9]


def _simplex(v):
    """Proyección euclídea sobre {w >= 0, suma(w) = 1}."""
    u = np.sort(v)[::-1]; c = np.cumsum(u) - 1
    r = np.nonzero(u - c / np.arange(1, len(v) + 1) > 0)[0][-1]
    return np.maximum(v - c[r] / (r + 1), 0)


def mejores_pesos(P, Y, mask, k):
    """Pesos convexos para la variable k que minimizan el MSE en `mask` (mínimos cuadrados en el
    símplex, resuelto con gradiente proyectado sobre la matriz de Gram m×m: exacto y rápido)."""
    # como Σw = 1, el error del ensamble es E·w con E = errores de cada modelo: min wᵀ(EᵀE)w
    y = Y[mask, ..., k].ravel().astype(np.float64)
    E = np.stack([p[mask, ..., k].ravel().astype(np.float64) - y for p in P], 1)
    G = E.T @ E / len(y)
    w = np.full(len(P), 1 / len(P)); paso = 1 / np.linalg.eigvalsh(G).max()
    for _ in range(200000):
        w_n = _simplex(w - paso * (G @ w))
        if np.abs(w_n - w).max() < 1e-12:
            break
        w = w_n
    return w


def combinar(P, W):
    return np.stack([sum(W[k][j] * P[j][..., k] for j in range(len(P))) for k in range(4)], -1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modelos", nargs="+", help="nombre=ruta.npz (rutas relativas a experiments/)")
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    abrir = lambda r: np.load(r if os.path.isabs(r) else os.path.join(AQUI, r))
    # cada modelo: nombre=oof.npz  o  nombre=oof.npz:test.npz (test en un archivo aparte)
    archivos = []
    for m in a.modelos:
        n, ruta = m.split("=", 1)
        r_oof, _, r_test = ruta.partition(":")
        archivos.append((n, abrir(r_oof), abrir(r_test) if r_test else None))
    # se usan solo los folds que tienen TODOS los modelos (p. ej. F2 y F3 si alguno no tiene F1)
    folds_ok = [k for k in FOLDS if all(set(f[k]) <= set(o["oof_idx"].tolist()) for _, o, _ in archivos)]
    print("folds usados:", folds_ok)
    idx = np.concatenate([f[k] for k in folds_ok])
    fold = np.concatenate([[k] * len(f[k]) for k in folds_ok])
    Y = d["Ytr"][idx]
    nombres, P, T = [], [], []
    for n, o, ot in archivos:
        pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
        P.append(D.recorte_fisico(o["oof_P"][[pos[i] for i in idx]]))
        src = ot if ot is not None else (o if "test_P" in o else None)
        if src is not None:
            tp = {k: i for i, k in enumerate(src["test_idx"].tolist())}
            T.append(D.recorte_fisico(src["test_P"][[tp[i] for i in sorted(tp)]]))
            t_idx = np.array(sorted(tp))
        nombres.append(n)
        s = [D.score(P[-1][fold == k], Y[fold == k])["score_oficial"] for k in folds_ok]
        print(f"{n:8s} folds {np.round(s, 4).tolist()} CV {np.mean(s):.4f}")

    # score honesto: pesos de cada fold elegidos con los demás folds
    sc, filas = [], []
    for k in folds_ok:
        tr, te = fold != k, fold == k
        W = [mejores_pesos(P, Y, tr, v) for v in range(4)]
        E = D.recorte_fisico(combinar([p[te] for p in P], W))
        s = D.score(E, Y[te]); sc.append(s["score_oficial"]); filas.append(s)
    rm = np.mean([[s[f"rmse_{v}"] for v in D.VARS] for s in filas], 0)
    print(f"ENSAMBLE (fuera de fold) folds {np.round(sc, 4).tolist()} CV {np.mean(sc):.4f} ± {np.std(sc, ddof=1):.4f}"
          f" | F3 {sc[folds_ok.index('F3')]:.4f} | RMSE {np.round(rm, 3).tolist()}")
    W = [mejores_pesos(P, Y, np.ones(len(idx), bool), v) for v in range(4)]
    pesos = {v: dict(zip(nombres, np.round(W[k], 2).tolist())) for k, v in enumerate(D.VARS)}
    print("pesos finales:", json.dumps(pesos))
    if a.csv:
        assert len(T) == len(P), "todos los modelos deben tener test_P para el CSV"
        Et = D.recorte_fisico(combinar(T, W))
        os.makedirs(os.path.dirname(os.path.abspath(a.csv)), exist_ok=True)
        sub = D.armar_submission(Et, t=d["tte"][t_idx], ruta_csv=a.csv)
        json.dump({"modelos": a.modelos, "pesos": pesos, "cv": float(np.mean(sc)), "folds": sc},
                  open(a.csv.replace(".csv", ".json"), "w"), indent=1)
        print(f"CSV {a.csv} ({len(sub)} filas). Media por variable: {sub[D.VARS].mean().round(2).to_dict()}")


if __name__ == "__main__":
    main()
