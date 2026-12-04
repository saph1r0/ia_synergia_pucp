"""
B1 · Posproceso de la mezcla del #17 sobre los OOF (sin entrenar redes). Pesos y parámetros ajustados en un fold y
evaluados en el otro (F2 → F3 y F3 → F2), como `a10_juez_doble.py`. Informa juez normal y ponderado al test.

Variantes (cada una contra la mezcla del #17 tal cual):
  polar      viento mezclado en polares: dirección del vector promedio, velocidad = promedio ponderado de las velocidades
             de los miembros (la mezcla de vectores acorta la velocidad: D11, −0.34 a −0.56 m/s)
  escala     el vector (U, V) de la mezcla × α (α ajustado por MSE en el otro fold)
  polar_esc  polar + α
  esc_hora   α por hora UTC evaluada (8 valores)
  esc_reg    α por régimen del GFS (este fuerte / este débil / oeste; D11)
  esc_vel    α por tercil de la velocidad predicha
  gfs        el GFS interpolado como miembro extra de la mezcla

Uso: python experiments/b1_posproceso.py [--sub submissions/sub_17_fno_u2w_corr.json]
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


def mezcla(M, W):
    P = np.zeros_like(M[0])
    for k in range(4):
        P[..., k] = sum(w * m[..., k] for w, m in zip(W[k], M))
    return P


def polar(M, W):
    """Dirección del vector promedio (pesos de U, V) y velocidad = promedio de las velocidades (peso medio de U y V)."""
    P = mezcla(M, W)
    wv = [(a + b) / 2 for a, b in zip(W[2], W[3])]
    vel = sum(w * np.hypot(m[..., 2], m[..., 3]) for w, m in zip(wv, M))
    v0 = np.hypot(P[..., 2], P[..., 3]) + 1e-6
    P[..., 2] *= vel / v0; P[..., 3] *= vel / v0
    return P


def alfa(P, Y, sel):
    """α que minimiza Σ|α·p − y|² en (U, V) de las filas `sel`."""
    p, y = P[sel][..., 2:4].astype(np.float64), Y[sel][..., 2:4]
    return float((p * y).sum() / (p * p).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", default="submissions/sub_17_fno_u2w_corr.json")
    a = ap.parse_args()
    d = D.cargar()
    fs = {x["nombre"]: x for x in D.folds()}
    idx = np.concatenate([fs["F2"]["val_eval"], fs["F3"]["val_eval"]])
    fo = np.array(["F2"] * len(fs["F2"]["val_eval"]) + ["F3"] * len(fs["F3"]["val_eval"]))
    Y = d["Ytr"][idx]
    wj = np.zeros(len(idx))
    for nf in ("F2", "F3"):
        wj[fo == nf] = D.pesos_iw(idx[fo == nf], lam=1.0)
    M = [leer(m.split("=", 1)[1].split(":")[0], idx) for m in json.load(open(os.path.join(AQUI, "..", a.sub)))["modelos"]]
    G = D._feature("gfs", "train")[0][idx]
    ch = D.catalogo_horas(); ch = ch[ch.conjunto == "train"].set_index("idx")
    u = ch.loc[idx, "u_gfs"].to_numpy(); hora = ch.loc[idx, "hora_utc"].to_numpy()
    reg = np.where(u < -1, 0, np.where(u < 0, 1, 2))

    def evalua(nombre, fn):
        res = {}
        for tr, te in (("F2", "F3"), ("F3", "F2")):
            mt, me = fo == tr, fo == te
            P = D.recorte_fisico(fn(mt, me))
            res[te] = (D.score(P[me], Y[me])["score_oficial"], D.score(P[me], Y[me], w=wj[me])["score_oficial"])
        return nombre, res

    W = {tr: [E.mejores_pesos(M, Y, fo == tr, k) for k in range(4)] for tr in ("F2", "F3")}
    otro = lambda mt: "F2" if mt[0] else "F3"          # mt es la máscara del fold de ajuste (F2 va primero)

    def base(mt, me):
        return mezcla(M, W["F2" if mt[0] else "F3"])

    def v_polar(mt, me):
        return polar(M, W["F2" if mt[0] else "F3"])

    def escala_por(grupo, fn_base):
        def f(mt, me):
            P = fn_base(mt, me)
            out = P.copy()
            for gval in np.unique(grupo):
                s_t, s_e = mt & (grupo == gval), me & (grupo == gval)
                if s_t.sum() and s_e.sum():
                    out[s_e, ..., 2:4] = P[s_e, ..., 2:4] * alfa(P, Y, s_t)
            return out
        return f

    uno = np.zeros(len(idx), int)

    def esc_vel(mt, me):
        P = base(mt, me)
        v = np.hypot(P[..., 2], P[..., 3]).mean((1, 2))
        q = np.quantile(v[mt], [1 / 3, 2 / 3])
        return escala_por(np.digitize(v, q), base)(mt, me)

    def con_gfs(mt, me):
        M2 = M + [G]
        Wg = [E.mejores_pesos(M2, Y, mt, k) for k in range(4)]
        return mezcla(M2, Wg)

    variantes = [("base (#17 cruzado)", base), ("polar", v_polar), ("escala α", escala_por(uno, base)),
                 ("polar + α", escala_por(uno, v_polar)), ("α por hora", escala_por(hora, base)),
                 ("α por régimen", escala_por(reg, base)), ("α por tercil de velocidad", esc_vel),
                 ("GFS como miembro", con_gfs)]
    r0 = None
    for nom, fn in variantes:
        n, r = evalua(nom, fn)
        if r0 is None:
            r0 = r
        print(f"{n:28s} normal F2 {r['F2'][0]:.4f} F3 {r['F3'][0]:.4f} (Δ {r['F2'][0] - r0['F2'][0]:+.4f} "
              f"{r['F3'][0] - r0['F3'][0]:+.4f}) | ponderado Δ {r['F2'][1] - r0['F2'][1]:+.4f} "
              f"{r['F3'][1] - r0['F3'][1]:+.4f}", flush=True)
    for tr in ("F2", "F3"):
        P = mezcla(M, W[tr]); print(f"α ajustado en {tr}: {alfa(P, Y, fo == tr):.4f}")


if __name__ == "__main__":
    main()
