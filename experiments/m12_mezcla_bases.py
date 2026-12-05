"""
M12d · Base de 24 h = mezcla fija de dos bases (objetivo 0.53, iteración 115).

P = w·A + (1 − w)·B por contexto (F1, F2, F3, final) y parte (trn, val), con los índices de A. Las dos bases ya son
honestas en `trn` (A: núcleo cruzado por 5 bloques de días; B: análogos cruzados por bloques de 7 días con embargo).
Uso: python experiments/m12_mezcla_bases.py oof/nhvw25_24h.npz oof/analogos_v2_24h.npz 0.7 oof/mx_24h.npz
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    fa, fb, w, sal = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    A, B = np.load(os.path.join(AQUI, fa)), np.load(os.path.join(AQUI, fb))
    out = {}
    for ctx in ("F1", "F2", "F3", "final"):
        for parte in ("trn", "val"):
            ia, ib = A[f"{ctx}_{parte}_idx"], B[f"{ctx}_{parte}_idx"]
            pos = {k: i for i, k in enumerate(ib.tolist())}
            falta = [k for k in ia.tolist() if k not in pos]
            assert not falta, (ctx, parte, len(falta))
            Pb = B[f"{ctx}_{parte}_P"][[pos[k] for k in ia.tolist()]].astype(np.float32)
            out[f"{ctx}_{parte}_idx"] = ia
            out[f"{ctx}_{parte}_P"] = (w * A[f"{ctx}_{parte}_P"].astype(np.float32) + (1 - w) * Pb).astype(np.float32)
            print(ctx, parte, len(ia))
    np.savez_compressed(os.path.join(AQUI, sal), **out)
    print("Guardado", sal)


if __name__ == "__main__":
    main()
