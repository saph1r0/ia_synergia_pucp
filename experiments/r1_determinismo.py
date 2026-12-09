"""
R1 · ¿Dos entrenamientos de t3c con la misma semilla dan lo mismo en la GPU?
============================================================================
Entrena t3c 1 época sobre el train de F2 dos veces con la semilla 0 y compara las predicciones del bloque F2.
Sin --estricto usa el código tal cual (torch/numpy sembrados, cudnn determinista). Con --estricto agrega
CUBLAS_WORKSPACE_CONFIG=:4096:8 y torch.use_deterministic_algorithms(True) (pendiente P3 de
docs/modelo/mejoras_bibliografia.md). Cada modo va en su propio proceso: ambos ajustes son globales.

Uso:
    python experiments/r1_determinismo.py            | tee experiments/logs/r1_determinismo.txt
    python experiments/r1_determinismo.py --estricto | tee -a experiments/logs/r1_determinismo.txt
"""
import os
import sys
import time
import warnings

ESTRICTO = "--estricto" in sys.argv
if ESTRICTO:
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"          # antes de iniciar CUDA
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
os.chdir(os.path.dirname(AQUI))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import datos as D  # noqa: E402
import m7_unet_residual as M  # noqa: E402

warnings.filterwarnings("ignore", category=UserWarning)
if ESTRICTO:
    torch.use_deterministic_algorithms(True, warn_only=True)
T3C = ("--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 1 --gfs17 16 "
       "--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --semillas 0 --folds F2")
a = M.parser().parse_args(T3C.split())
D.cargar()
feats = tuple(a.feats.split(","))
kw = dict(sobre=a.sobre, lead=a.lead, vida_media=a.vida_media, lags=tuple(int(x) for x in a.lags.split(",")),
          ctx=a.contexto, lags17=None, peso_regimen=a.peso_regimen, todas=a.pred_todas, peso_viento=a.peso_viento,
          pseudo="", pseudo_peso=1.0, dann_obj="")
print(f"=== modo {'ESTRICTO' if ESTRICTO else 'ACTUAL (código de m7 tal cual)'} · {M.DEV} "
      f"{torch.cuda.get_device_name(0) if torch.cuda.is_available() else ''} · torch {torch.__version__}", flush=True)
Dt = M.especializar(M.preparar("F2", {}, feats, a.ridge_in, a.coords, True, **kw), a)
Ps, avisos = [], set()
for rep in range(2):
    t0 = time.time()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        net, _ = M.entrenar(Dt, a, 0, evaluar=False)
    avisos |= {str(x.message).split(".")[0][:160] for x in w if "deterministic" in str(x.message)}
    P = M.predecir(net, Dt["Xv"].to(M.DEV), Dt["rv"], Dt["Gv"].to(M.DEV), Dt["sdr"])
    Ps.append(P)
    print(f"corrida {rep}: {time.time() - t0:.0f} s · score F2 tras 1 época "
          f"{D.score(P[Dt['ev']], Dt['Yv'][Dt['ev']])['score_oficial']:.6f}", flush=True)
dif = np.abs(Ps[0] - Ps[1])
print(f"misma semilla, dos corridas: máx |Δ| = {dif.max():.3g} · media |Δ| = {dif.mean():.3g} · "
      f"{'IDÉNTICAS' if np.array_equal(Ps[0], Ps[1]) else 'DISTINTAS'}")
print("operaciones no deterministas avisadas por PyTorch:", sorted(avisos) if avisos else "ninguna")
