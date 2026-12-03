"""Control en F1 para REEMPLAZOS de miembros (propagación de una mejora estructural, como en los saltos #2–#6).
Pesos ajustados en F2+F3 con los miembros reemplazados y evaluados en F1, frente a la mezcla del #9 en F1.
Uso: python experiments/a9_reemplazo_f1.py t3c=oof/A.npz,oof/A_f1.npz vesp=oof/B.npz,oof/B_f1.npz ...
(los especialistas deben venir ya compuestos con las otras variables)."""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a4_miembro_nuevo import leer  # noqa: E402
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402


def main():
    rep = {a.split("=", 1)[0]: a.split("=", 1)[1].split(",") for a in sys.argv[1:]}
    d = D.cargar(); f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    j = json.load(open(os.path.join(AQUI, "..", "submissions/sub_09_8_con_10_semillas.json")))
    rutas = {m.split("=", 1)[0]: m.split("=", 1)[1].split(":")[0] for m in j["modelos"]}
    idx = np.concatenate([f["F2"], f["F3"]]); i1 = f["F1"]
    Yj, Y1 = d["Ytr"][idx], d["Ytr"][i1]

    def f1_base():
        M1 = {n: leer(F1_MIEMBROS[n], i1) for n in rutas}
        for n, ch in CANALES.items():
            otros = [c for c in range(4) if c not in ch]; M1[n][..., otros] = M1["t3c"][..., otros]
        return M1
    res = {}
    for nombre, cambios in (("#9", {}), ("con reemplazos", rep)):
        Mj = {n: leer(cambios[n][0] if n in cambios else r, idx) for n, r in rutas.items()}
        M1 = f1_base()
        for n, (_, r1) in cambios.items():
            M1[n] = leer(r1, i1)
        W = [E.mejores_pesos(list(Mj.values()), Yj, np.ones(len(idx), bool), k) for k in range(4)]
        P = np.zeros_like(Y1)
        for k in range(4):
            P[..., k] = sum(w * m[..., k] for w, m in zip(W[k], M1.values()))
        res[nombre] = D.score(D.recorte_fisico(P), Y1)["score_oficial"]
    d1 = res["con reemplazos"] - res["#9"]
    print(f"F1: #9 {res['#9']:.4f} | con reemplazos {res['con reemplazos']:.4f} | Δ vs #9 {d1:+.4f}")
    sys.exit(0 if d1 >= 0 else 1)


if __name__ == "__main__":
    main()
