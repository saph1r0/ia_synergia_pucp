"""
Une los OOF de dos corridas de m7 con semillas distintas (mismas horas): oof_P = promedio de todas las semillas.
Uso: python experiments/unir_semillas.py oof/a.npz oof/b.npz oof/salida.npz
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    za, zb = (np.load(os.path.join(AQUI, f)) for f in sys.argv[1:3])
    assert (za["oof_idx"] == zb["oof_idx"]).all()
    sa, sb = [k for k in za.files if k.startswith("oof_P_s")], [k for k in zb.files if k.startswith("oof_P_s")]
    assert not set(sa) & set(sb), "semillas repetidas"
    Ps = {k: za[k] for k in sa} | {k: zb[k] for k in sb}
    P = np.mean([v.astype(np.float64) for v in Ps.values()], 0).astype(np.float32)
    sem = np.concatenate([za["semillas"], zb["semillas"]])
    np.savez_compressed(os.path.join(AQUI, sys.argv[3]), oof_idx=za["oof_idx"], oof_P=P, folds=za["folds"], semillas=sem, **Ps)
    print(sys.argv[3], "semillas", sem.tolist(), len(za["oof_idx"]), "horas")


if __name__ == "__main__":
    main()
