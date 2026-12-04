"""
B5 · ¿Ajustar los pesos globales de la mezcla con más días ayuda? Hoy se ajustan con F2+F3 (29 días) porque los OOF de
las FNO no traen F1; F1 existe en archivos aparte. Compara, en cada fold evaluado (F2, F3), pesos de UN fold (como el
juez actual: F2 con pesos de F3) contra pesos de DOS folds (F2 con pesos de F1+F3). Mezcla global del #20 (10 miembros).
Uso: python experiments/b5_pesos_3folds.py
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402
from b1_posproceso import mezcla  # noqa: E402
from b4_hora00 import F1_FNO, leer_f1  # noqa: E402

F1_FNO["fno_an"] = "oof/fno_an5_f1.npz"


def main():
    d = D.cargar()
    fs = {x["nombre"]: x["val_eval"] for x in D.folds()}
    mods = [m.split("=", 1) for m in json.load(open(os.path.join(AQUI, "..", "submissions/sub_20_global.json")))["modelos"]]
    M, Y = {}, {}
    for F in ("F1", "F2", "F3"):
        i = fs[F]
        Mf = {n: leer_f1(r.split(":")[0] if F != "F1" else {**F1_MIEMBROS, **F1_FNO}[n], i) for n, r in mods}
        if F == "F1":
            for n, c in CANALES.items():
                otros = [k for k in range(4) if k not in c]; Mf[n][..., otros] = Mf["t3c"][..., otros]
        M[F] = [D.recorte_fisico(m) for m in Mf.values()]; Y[F] = d["Ytr"][i]
    def pesos(folds):
        Ms = [np.concatenate([M[F][j] for F in folds]) for j in range(len(mods))]
        Yf = np.concatenate([Y[F] for F in folds])
        return [E.mejores_pesos(Ms, Yf, np.ones(len(Yf), bool), k) for k in range(4)]
    sc = lambda P, F: D.score(D.recorte_fisico(P), Y[F])["score_oficial"]
    dif = []
    for te, uno, dos in (("F2", ["F3"], ["F1", "F3"]), ("F3", ["F2"], ["F1", "F2"]), ("F1", ["F2"], ["F2", "F3"])):
        a, b = sc(mezcla(M[te], pesos(uno)), te), sc(mezcla(M[te], pesos(dos)), te)
        print(f"{te}: pesos de {'+'.join(uno)} {a:.4f} | pesos de {'+'.join(dos)} {b:.4f} | Δ {b - a:+.4f}", flush=True)
        if te != "F1":
            dif.append(b - a)
    print(f"media F2/F3 Δ {np.mean(dif):+.4f} -> {'PASA' if min(dif) > 0 and np.mean(dif) >= 0.001 else 'NO PASA'}")


if __name__ == "__main__":
    main()
