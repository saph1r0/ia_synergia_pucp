"""
Iteración 75: arma un miembro con los núcleos lineales por hora (`m12_nucleo00.py --hora h`, uno por hora evaluada):
en cada hora h toma la predicción del núcleo de esa hora. Uso:
  python experiments/m12_combinar_horas.py <prefijo> <salida>     # lee oof/<prefijo>{00,03,...,21}{,_f1,_test}.npz
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

pre, sal = sys.argv[1], sys.argv[2]
d = D.cargar()
for suf, clave, t in (("", "oof", d["ttr"]), ("_f1", "oof", d["ttr"]), ("_test", "test", d["tte"])):
    zs = {h: np.load(os.path.join(AQUI, "oof", f"{pre}{h:02d}{suf}.npz")) for h in range(0, 24, 3)}
    idx = zs[0][f"{clave}_idx"]
    P = zs[0][f"{clave}_P"].copy()
    hh = D.hora(np.asarray(t))[idx]
    for h, z in zs.items():
        assert (z[f"{clave}_idx"] == idx).all()
        P[hh == h] = z[f"{clave}_P"][hh == h]
    np.savez_compressed(os.path.join(AQUI, "oof", f"{sal}{suf}.npz"), **{f"{clave}_idx": idx, f"{clave}_P": P})
    print(f"{sal}{suf}: {len(idx)} horas")
