"""Control F1 (mayo, nunca usado para decidir) contra una base ampliada: miembros del #9 + extras ya aceptados (p. ej. fno).
Pesos por variable ajustados en F2+F3 (como en la submission) y evaluados en F1. Cada candidato se agrega a la base por
separado y se informa Δ F1 frente a la base ampliada. Reutiliza las funciones de `a5_control_f1.py`.

Uso:
  python experiments/a11_control_f1_base.py --extra fno=oof/fno_v1.npz,oof/fno_v1_f1.npz \
      --nuevo fno_rht=oof/c_fno_rht.npz,oof/c_fno_rht_f1.npz
"""
import argparse
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from a5_control_f1 import CANALES, F1_MIEMBROS, leer, mezclar, pesos  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", default="submissions/sub_09_8_con_10_semillas.json")
    ap.add_argument("--extra", action="append", default=[], help="nombre=oof_F2F3.npz,oof_F1.npz ya aceptado (va en la base)")
    ap.add_argument("--nuevo", action="append", default=[], help="nombre=oof_F2F3.npz,oof_F1.npz (candidato)")
    a = ap.parse_args()
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    j_idx = np.concatenate([f["F2"], f["F3"]]); i1 = f["F1"]
    Yj, Y1 = d["Ytr"][j_idx], d["Ytr"][i1]
    j = json.load(open(os.path.join(AQUI, "..", a.sub)))
    rutas = {m.split("=", 1)[0]: m.split("=", 1)[1].split(":")[0] for m in j["modelos"]}
    Mj = {n: leer(r, j_idx) for n, r in rutas.items()}
    M1 = {n: leer(F1_MIEMBROS[n], i1) for n in rutas}
    for n, ch in CANALES.items():                    # especialistas: canales no aprendidos = t3c
        if n in M1:
            otros = [k for k in range(4) if k not in ch]
            M1[n][..., otros] = M1["t3c"][..., otros]
    for ex in a.extra:
        n, r = ex.split("=", 1); rj, r1 = r.split(",")
        Mj[n] = leer(rj, j_idx); M1[n] = leer(r1, i1)
    sc1 = lambda P: D.score(P, Y1)["score_oficial"]
    todo = np.ones(len(j_idx), bool)
    nombre_base = "#9" + "".join(f" + {e.split('=')[0]}" for e in a.extra)
    ref = sc1(mezclar(list(M1.values()), pesos(list(Mj.values()), Yj, todo, j_idx, 0.0)))
    print(f"\nBase {nombre_base}: F1 {ref:.4f}")
    for nv in a.nuevo:
        n, r = nv.split("=", 1); rj, r1 = r.split(",")
        Mj2 = dict(Mj, **{n: leer(rj, j_idx)}); M12 = dict(M1, **{n: leer(r1, i1)})
        s = sc1(mezclar(list(M12.values()), pesos(list(Mj2.values()), Yj, todo, j_idx, 0.0)))
        print(f"  {nombre_base} + {n:12s} F1 {s:.4f}  Δ {s - ref:+.4f}  → {'PASA (Δ ≥ 0)' if s - ref >= 0 else 'NO PASA'}")


if __name__ == "__main__":
    main()
