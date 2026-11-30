"""Juez de candidatos del plan v5.1: ¿cuánto suma un OOF nuevo a la mezcla de una submission?
Pesos por variable en el símplex ajustados en un fold y evaluados en el otro (F2 → F3 y F3 → F2), con o sin los
pesos de importancia hacia el test (I4, --iw). Informa Δ por fold y la correlación del error con t3c.

Uso:
  python experiments/a4_miembro_nuevo.py nuevo=oof/q_gru_e30.npz                 # agrega un miembro
  python experiments/a4_miembro_nuevo.py t3c=oof/o_t3c_tta.npz#oof_P_tta0.25 --base-reemplazo t3c=oof/o_t3c_tta.npz
      # reemplaza un miembro (aquí: t3c con y sin TTA, mismos modelos)
Un OOF se da como ruta.npz o ruta.npz#clave (por defecto oof_P).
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


def leer(spec, idx):
    ruta, _, clave = spec.partition("#")
    o = np.load(ruta if os.path.isabs(ruta) else os.path.join(AQUI, ruta))
    pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
    return D.recorte_fisico(o[clave or "oof_P"][[pos[i] for i in idx]])


def cruzado(M, Y, fo, idx, iw):
    """Score de cada fold con los pesos ajustados en el otro; devuelve {fold: score}."""
    out = {}
    for tr, te in (("F2", "F3"), ("F3", "F2")):
        m = fo == tr
        wh = None
        if iw:
            wh = np.zeros(len(idx)); wh[m] = D.pesos_iw(idx[m], lam=iw)
        P = np.zeros_like(Y)
        for k in range(4):
            w = E.mejores_pesos(M, Y, m, k, w_h=wh)
            P[..., k] = sum(wi * p[..., k] for wi, p in zip(w, M))
        out[te] = D.score(D.recorte_fisico(P[fo == te]), Y[fo == te])["score_oficial"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cambios", nargs="+", help="nombre=oof.npz[#clave]: agrega (nombre nuevo) o reemplaza (nombre existente)")
    ap.add_argument("--sub", default="submissions/sub_09_8_con_10_semillas.json")
    ap.add_argument("--iw", type=float, default=1.0, help="λ de I4 (0 = sin pesos de importancia)")
    ap.add_argument("--base-reemplazo", default="", help="nombre=oof para la referencia (p. ej. t3c sin TTA, mismos modelos)")
    a = ap.parse_args()
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    idx = np.concatenate([f["F2"], f["F3"]]); fo = np.array(["F2"] * len(f["F2"]) + ["F3"] * len(f["F3"]))
    Y = d["Ytr"][idx]
    j = json.load(open(os.path.join(AQUI, "..", a.sub)))
    base = {m.split("=", 1)[0]: m.split("=", 1)[1].split(":")[0] for m in j["modelos"]}
    if a.base_reemplazo:
        n, r = a.base_reemplazo.split("=", 1); base[n] = r
    M0 = {n: leer(r, idx) for n, r in base.items()}
    M1 = dict(M0)
    for c in a.cambios:
        n, r = c.split("=", 1); M1[n] = leer(r, idx)
    s0, s1 = cruzado(list(M0.values()), Y, fo, idx, a.iw), cruzado(list(M1.values()), Y, fo, idx, a.iw)
    print(f"mezcla {a.sub} (iw {a.iw:g}) · referencia F2 {s0['F2']:.4f} F3 {s0['F3']:.4f} | con el cambio F2 {s1['F2']:.4f} "
          f"F3 {s1['F3']:.4f} | Δ F2 {s1['F2'] - s0['F2']:+.4f} Δ F3 {s1['F3'] - s0['F3']:+.4f} | "
          f"Δ CV {np.mean(list(s1.values())) - np.mean(list(s0.values())):+.4f}")
    for c in a.cambios:
        n = c.split("=", 1)[0]; P = M1[n]
        s = {k: D.score(P[fo == k], Y[fo == k])["score_oficial"] for k in ("F2", "F3")}
        cor = [float(np.corrcoef((P[..., k] - Y[..., k]).ravel(), (M0["t3c"][..., k] - Y[..., k]).ravel())[0, 1])
               for k in range(4)]
        print(f"  {n}: solo F2 {s['F2']:.4f} F3 {s['F3']:.4f} | corr. del error con t3c (RH, T, U, V) "
              f"{np.round(cor, 3).tolist()}")


if __name__ == "__main__":
    main()
