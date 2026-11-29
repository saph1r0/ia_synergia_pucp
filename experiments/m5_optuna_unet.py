"""
M5 · Optimización de hiperparámetros de la U-Net con Optuna (TPE + Hyperband), multi-fidelidad.
================================================================================================
Fase 2 del plan v2. Busca en F3 con 1 semilla; cada prueba reporta el score de val cada `--cada` épocas y
el HyperbandPruner (Li et al. 2018; Akiba et al. 2019) corta las que van mal. Para no caer en la
"maldición del ganador" (el ruido entre semillas, ~0.003–0.005, es del orden de las mejoras), el top-k NO
se adopta directamente: se re-evalúa con `--confirmar` en F2 (no usado para elegir) y F3 con 3 semillas,
y se compara pareado contra la base con `c6_comparar.py`.

Uso:
    python experiments/m5_optuna_unet.py --base-args "<flags fijos de m7>" --pruebas 30 --estudio unet_s1
    python experiments/m5_optuna_unet.py --estudio unet_s1 --resumen          # tabla + importancia de hps
    python experiments/m5_optuna_unet.py --estudio unet_s1 --confirmar 3      # top-3 en F2,F3 × semillas 0,1,2
La base de datos del estudio queda en experiments/oof/optuna_<estudio>.db (se puede reanudar).
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
import time

import numpy as np
import optuna

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m7_unet_residual as M7  # noqa: E402

ESPACIO = {   # nombre -> función(trial) ; los rangos están en el plan v2
    "lr": lambda t: t.suggest_float("lr", 5e-4, 4e-3, log=True),
    "wd": lambda t: t.suggest_float("wd", 1e-3, 0.2, log=True),
    "drop": lambda t: t.suggest_float("drop", 0.1, 0.5),
    "epocas": lambda t: t.suggest_categorical("epocas", [20, 25, 30, 45]),   # 25 = T3c (A3)
    "base": lambda t: t.suggest_categorical("base", [32, 48]),
    "ema": lambda t: t.suggest_categorical("ema", [0.995, 0.999]),
    "lote": lambda t: t.suggest_categorical("lote", [16, 32]),
}


def args_m7(base_args):
    """Namespace de m7 con los flags fijos (mismo parser que m7)."""
    return M7.parser().parse_args(shlex.split(base_args))


def objetivo(a, base_args, R, cache):
    import torch

    def f(trial):
        args = args_m7(base_args)
        for k, fn in ESPACIO.items():
            setattr(args, k, fn(trial))
        args.cada = 5
        args.trial = trial
        M7.MASCARA_VARS = torch.ones(4)
        clave = "Dt"
        if clave not in cache:                       # las entradas no dependen de los hps: se preparan 1 vez
            # mismas entradas que m7.main(): el GFS 17×13 se prepara también con --gfs17 (T3c), no solo con --glob
            cache[clave] = M7.preparar("F3", R, tuple(args.feats.split(",")), args.ridge_in, args.coords,
                                       args.glob or args.gfs17 > 0,
                                       sobre=args.sobre, lead=args.lead, vida_media=args.vida_media,
                                       lags=tuple(int(x) for x in args.lags.split(",")), ctx=args.contexto,
                                       peso_regimen=args.peso_regimen, peso_viento=args.peso_viento)
        t0 = time.time()
        net, curva = M7.entrenar(cache[clave], args, a.semilla)
        trial.set_user_attr("curva", curva)
        trial.set_user_attr("seg", round(time.time() - t0))
        return curva[-1][1]
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--estudio", required=True)
    # por defecto: base T3c (referencia vigente) sin los hiperparámetros que busca Optuna (lr, wd, drop, epocas,
    # base, ema, lote). Si se incluyen, no rompe nada (Optuna los sobrescribe), pero confunde al leer el estudio
    ap.add_argument("--base-args", default="--sobre gfs --static 8 --coords --gfs17 16 --amp "
                    "--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo")
    ap.add_argument("--pruebas", type=int, default=30)
    ap.add_argument("--semilla", type=int, default=0)
    ap.add_argument("--resumen", action="store_true")
    ap.add_argument("--confirmar", type=int, default=0, help="re-evalúa el top-k en F2,F3 con 3 semillas")
    a = ap.parse_args()
    ruta_db = os.path.join(AQUI, "oof", f"optuna_{a.estudio}.db")
    st = optuna.create_study(study_name=a.estudio, storage=f"sqlite:///{ruta_db}", direction="maximize",
                             load_if_exists=True, sampler=optuna.samplers.TPESampler(seed=0, multivariate=True),
                             pruner=optuna.pruners.HyperbandPruner(min_resource=5, max_resource=45, reduction_factor=3))
    st.set_user_attr("base_args", a.base_args)
    if a.resumen or a.confirmar:
        df = st.trials_dataframe(attrs=("number", "value", "params", "state", "user_attrs"))
        ok = df[df.state == "COMPLETE"].sort_values("value", ascending=False)
        print(ok.drop(columns=["user_attrs_curva"], errors="ignore").head(10).round(4).to_string(index=False))
        if len(ok) >= 5:
            imp = optuna.importance.get_param_importances(st)
            print("importancia de hiperparámetros (fANOVA):", {k: round(v, 3) for k, v in imp.items()})
        if a.confirmar:
            base_args = st.user_attrs.get("base_args", a.base_args)
            for _, fila in ok.head(a.confirmar).iterrows():
                hp = {k[len("params_"):]: fila[k] for k in ok.columns if k.startswith("params_")}
                extra = " ".join(f"--{k} {int(v) if k in ('epocas', 'base', 'lote') else v}" for k, v in hp.items())
                cmd = (f"{sys.executable} {os.path.join(AQUI, 'm7_unet_residual.py')} {base_args} {extra} "
                       f"--folds F2,F3 --semillas 0,1,2 --nombre {a.estudio}_t{int(fila['number'])}")
                print("$", cmd, flush=True)
                subprocess.run(cmd, shell=True, check=True, cwd=os.path.join(AQUI, ".."))
            print("Comparar: python experiments/c6_comparar.py base=oof/<base F2,F3 semillas 0,1,2>.npz "
                  + " ".join(f"t{int(n)}=oof/{a.estudio}_t{int(n)}.npz" for n in ok.head(a.confirmar)["number"]))
        return
    D.cargar()
    R = dict(np.load(os.path.join(AQUI, "oof", "ridge_M1_24h.npz")))
    cache = {}
    st.optimize(objetivo(a, a.base_args, R, cache), n_trials=a.pruebas, gc_after_trial=True)
    print("mejor:", st.best_value, json.dumps(st.best_params))


if __name__ == "__main__":
    main()
