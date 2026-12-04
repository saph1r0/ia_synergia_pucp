"""Juez doble para cambios pensados para el test (julio–agosto): reemplaza miembros en la mezcla de una submission y
compara contra la misma mezcla con la referencia pareada, con pesos por variable ajustados en un fold y evaluados en el
otro (F2 → F3 y F3 → F2). Informa el juez normal y el juez ponderado a la mezcla de regímenes del test (`pesos_iw`, λ = 1).

Uso:
  python experiments/a10_juez_doble.py t3c=oof/iw_t3c_l05.npz --ref t3c=oof/o_t3c_tta.npz#oof_P_sintta
"""
import argparse
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a4_miembro_nuevo import leer  # noqa: E402


def cruzado(M, Y, fo, idx, wj):
    """{fold: (score normal, score ponderado)} con los pesos ajustados en el otro fold (sin IW en el ajuste)."""
    out = {}
    for tr, te in (("F2", "F3"), ("F3", "F2")):
        m = fo == tr
        P = np.zeros_like(Y)
        for k in range(4):
            w = E.mejores_pesos(M, Y, m, k)
            P[..., k] = sum(wi * p[..., k] for wi, p in zip(w, M))
        e = fo == te
        Pe = D.recorte_fisico(P[e])
        out[te] = (D.score(Pe, Y[e])["score_oficial"], D.score(Pe, Y[e], w=wj[e])["score_oficial"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cambios", nargs="+", help="nombre=oof.npz[#clave] que reemplaza (o agrega) un miembro")
    ap.add_argument("--ref", nargs="*", default=[], help="nombre=oof.npz[#clave]: referencia pareada del miembro reemplazado")
    ap.add_argument("--sub", default="submissions/sub_12_plan_v6.json")
    a = ap.parse_args()
    raiz = os.path.join(AQUI, "..")
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    idx = np.concatenate([f["F2"], f["F3"]])
    fo = np.array(["F2"] * len(f["F2"]) + ["F3"] * len(f["F3"]))
    Y = d["Ytr"][idx]
    # juez ponderado: cada hora pesa p_test/p_val de su régimen, calculado por fold (la referencia es el propio fold)
    wj = np.zeros(len(idx))
    for nf in ("F2", "F3"):
        wj[fo == nf] = D.pesos_iw(idx[fo == nf], lam=1.0)
    base = {}
    for m in json.load(open(os.path.join(raiz, a.sub)))["modelos"]:
        n, r = m.split("=", 1)
        base[n] = r.split(":")[0]
    M0 = {n: leer(r, idx) for n, r in base.items()}
    for spec in a.ref:
        n, r = spec.split("=", 1); M0[n] = leer(r, idx)
    M1 = dict(M0)
    for spec in a.cambios:
        n, r = spec.split("=", 1); M1[n] = leer(r, idx)
    s0, s1 = cruzado(list(M0.values()), Y, fo, idx, wj), cruzado(list(M1.values()), Y, fo, idx, wj)
    for j, nom in ((0, "normal"), (1, "ponderado al test")):
        print(f"juez {nom:17s}: referencia F2 {s0['F2'][j]:.4f} F3 {s0['F3'][j]:.4f} | con el cambio F2 {s1['F2'][j]:.4f} "
              f"F3 {s1['F3'][j]:.4f} | Δ F2 {s1['F2'][j] - s0['F2'][j]:+.4f} Δ F3 {s1['F3'][j] - s0['F3'][j]:+.4f}")
    for spec in a.cambios:
        n = spec.split("=", 1)[0]
        s = {nf: D.score(M1[n][fo == nf], Y[fo == nf])["score_oficial"] for nf in ("F2", "F3")}
        print(f"  {n} solo: F2 {s['F2']:.4f} F3 {s['F3']:.4f}")
        if n in M0 and M0[n] is not M1[n]:                # el miembro solo contra su referencia, con los dos jueces
            sc = lambda P, nf, w=None: D.score(P[fo == nf], Y[fo == nf], w=w)["score_oficial"]
            dn = [sc(M1[n], nf) - sc(M0[n], nf) for nf in ("F2", "F3")]
            dp = [sc(M1[n], nf, wj[fo == nf]) - sc(M0[n], nf, wj[fo == nf]) for nf in ("F2", "F3")]
            print(f"  {n} solo vs su referencia: juez normal Δ F2 {dn[0]:+.4f} Δ F3 {dn[1]:+.4f} | "
                  f"ponderado al test Δ F2 {dp[0]:+.4f} Δ F3 {dp[1]:+.4f}")


if __name__ == "__main__":
    main()
