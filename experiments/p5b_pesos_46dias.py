"""
It. 201 · Pesos de la mezcla global ajustados con los 46 días (F1 + F2 + F3) en lugar de solo F2 + F3.

m10 usa solo los folds que tienen TODOS los miembros; los miembros viejos guardan F1 en archivos aparte (los que usa el
juez b7: F1_MIEMBROS, F1_FNO, y `<x>_f1.npz` de los nuevos). Este script une F2/F3 y F1 de cada miembro en
`oof/m3_<nombre>.npz` (oof_idx/oof_P, y test_P si el original lo tiene), con el mismo relleno de canales que el juez para
los especialistas (vesp: RH y T de t3c; rht: U y V de t3c). Imprime la lista nombre=ruta para m10.

Uso: python experiments/p5b_pesos_46dias.py nombre=oof/x.npz[:oof/x_test.npz],oof/x_f1.npz ...  (los nuevos)
     (los miembros base salen de submissions/sub_20_global.json)
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402
from b4_hora00 import F1_FNO, leer_f1  # noqa: E402


def main():
    fs = {x["nombre"]: np.asarray(x["val_eval"]) for x in D.folds()}
    base = [m.split("=", 1) for m in json.load(open(os.path.join(AQUI, "..", "submissions", "sub_20_global.json")))["modelos"]]
    f1map = {**F1_MIEMBROS, **F1_FNO}
    miembros = [(n, r, f1map[n]) for n, r in base]
    for x in sys.argv[1:]:
        n, rr = x.split("=", 1)
        r, f1 = rr.split(",")
        miembros.append((n, r, f1))
    i23 = np.concatenate([fs["F2"], fs["F3"]])
    F1 = {n: leer_f1(f1, fs["F1"]) for n, _, f1 in miembros}
    for n, c in CANALES.items():                       # como el juez: canales no aprendidos = t3c
        otros = [k for k in range(4) if k not in c]
        F1[n][..., otros] = F1["t3c"][..., otros]
    salida = []
    for n, r, _ in miembros:
        r_oof, _, r_test = r.partition(":")
        P23 = leer_f1(r_oof, i23)
        extra = {}
        src = np.load(os.path.join(AQUI, r_test or r_oof))
        if "test_P" in src.files:
            extra = {"test_idx": src["test_idx"], "test_P": src["test_P"]}
        ruta = f"oof/m3_{n}.npz"
        np.savez(os.path.join(AQUI, ruta), oof_idx=np.concatenate([i23, fs["F1"]]),
                 oof_P=np.concatenate([P23, F1[n]]).astype(np.float32), **extra)
        salida.append(f"{n}={ruta}")
    print(" ".join(salida))


if __name__ == "__main__":
    main()
