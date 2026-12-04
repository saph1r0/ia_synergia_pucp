"""
B3 · Variantes de la mezcla del #17 que usan el tiempo, sobre los OOF (sin entrenar redes). Pesos y parámetros ajustados
en un fold y evaluados en el otro (F2 → F3 y F3 → F2), juez normal y ponderado al test, como b1_posproceso.py.

Variantes:
  pesos día/noche   pesos por variable separados para 00–09 UTC (noche en Lima) y 12–21 UTC (día)
  pesos por hora    pesos por variable y hora UTC evaluada (8 juegos)
  suavizado ±3 h    P'(t) = (1 − 2β)·P(t) + β·(P(t−3 h) + P(t+3 h)), con β por variable ajustado en el otro fold
                    (en el borde del período se usa el vecino que exista)
  suav. + día/noche las dos cosas juntas

Con --rep miembro=oof/X.npz (repetible) las variantes usan los miembros reemplazados; la base sigue siendo el #17 tal cual.

Uso: python experiments/b3_mezcla_tiempo.py [--sub submissions/sub_17_fno_u2w_corr.json] [--rep t3c=oof/pd_t3c_dann01.npz]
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
from b1_posproceso import mezcla  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", default="submissions/sub_17_fno_u2w_corr.json")
    ap.add_argument("--rep", action="append", default=[])
    a = ap.parse_args()
    d = D.cargar()
    fs = {x["nombre"]: x for x in D.folds()}
    idx = np.concatenate([fs["F2"]["val_eval"], fs["F3"]["val_eval"]])
    fo = np.array(["F2"] * len(fs["F2"]["val_eval"]) + ["F3"] * len(fs["F3"]["val_eval"]))
    Y = d["Ytr"][idx]
    wj = np.zeros(len(idx))
    for nf in ("F2", "F3"):
        wj[fo == nf] = D.pesos_iw(idx[fo == nf], lam=1.0)
    mods = [m.split("=", 1) for m in json.load(open(os.path.join(AQUI, "..", a.sub)))["modelos"]]
    rep = dict(r.split("=", 1) for r in a.rep)
    M0 = [leer(r.split(":")[0], idx) for _, r in mods]
    M = [leer(rep[n], idx) if n in rep else m for (n, _), m in zip(mods, M0)]
    if rep:
        print("reemplazos:", rep)
    ch = D.catalogo_horas(); ch = ch[ch.conjunto == "train"].set_index("idx")
    hora = ch.loc[idx, "hora_utc"].to_numpy()
    t = ch.loc[idx, "time"].astype(str).to_numpy()
    tt = np.array([np.datetime64(f"{x[:4]}-{x[4:6]}-{x[6:8]}T{x[8:10]}:00") for x in t])
    pos = {v: i for i, v in enumerate(tt)}
    h3 = np.timedelta64(3, "h")
    ant = np.array([pos.get(x - h3, -1) for x in tt]); sig = np.array([pos.get(x + h3, -1) for x in tt])
    ant = np.where(ant < 0, sig, ant); sig = np.where(sig < 0, ant, sig)     # borde: el vecino que exista
    print(f"vecinos ±3 h: {(ant >= 0).mean():.3f} de las horas tienen al menos uno")
    ant = np.where(ant < 0, np.arange(len(idx)), ant); sig = np.where(sig < 0, np.arange(len(idx)), sig)

    def pesos_grupo(grupo, mt):
        """Pesos por variable y por valor de `grupo` (ajustados en mt)."""
        out = {}
        for g in np.unique(grupo):
            out[g] = [E.mejores_pesos(M, Y, mt & (grupo == g), k) for k in range(4)]
        return out

    def mezcla_grupo(grupo, mt, MM=None):
        nonlocal M
        if MM is not None:
            M, MM = MM, M
        W = pesos_grupo(grupo, mt)
        P = np.zeros_like(Y)
        for g, Wg in W.items():
            s = grupo == g
            P[s] = mezcla([m[s] for m in M], Wg)
        if MM is not None:
            M = MM
        return P

    def suaviza(P, mt):
        """β por variable por mínimos cuadrados en mt: y − P = β·(vec − 2P)."""
        V = P[ant] + P[sig] - 2 * P
        Q = P.copy()
        for k in range(4):
            r = (Y[mt][..., k] - P[mt][..., k]).astype(np.float64); v = V[mt][..., k].astype(np.float64)
            b = float((r * v).sum() / (v * v).sum())
            Q[..., k] = P[..., k] + b * V[..., k]
            suaviza.betas.append(round(b, 3))
        return Q
    suaviza.betas = []

    noche = (hora <= 9).astype(int)
    uno = np.zeros(len(idx), int)
    variantes = [
        ("base (#17 cruzado)", lambda mt: mezcla_grupo(uno, mt, M0)),
        ("reemplazos", lambda mt: mezcla_grupo(uno, mt)),
        ("pesos día/noche", lambda mt: mezcla_grupo(noche, mt)),
        ("pesos por hora", lambda mt: mezcla_grupo(hora, mt)),
        ("suavizado ±3 h", lambda mt: suaviza(mezcla_grupo(uno, mt), mt)),
        ("suav. + día/noche", lambda mt: suaviza(mezcla_grupo(noche, mt), mt)),
    ]
    r0 = None
    for nom, fn in variantes:
        res = {}
        for tr, te in (("F2", "F3"), ("F3", "F2")):
            mt, me = fo == tr, fo == te
            P = D.recorte_fisico(fn(mt))
            res[te] = (D.score(P[me], Y[me])["score_oficial"], D.score(P[me], Y[me], w=wj[me])["score_oficial"])
        r0 = r0 or res
        print(f"{nom:22s} normal F2 {res['F2'][0]:.4f} F3 {res['F3'][0]:.4f} (Δ {res['F2'][0] - r0['F2'][0]:+.4f} "
              f"{res['F3'][0] - r0['F3'][0]:+.4f}) | ponderado Δ {res['F2'][1] - r0['F2'][1]:+.4f} "
              f"{res['F3'][1] - r0['F3'][1]:+.4f}", flush=True)
    print("β del suavizado (RH, T, U, V; ajuste en F2 y en F3, por variante):", suaviza.betas)


if __name__ == "__main__":
    main()
