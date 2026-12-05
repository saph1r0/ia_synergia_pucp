"""
M3/M5 (Sophia) · LightGBM por variable sobre el residuo del ridge M1.
=====================================================================
Objetivo de cada modelo: Y_v − ridge_v (residuo honesto: ridge por cross-fitting, ver m2_ridge_oof.py).
Predicción final: ridge_v + LightGBM_v, con recorte físico.
Iteraciones FIJAS por variable (N_ITER), elegidas por la CV en M4 (Optuna). Se probó early stopping
con los últimos 5 días del train (regla 6.2.2 del plan) y cortaba en 1–30 iteraciones: 40 horas son muy
ruidosas para decidir cuándo parar (CV 0.432 vs 0.443 con iteraciones fijas). Nunca se usa val para entrenar.
Cada fold entrena con TODO su train; el modelo final, con todo el train y las mismas iteraciones.

Uso:
    python experiments/m3_lgbm_residual.py                  # CV (F1–F3) + test, guarda oof/lgbm_M3.npz
    python experiments/m3_lgbm_residual.py --sin-test       # solo CV
"""
import argparse
import json
import os
import sys
import time

import lightgbm as lgb
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

RIDGE = os.path.join(AQUI, "oof", "ridge_M1.npz")
FEATS_GRILLA = ("gfs_ventana", "secuencia_dia", "hora", "dem_desc", "dem_abrigo", "viento_relieve")
FEATS_HORA = ["u_gfs", "v_gfs", "vel_gfs", "rh_gfs", "t_gfs", "hora_utc"]
PARAMS = dict(objective="regression", learning_rate=0.05, num_leaves=127, min_data_in_leaf=500,
              feature_fraction=0.7, bagging_fraction=0.7, bagging_freq=1, lambda_l2=1.0,
              num_threads=20, verbose=-1, seed=42)
TODAS = False                            # --todas-horas: entrena con las 24 h (ridge de 24 h)
N_ITER = [400, 400, 400, 400]           # por variable (RH, T, U, V); M4 lo sobrescribe


def tabla(conjunto, fold, R, clave, solo_eval=True):
    """Features tabulares (una fila por hora × píxel) + predicción del ridge."""
    X, Y, m = D.pedir(conjunto, fold=fold, features=FEATS_GRILLA, normalizar=False, formato="tabla",
                      solo_eval=solo_eval)
    idx_r, P_r = R[f"{clave}_idx"], R[f"{clave}_P"]
    pos = {k: i for i, k in enumerate(idx_r)}
    h_idx = m["idx"].to_numpy()
    fila_r = np.array([pos[k] for k in h_idx])
    ridge = P_r[fila_r, m["fila"].to_numpy(), m["col"].to_numpy()]               # (n, 4)
    ch = D.catalogo_horas()
    base = "test" if conjunto == "test" else "train"
    ch = ch[ch.conjunto == base].set_index("idx")
    Hh = ch.loc[h_idx, FEATS_HORA].to_numpy(np.float32)
    extra = np.concatenate([ridge, Hh, m[["fila", "col"]].to_numpy(np.float32)], 1)
    nombres = (m.attrs["canales"] + [f"ridge_{v}" for v in D.VARS] + [f"h_{c}" for c in FEATS_HORA]
               + ["fila", "col"])
    return np.concatenate([X, extra], 1).astype(np.float32), Y, ridge, m, nombres


def entrenar(Xa, ra, params, n_iter):
    """Un modelo por variable sobre el residuo, con n_iter[k] iteraciones fijas."""
    return [lgb.train(params, lgb.Dataset(Xa, ra[:, k]), int(n_iter[k])) for k in range(4)]


def predecir(mods, X, ridge):
    return ridge + np.stack([m.predict(X) for m in mods], 1)


def correr_cv(params, n_iter, R, verbose=True, folds=("F1", "F2", "F3")):
    filas, oof = [], {}
    for f in D.folds():
        if f["nombre"] not in folds:
            continue
        t0 = time.time()
        Xa, Ya, ra, ma, nombres = tabla("train", f, R, f"{f['nombre']}_trn", solo_eval=not TODAS)
        Xv, Yv, rv, mv, _ = tabla("val", f, R, f"{f['nombre']}_val")
        mods = entrenar(Xa, Ya - ra, params, n_iter)
        del Xa
        P = D.a_grilla(predecir(mods, Xv, rv), mv)
        P = D.recorte_fisico(P)
        Yg = D.a_grilla(Yv, mv)
        s = D.score(P, Yg)
        s0 = D.score(D.a_grilla(rv, mv), Yg)
        filas.append({"fold": f["nombre"], "ridge": s0["score_oficial"], **s, "seg": round(time.time() - t0)})
        oof[f["nombre"]] = (mv["idx"].unique(), P)
        if verbose:
            print(f"{f['nombre']}: ridge {s0['score_oficial']:.4f} -> ridge+LGBM {s['score_oficial']:.4f} "
                  f"| RMSE {[round(s[f'rmse_{v}'], 3) for v in D.VARS]} | {time.time() - t0:.0f}s", flush=True)
    return pd.DataFrame(filas).set_index("fold"), oof, nombres, mods


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-test", action="store_true")
    ap.add_argument("--params", default=None, help="JSON con hiperparámetros (p. ej. de Optuna, M4)")
    ap.add_argument("--salida", default=os.path.join(AQUI, "oof", "lgbm_M3.npz"))
    ap.add_argument("--todas-horas", action="store_true")
    ap.add_argument("--base", default=None, help="it. 120: base de 24 h (formato ridge_M1_24h), p. ej. oof/nhw25_24h.npz")
    ap.add_argument("--hilos", type=int, default=20)
    a = ap.parse_args()
    global TODAS, RIDGE
    if a.todas_horas:
        TODAS, RIDGE = True, RIDGE.replace(".npz", "_24h.npz")
    if a.base:
        RIDGE = os.path.join(AQUI, a.base)
    params, n_iter = dict(PARAMS), list(N_ITER)
    params["num_threads"] = a.hilos
    if a.params:
        cfg = json.load(open(a.params))
        n_iter = cfg.pop("n_iter", n_iter)
        params.update(cfg)
    print("params:", params, "| n_iter:", n_iter, flush=True)
    D.cargar()
    R = dict(np.load(RIDGE))
    T, oof, nombres, mods = correr_cv(params, n_iter, R)
    print("\n" + T[["ridge", "score_oficial", "rmse_RH", "rmse_T", "rmse_U", "rmse_V"]].round(4).to_string())
    print(f"CV ridge {T['ridge'].mean():.4f} -> ridge+LGBM {T['score_oficial'].mean():.4f} ± "
          f"{T['score_oficial'].std():.4f} | F3 {T.loc['F3', 'score_oficial']:.4f}")
    imp = pd.DataFrame({D.VARS[k]: mods[k].feature_importance("gain") for k in range(4)}, index=nombres)
    imp = imp / imp.sum()
    print("\nImportancia (gain, F3) top 15 por variable U:")
    print(imp.sort_values("U", ascending=False).head(15).round(3).to_string())
    out = {"oof_idx": np.concatenate([oof[k][0] for k in ("F1", "F2", "F3")]),
           "oof_P": np.concatenate([oof[k][1] for k in ("F1", "F2", "F3")])}
    if not a.sin_test:
        print(f"\nFinal: todo el train, iteraciones por variable {n_iter}", flush=True)
        Xa, Ya, ra, ma, _ = tabla("train", None, R, "final_trn", solo_eval=not TODAS)
        mods_f = entrenar(Xa, Ya - ra, params, n_iter)
        del Xa
        Xt, _, rt, mt, _ = tabla("test", None, R, "final_val")
        Pt = D.recorte_fisico(D.a_grilla(predecir(mods_f, Xt, rt), mt))
        out.update(test_idx=mt["idx"].unique(), test_P=Pt)
        os.makedirs(os.path.join(AQUI, "..", "models"), exist_ok=True)
        for v, m in zip(D.VARS, mods_f):                       # pesos del modelo final (M11)
            suf = "" if not a.base else "_" + os.path.splitext(os.path.basename(a.salida))[0]
            m.save_model(os.path.join(AQUI, "..", "models", f"lgbm_residual{suf}_{v}.txt"))
    np.savez_compressed(a.salida, **out)
    print(f"Guardado {a.salida}")


if __name__ == "__main__":
    main()
