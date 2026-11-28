"""
M4 (Sophia) · Optuna (TPE) sobre los hiperparámetros del LightGBM residual (M3).
================================================================================
Busca num_leaves, learning_rate, min_data_in_leaf, feature_fraction y lambda_l2 (los del plan) y, en
cada prueba, el número de iteraciones POR VARIABLE (se evalúa en varios cortes de un mismo
entrenamiento). Juez: score oficial medio de F1–F3; cada fold entrena con su train y se evalúa en su
val. Para que cada prueba sea rápida se usa una submuestra fija de píxeles (1 de cada SUB).
Guarda oof/m4_mejores.json (incluye n_iter); luego:
    python experiments/m3_lgbm_residual.py --params experiments/oof/m4_mejores.json
Uso: python experiments/m4_optuna_lgbm.py [--pruebas 40]
"""
import argparse
import json
import os
import sys

import lightgbm as lgb
import numpy as np
import optuna

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m3_lgbm_residual as M3  # noqa: E402

SUB = 6
CORTES = [50, 100, 150, 200, 300, 400, 500, 650, 800]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--pruebas", type=int, default=40)
    a = ap.parse_args()
    D.cargar()
    R = dict(np.load(M3.RIDGE))
    px = np.arange(0, 2450, SUB)
    datos_sub = {}
    for f in D.folds():
        n, par = f["nombre"], []
        for c, k in [("train", f"{n}_trn"), ("val", f"{n}_val")]:
            X, Y, r, m, _ = M3.tabla(c, f, R, k)
            keep = np.isin(m["fila"].to_numpy() * 35 + m["col"].to_numpy(), px)
            par.append((X[keep], Y[keep], r[keep]))
        datos_sub[n] = par

    def objetivo(trial):
        p = dict(M3.PARAMS)
        p.update(num_leaves=trial.suggest_int("num_leaves", 31, 511, log=True),
                 learning_rate=trial.suggest_float("learning_rate", 0.02, 0.15, log=True),
                 min_data_in_leaf=trial.suggest_int("min_data_in_leaf", 50, 5000, log=True),
                 feature_fraction=trial.suggest_float("feature_fraction", 0.3, 1.0),
                 lambda_l2=trial.suggest_float("lambda_l2", 1e-3, 100, log=True))
        perd = np.zeros((len(datos_sub), len(CORTES), 4))           # fold × corte × variable: RMSE/c
        for i, ((Xa, Ya, ra), (Xv, Yv, rv)) in enumerate(datos_sub.values()):
            for k in range(4):
                b = lgb.train(p, lgb.Dataset(Xa, Ya[:, k] - ra[:, k]), max(CORTES))
                for j, c in enumerate(CORTES):
                    pr = rv[:, k] + b.predict(Xv, num_iteration=c)
                    if k == 0:
                        pr = np.clip(pr, 0, 100)
                    perd[i, j, k] = np.sqrt(((pr - Yv[:, k]) ** 2).mean()) / D.CONST[k]
        media = perd.mean(0)                                         # corte × variable
        mejor = media.argmin(0)
        trial.set_user_attr("n_iter", [CORTES[j] for j in mejor])
        trial.set_user_attr("folds", (1 - perd[:, mejor, range(4)].mean(1)).round(4).tolist())
        return float(1 - media[mejor, range(4)].mean())

    est = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))
    est.enqueue_trial({"num_leaves": 127, "learning_rate": 0.05, "min_data_in_leaf": 500,
                       "feature_fraction": 0.7, "lambda_l2": 1.0})

    def informe(study, trial):
        print(f"prueba {trial.number:3d}: {trial.value:.4f} folds {trial.user_attrs['folds']} "
              f"n_iter {trial.user_attrs['n_iter']} | mejor {study.best_value:.4f}", flush=True)

    est.optimize(objetivo, n_trials=a.pruebas, callbacks=[informe])
    mejor = dict(est.best_params, n_iter=est.best_trial.user_attrs["n_iter"])
    print("MEJOR:", est.best_value, mejor)
    json.dump(mejor, open(os.path.join(AQUI, "oof", "m4_mejores.json"), "w"), indent=1)
    est.trials_dataframe().to_csv(os.path.join(AQUI, "oof", "m4_pruebas.tsv"), sep="\t", index=False)


if __name__ == "__main__":
    main()
