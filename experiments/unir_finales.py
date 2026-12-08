"""
Une finales de m7 (predicciones del test) entrenados en máquinas distintas: promedio ponderado por número de semillas.
Uso: python experiments/unir_finales.py oof/salida_test.npz oof/a_test.npz:3 oof/b_test.npz:2
(rutas relativas a experiments/; el número tras ':' es cuántas semillas promedia cada archivo).
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    sal, partes = sys.argv[1], sys.argv[2:]
    idx, acum, n = None, None, 0
    for p in partes:
        ruta, _, k = p.rpartition(":")
        k = int(k)
        z = np.load(os.path.join(AQUI, ruta))
        if idx is None:
            idx, acum = z["test_idx"], np.zeros(z["test_P"].shape, np.float64)
        assert (z["test_idx"] == idx).all(), f"{ruta}: test_idx distinto"
        acum += k * z["test_P"].astype(np.float64)
        n += k
    np.savez_compressed(os.path.join(AQUI, sal), test_idx=idx, test_P=(acum / n).astype(np.float32))
    print(sal, "semillas", n, "| partes", partes)


if __name__ == "__main__":
    main()
