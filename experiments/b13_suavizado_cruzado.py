"""It. 178: suavizado espacial cruzado del paquete vigente. P' = P + a_v·(G_σ P − P), σ = 1 px, a_v en los otros folds."""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter
sys.path.insert(0, "experiments")
import datos as D  # noqa: E402
z = np.load(sys.argv[1]); sig = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
F = ("F1", "F2", "F3")
P = {f: z[f"{f}_P"].astype(np.float64) for f in F}; B = {f: z[f"{f}_B"].astype(np.float64) for f in F}
Y = {f: z[f"{f}_Y"].astype(np.float64) for f in F}
sc = lambda p, y: D.score(p, y)["score_oficial"]
cat = lambda d, fs: np.concatenate([d[f] for f in fs])
print("control: paquete − base en 46 días", f"{sc(cat(P, F), cat(Y, F)) - sc(cat(B, F), cat(Y, F)):+.6f}")
G = {f: gaussian_filter(P[f], sigma=(0, sig, sig, 0), mode="nearest") for f in F}
planes = (("F2", ["F3"]), ("F3", ["F2"]), ("F1", ["F2", "F3"]))
P2 = {}
for te, tr in planes:
    d, r = cat(G, tr) - cat(P, tr), cat(Y, tr) - cat(P, tr)
    a = [(d[..., k] * r[..., k]).sum() / (d[..., k] ** 2).sum() for k in range(4)]
    P2[te] = D.recorte_fisico((P[te] + np.array(a) * (G[te] - P[te])).astype(np.float32))
    print(te, "a por variable:", np.round(a, 3).tolist(), f"Δ {sc(P2[te], Y[te]) - sc(P[te], Y[te]):+.6f}")
print(f"46 días Δ {sc(cat(P2, F), cat(Y, F)) - sc(cat(P, F), cat(Y, F)):+.6f}")
