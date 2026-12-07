"""Latencia del núcleo congelado (sin data/) en CPU y en el dispositivo por defecto. Uso:
    python experiments/p3_latencia.py | tee experiments/logs/p3_latencia.txt
"""
import sys, time, numpy as np
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))
import nucleo
import m7_unet_residual as M
te = np.load(RAIZ / "data" / "test.npz")  # solo para tomar 72 h de entrada; el núcleo no lee data/
X, t = te["X"][:72].astype(np.float32), te["times"][:72].astype(str)
for dev in ["cpu", M.DEV] if M.DEV != "cpu" else ["cpu"]:
    M.DEV = dev
    nucleo.predecir_t3c_congelado(X, t)  # calentamiento
    for h in (48, 72):
        ts = []
        for _ in range(2):
            t0 = time.time(); nucleo.predecir_t3c_congelado(X[:h], t[:h]); ts.append(time.time() - t0)
        print(f"dispositivo={dev} horas={h} semillas=5 · mediana={np.median(ts):.2f} s (2 repeticiones: {[round(x,2) for x in ts]})")
