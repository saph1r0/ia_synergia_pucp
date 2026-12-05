"""
Especialista de viento (--vars U,V) → miembro de mezcla: copia RH y T de una referencia (t3c), como f_vesp_uv5.npz.
Uso: python experiments/hacer_uv.py oof/vesp_vm60.npz oof/t3c_5s.npz oof/vesp_vm60_uv.npz
     (para F1 la referencia es oof/s_t3c_f1.npz; para el test, claves test_idx/test_P)
Con un 4.º argumento `rht` (especialista --vars RH,T) copia U y V de la referencia en vez de RH y T.
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
esp, ref, sal = (os.path.join(AQUI, x) for x in sys.argv[1:4])
E, R = np.load(esp), np.load(ref)
pre = "test" if "test_P" in E.files else "oof"
ie, ir = E[f"{pre}_idx"], R[f"{pre}_idx"]
pos = {k: i for i, k in enumerate(ir.tolist())}
P = E[f"{pre}_P"].copy()
c = slice(2, 4) if len(sys.argv) > 4 and sys.argv[4] == "rht" else slice(0, 2)
P[..., c] = R[f"{pre}_P"][[pos[k] for k in ie.tolist()]][..., c]
np.savez_compressed(sal, **{f"{pre}_idx": ie, f"{pre}_P": P})
print(f"{sal}: {len(ie)} horas, {'U y V' if c.start == 2 else 'RH y T'} de {sys.argv[2]}")
