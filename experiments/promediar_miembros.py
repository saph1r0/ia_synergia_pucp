"""Sexta tanda (it. 245+): promedio fijo de miembros (val, F1 o test) con pesos dados, mismas horas.
Uso: python experiments/promediar_miembros.py oof/salida.npz oof/a.npz:0.5 oof/b.npz:0.5
(rutas relativas a experiments/; sirve para archivos de validación {oof_idx, oof_P} y de test {test_idx, test_P})."""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    sal, partes = sys.argv[1], sys.argv[2:]
    acum, idx, clave, wsum = None, None, None, 0.0
    for p in partes:
        ruta, _, w = p.rpartition(":")
        w = float(w)
        z = np.load(os.path.join(AQUI, ruta))
        c = "test" if "test_P" in z.files else "oof"
        if idx is None:
            idx, clave = z[f"{c}_idx"], c
            acum = np.zeros(z[f"{c}_P"].shape, np.float64)
        assert c == clave and (z[f"{c}_idx"] == idx).all(), f"horas distintas en {ruta}"
        acum += w * z[f"{c}_P"].astype(np.float64); wsum += w
    out = {f"{clave}_idx": idx, f"{clave}_P": (acum / wsum).astype(np.float32)}
    if clave == "oof":
        z0 = np.load(os.path.join(AQUI, partes[0].rpartition(":")[0]))
        if "folds" in z0.files:
            out["folds"] = z0["folds"]
    np.savez_compressed(os.path.join(AQUI, sal), **out)
    print(sal, clave, out[f"{clave}_P"].shape, "pesos", [p.rpartition(":")[2] for p in partes])


if __name__ == "__main__":
    main()
