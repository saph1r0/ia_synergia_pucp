"""
B8 · Transferencia de deriva (objetivo 0.53, iteración 95).
D = K_rec − K_0: el núcleo lineal por hora con recencia menos el mismo sin recencia estima la deriva estacional reciente
de la relación WRF−GFS por píxel, variable y hora. Las U-Net (entrenadas con todo el train por igual) no la ven.
P' = P + β_v · D, con β_v ajustado por mínimos cuadrados en otro fold (F2→F3, F3→F2, F2+F3→F1) y recortado a [0, 1].
Uso: python experiments/b8_deriva.py oof/paq_24.npz oof/nh24w25 oof/nh24      (paquete de `b7 --guardar`)
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

paq, krec, k0 = (os.path.join(AQUI, x) for x in sys.argv[1:4])
z = np.load(paq)
fs = ("F1", "F2", "F3")


def leer(base, F, idx):
    o = np.load(base + ("_f1" if F == "F1" else "") + ".npz")
    pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
    return o["oof_P"][[pos[k] for k in idx.tolist()]].astype(np.float64)


P = {F: D.recorte_fisico(z[f"{F}_P"]).astype(np.float64) for F in fs}
Y = {F: z[f"{F}_Y"].astype(np.float64) for F in fs}
Dd = {F: leer(krec, F, z[f"{F}_idx"]) - leer(k0, F, z[f"{F}_idx"]) for F in fs}
sc = lambda Q, F: D.score(D.recorte_fisico(Q), Y[F])["score_oficial"]
res = {}
for te, tr in (("F3", ["F2"]), ("F2", ["F3"]), ("F1", ["F2", "F3"])):
    b = []
    for k in range(4):
        dl = np.concatenate([Dd[F][..., k].ravel() for F in tr]); r = np.concatenate([(Y[F] - P[F])[..., k].ravel() for F in tr])
        b.append(float(np.clip((dl * r).sum() / (dl * dl).sum(), 0, 1)))
    Q = P[te].copy(); Q += np.array(b) * Dd[te]
    res[te] = (sc(Q, te) - sc(P[te], te), b, Q)
    print(f"{te}: β (RH, T, U, V) = {np.round(b, 3).tolist()} | Δ {res[te][0]:+.5f}")
YY = np.concatenate([Y[F] for F in fs])
d46 = D.score(D.recorte_fisico(np.concatenate([res[F][2] for F in fs])), YY)["score_oficial"] - \
      D.score(D.recorte_fisico(np.concatenate([P[F] for F in fs])), YY)["score_oficial"]
print(f"46 días Δ {d46:+.5f}")
