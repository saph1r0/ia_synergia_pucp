"""Fracción de lecturas (10, 13, 16 h Lima) con señal elevada en las zonas piloto, julio–agosto 2024.
Usa las predicciones guardadas de t3c (promedio de 5 semillas) en experiments/oof/f_t3c_s*.npz:
no descarga nada. Uso: python experiments/p5_senal_julio_agosto.py | tee experiments/logs/p5_senal_julio_agosto.txt
"""
import sys
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))
import producto as P

te = np.load(RAIZ / "data" / "test.npz")
Y = np.mean([np.load(RAIZ / "experiments" / "oof" / f"f_t3c_s{s}.npz")["test_P"] for s in range(5)], 0)
idx = np.load(RAIZ / "experiments" / "oof" / "f_t3c_s0.npz")["test_idx"]
tiempos = te["times"].astype(str)[idx]
Z = P.semaforo_zonas(Y, tiempos)
for zona in ("Marcará", "Carhuaz", "Yungay"):
    filas = [f for f in Z[zona] if int(f["hora_lima"][11:13]) in (10, 13, 16)]
    n = len(filas)
    senal = sum(f["nivel"] != "verde" for f in filas)
    print(f"{zona}: lecturas 10/13/16 h = {n} · con señal elevada = {senal} ({100*senal/n:.1f} %)")
