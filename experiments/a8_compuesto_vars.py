"""Miembro compuesto de un especialista por variables: sus variables + las demás de una base (t3c).
Uso: python experiments/a8_compuesto_vars.py <especialista.npz> <base.npz> <salida.npz> RH,T [--clave oof|test]"""
import sys
import numpy as np
esp, base, sal, vs = sys.argv[1:5]
clave = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == "--clave" else "oof"
VARS = ["RH", "T", "U", "V"]; ch = [VARS.index(v) for v in vs.split(",")]
e, b = np.load(esp), np.load(base)
ki, kp = f"{clave}_idx", f"{clave}_P"
pos = {k: i for i, k in enumerate(b[ki].tolist())}
P = b[kp][[pos[k] for k in e[ki].tolist()]].copy()
P[..., ch] = e[kp][..., ch]
np.savez_compressed(sal, **{ki: e[ki], kp: P})
print(f"compuesto {sal}: {vs} de {esp}, resto de {base} ({P.shape})")
