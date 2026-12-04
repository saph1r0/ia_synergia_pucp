"""
B4 · Pesos propios para las 00 UTC. El WRF se reinicia a las 00 UTC: a esa hora el objetivo es casi la condición inicial
(score de la mezcla 0.83 vs 0.44–0.52 en las demás horas) y los pesos globales del #17 (dominados por las horas difíciles)
no le sirven: b3 0.859, u3 0.851, análogos 0.871 > mezcla 0.832; la FNO (0.683) pesa mucho en la mezcla global.

Variantes (las 7 horas restantes siempre con los pesos globales del #17):
  00 propio            pesos por variable ajustados solo en las 00 UTC con los 9 miembros
  00 propio + extras   ídem con ridge, ridge_w y análogos como candidatos extra (solo a las 00 UTC)
Pesos ajustados en un fold y evaluados en el otro (F2 → F3, F3 → F2), juez normal y ponderado al test; con --f1 además
F1 con pesos de F2+F3 (control de mayo con los miembros que tienen F1).

Uso: python experiments/b4_hora00.py [--sub submissions/sub_17_fno_u2w_corr.json]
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
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402

F1_FNO = {"fno": "oof/fno_v1_f1.npz", "fno_u2": "oof/fno_u2_f1.npz", "fno_u2w": "oof/fno_u2w_f1.npz",
          "fno_an": "oof/fno_an5_f1.npz"}


F1_EXTRA = {}                                       # ruta F2F3 -> ruta F1 (candidatos de --mas con F1 aparte)


def leer_f1(ruta, i1):
    """Lee las horas i1 de un .npz de miembro (oof_idx) o de un archivo de base con {F}_val_idx/{F}_val_P."""
    z = np.load(os.path.join(AQUI, ruta))
    if ruta in F1_EXTRA and not np.isin(i1, z["oof_idx"]).all():
        return leer(F1_EXTRA[ruta], i1)
    for F in ("F1", "F2", "F3"):
        if f"{F}_val_idx" in z.files and np.isin(i1, z[f"{F}_val_idx"]).all():
            pos = {k: i for i, k in enumerate(z[f"{F}_val_idx"])}
            return z[f"{F}_val_P"][[pos[k] for k in i1]].astype(np.float32)
    return leer(ruta, i1)

EXTRAS = {"ridge": "oof/ridge_M1_24h.npz", "ridge_w": "oof/ridge_M1w_24h.npz", "analogos": "oof/analogos_v2_24h.npz"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", default="submissions/sub_17_fno_u2w_corr.json")
    ap.add_argument("--hora", type=int, default=0)
    ap.add_argument("--nuevo", action="append", default=[],
                    help="miembro nuevo de la mezcla GLOBAL (todas las horas): nombre=oof_F2F3.npz,oof_F1.npz (repetible)")
    ap.add_argument("--mas", action="append", default=[], help="candidato extra a la hora: nombre=oof/X.npz (repetible)")
    a = ap.parse_args()
    for m in a.mas:                                  # nombre=oof_F2F3.npz[,oof_F1.npz]
        n, r = m.split("=", 1); EXTRAS[n] = r.split(",")[0]
        if "," in r:
            F1_EXTRA[r.split(",")[0]] = r.split(",")[1]
    d = D.cargar()
    fs = {x["nombre"]: x for x in D.folds()}
    idx = np.concatenate([fs["F2"]["val_eval"], fs["F3"]["val_eval"]])
    fo = np.array(["F2"] * len(fs["F2"]["val_eval"]) + ["F3"] * len(fs["F3"]["val_eval"]))
    Y = d["Ytr"][idx]
    wj = np.zeros(len(idx))
    for nf in ("F2", "F3"):
        wj[fo == nf] = D.pesos_iw(idx[fo == nf], lam=1.0)
    mods = [m.split("=", 1) for m in json.load(open(os.path.join(AQUI, "..", a.sub)))["modelos"]]
    M = [leer(r.split(":")[0], idx) for _, r in mods]
    X = [leer(r, idx) for r in EXTRAS.values()]
    ch = D.catalogo_horas(); ch = ch[ch.conjunto == "train"].set_index("idx")
    h0 = ch.loc[idx, "hora_utc"].to_numpy() == a.hora

    def corre(cands):
        res, pesos = {}, {}
        for tr, te in (("F2", "F3"), ("F3", "F2")):
            mt, me = fo == tr, fo == te
            P = mezcla(M, [E.mejores_pesos(M, Y, mt, k) for k in range(4)])
            if cands is not None:
                W0 = [E.mejores_pesos(cands, Y, mt & h0, k) for k in range(4)]
                P[h0] = mezcla([c[h0] for c in cands], W0)
                pesos[tr] = np.round(np.array(W0), 3)
            P = D.recorte_fisico(P)
            res[te] = (D.score(P[me], Y[me])["score_oficial"], D.score(P[me], Y[me], w=wj[me])["score_oficial"],
                       D.score(P[me & h0], Y[me & h0])["score_oficial"])
        return res, pesos

    # control F1 (mayo): pesos ajustados con F2+F3 (globales y de las 00 UTC), aplicados a F1
    i1 = fs["F1"]["val_eval"]; Y1 = d["Ytr"][i1]
    h1 = ch.loc[i1, "hora_utc"].to_numpy() == a.hora
    M1 = {n: leer_f1({**F1_MIEMBROS, **F1_FNO}[n], i1) for n, _ in mods}
    for n, c in CANALES.items():
        otros = [k for k in range(4) if k not in c]; M1[n][..., otros] = M1["t3c"][..., otros]
    M1 = list(M1.values()); X1 = [leer_f1(r, i1) for r in EXTRAS.values()]
    todo = np.ones(len(idx), bool)
    P1 = mezcla(M1, [E.mejores_pesos(M, Y, todo, k) for k in range(4)])
    f1 = {"base": D.score(D.recorte_fisico(P1), Y1)["score_oficial"]}
    f1_00 = {"base": D.score(D.recorte_fisico(P1[h1]), Y1[h1])["score_oficial"]}
    for nom, c, c1 in (("00 propio", M, M1), ("00 propio + extras", M + X, M1 + X1)):
        W0 = [E.mejores_pesos(c, Y, h0, k) for k in range(4)]
        Q = P1.copy(); Q[h1] = mezcla([m[h1] for m in c1], W0)
        f1[nom] = D.score(D.recorte_fisico(Q), Y1)["score_oficial"]
        f1_00[nom] = D.score(D.recorte_fisico(Q[h1]), Y1[h1])["score_oficial"]
    print("F1 (pesos de F2+F3): " + " | ".join(f"{k} {v:.4f} (Δ {v - f1['base']:+.4f}; {a.hora:02d} UTC {f1_00[k]:.4f})"
                                                for k, v in f1.items()))
    # regla de 46 días (como a7): F2 con pesos de F3, F3 con pesos de F2, F1 con pesos de F2+F3; bootstrap por días
    # con --nuevo, la variante usa M + nuevos en la mezcla global (y como candidatos de la hora); la base sigue siendo M
    N = [leer(r.split(",")[0], idx) for r in (x.split("=", 1)[1] for x in a.nuevo)]
    N1 = [leer(r.split(",")[1], i1) for r in (x.split("=", 1)[1] for x in a.nuevo)]
    if a.nuevo:
        print("miembros nuevos de la mezcla global:", [x.split("=")[0] for x in a.nuevo])
    MN, MN1 = M + N, M1 + N1
    for nom, c, c1 in (("00 propio", MN, MN1), ("00 propio + extras", MN + X, MN1 + X1)):
        P0, P1, YY, dias, dk = [], [], [], [], {}
        for te, mt in (("F2", fo == "F3"), ("F3", fo == "F2"), ("F1", todo)):
            if te == "F1":
                Mb, MNb, cb, he, Ye, ie = M1, MN1, c1, h1, Y1, i1
            else:
                me = fo == te
                Mb, MNb, cb = [m[me] for m in M], [m[me] for m in MN], [m[me] for m in c]
                he, Ye, ie = h0[me], Y[me], idx[me]
            p0 = mezcla(Mb, [E.mejores_pesos(M, Y, mt, k) for k in range(4)])
            p1 = mezcla(MNb, [E.mejores_pesos(MN, Y, mt, k) for k in range(4)]) if N else p0.copy()
            p1[he] = mezcla([m[he] for m in cb], [E.mejores_pesos(c, Y, mt & h0, k) for k in range(4)])
            p0, p1 = D.recorte_fisico(p0), D.recorte_fisico(p1)
            dk[te] = D.score(p1, Ye)["score_oficial"] - D.score(p0, Ye)["score_oficial"]
            P0.append(p0); P1.append(p1); YY.append(Ye); dias += [f"{te}{x[:8]}" for x in d["ttr"][ie]]
        P0, P1, YY, dias = np.concatenate(P0), np.concatenate(P1), np.concatenate(YY), np.array(dias)
        sc = lambda P, Yk: D.score(P, Yk)["score_oficial"]
        obs = sc(P1, YY) - sc(P0, YY)
        ud = np.unique(dias); pos = {x: np.where(dias == x)[0] for x in ud}
        rng = np.random.default_rng(0); bs = []
        for _ in range(400):
            m = np.concatenate([pos[ud[i]] for i in rng.integers(0, len(ud), len(ud))])
            bs.append(sc(P1[m], YY[m]) - sc(P0[m], YY[m]))
        lo, hi = np.percentile(bs, [5, 95]); neg = sum(v < 0 for v in dk.values())
        print(f"{nom}: Δ F1 {dk['F1']:+.4f}  Δ F2 {dk['F2']:+.4f}  Δ F3 {dk['F3']:+.4f} | 46 días Δ {obs:+.5f} "
              f"IC90 [{lo:+.4f}, {hi:+.4f}] P(Δ>0) {np.mean(np.array(bs) > 0):.2f} -> "
              f"{'PASA' if lo > 0 and neg <= 1 else 'NO PASA'}", flush=True)

    r0, _ = corre(None)
    for nom, c, nm in (("base (#17 cruzado)", None, []), ("00 propio", M, [n for n, _ in mods]),
                       ("00 propio + extras", M + X, [n for n, _ in mods] + list(EXTRAS))):
        r, W = corre(c) if c is not None else (r0, {})
        print(f"{nom:20s} normal F2 {r['F2'][0]:.4f} F3 {r['F3'][0]:.4f} (Δ {r['F2'][0] - r0['F2'][0]:+.4f} "
              f"{r['F3'][0] - r0['F3'][0]:+.4f}) | ponderado Δ {r['F2'][1] - r0['F2'][1]:+.4f} {r['F3'][1] - r0['F3'][1]:+.4f}"
              f" | solo {a.hora:02d} UTC: F2 {r['F2'][2]:.4f} F3 {r['F3'][2]:.4f}", flush=True)
        for tr, w in W.items():
            for k, v in enumerate(D.VARS):
                print(f"    pesos ({tr}) {v}: " + ", ".join(f"{n} {x:.2f}" for n, x in zip(nm, w[k]) if x > 0.005))


if __name__ == "__main__":
    main()
