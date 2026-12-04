"""
B2 · Barrido de las OOF existentes (experiments/oof/*.npz) como miembro extra de la mezcla del #17.
Pesos por variable ajustados en un fold y evaluados en el otro (F2 → F3 y F3 → F2), juez normal y ponderado al test.
Solo entran los archivos con oof_idx que cubra las horas evaluadas de F2 y F3 (y que no sean ya miembros).
Muchos candidatos = riesgo de elegir por azar: lo que salga arriba se confirma con F1 (regla de 46 días, a7) antes de usarlo.

Uso: python experiments/b2_barrido_miembros.py [--sub ...] [--top 15]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a4_miembro_nuevo import leer  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", default="submissions/sub_17_fno_u2w_corr.json")
    ap.add_argument("--top", type=int, default=15)
    a = ap.parse_args()
    d = D.cargar()
    fs = {x["nombre"]: x for x in D.folds()}
    idx = np.concatenate([fs["F2"]["val_eval"], fs["F3"]["val_eval"]])
    fo = np.array(["F2"] * len(fs["F2"]["val_eval"]) + ["F3"] * len(fs["F3"]["val_eval"]))
    Y = d["Ytr"][idx]
    wj = np.zeros(len(idx))
    for nf in ("F2", "F3"):
        wj[fo == nf] = D.pesos_iw(idx[fo == nf], lam=1.0)
    rutas = [m.split("=", 1)[1].split(":")[0] for m in json.load(open(os.path.join(AQUI, "..", a.sub)))["modelos"]]
    M = [leer(r, idx) for r in rutas]

    # Gram de errores por variable y fold: así cada candidato cuesta solo su fila nueva
    def cruzado(Ms):
        out = {}
        for tr, te in (("F2", "F3"), ("F3", "F2")):
            P = np.zeros_like(Y)
            for k in range(4):
                w = E.mejores_pesos(Ms, Y, fo == tr, k)
                P[fo == te, ..., k] = sum(wi * m[fo == te, ..., k] for wi, m in zip(w, Ms))
            Pe = D.recorte_fisico(P[fo == te])
            out[te] = (D.score(Pe, Y[fo == te])["score_oficial"], D.score(Pe, Y[fo == te], w=wj[fo == te])["score_oficial"])
        return out

    s0 = cruzado(M)
    print(f"#17 cruzado: normal F2 {s0['F2'][0]:.4f} F3 {s0['F3'][0]:.4f} | ponderado F2 {s0['F2'][1]:.4f} F3 {s0['F3'][1]:.4f}")
    ya = {os.path.basename(r) for r in rutas}
    filas = []
    for f in sorted(glob.glob(os.path.join(AQUI, "oof", "*.npz"))):
        b = os.path.basename(f)
        if b in ya or b.endswith("_test.npz") or "_f1" in b or b.startswith(("ridge", "maestro", "humo")):
            continue
        try:
            z = np.load(f)
            if "oof_idx" not in z.files or "oof_P" not in z.files or z["oof_P"].ndim != 4:
                continue
            if not np.isin(idx, z["oof_idx"]).all():
                continue
            C = leer(os.path.join("oof", b), idx)
        except Exception as e:                       # archivos de otros formatos
            print(f"  salto {b}: {e}")
            continue
        s = cruzado(M + [C])
        dn = (s["F2"][0] - s0["F2"][0], s["F3"][0] - s0["F3"][0])
        dp = (s["F2"][1] - s0["F2"][1], s["F3"][1] - s0["F3"][1])
        filas.append((min(dn), b, dn, dp))
        print(f"  {b:32s} normal Δ {dn[0]:+.4f} {dn[1]:+.4f} | ponderado Δ {dp[0]:+.4f} {dp[1]:+.4f}", flush=True)
    print(f"\nTop {a.top} por el peor fold del juez normal:")
    for _, b, dn, dp in sorted(filas, reverse=True)[:a.top]:
        f1 = os.path.exists(os.path.join(AQUI, "oof", b.replace(".npz", "_f1.npz")))
        print(f"  {b:32s} normal Δ {dn[0]:+.4f} {dn[1]:+.4f} | ponderado Δ {dp[0]:+.4f} {dp[1]:+.4f} | F1 {'sí' if f1 else 'no'}")


if __name__ == "__main__":
    main()
