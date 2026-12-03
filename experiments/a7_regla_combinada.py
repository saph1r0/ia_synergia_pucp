"""Regla combinada (plan v6): ¿un miembro nuevo suma a la mezcla del #9 en los 46 días de examen (F1 + F2 + F3)?
Pesos fuera de muestra: F2 con pesos de F3, F3 con pesos de F2 y F1 con pesos de F2+F3 (como a4 y a5). Se junta la
diferencia de los 3 folds y se mide su incertidumbre con un bootstrap por días (el score se recalcula en cada réplica).
Acepta si el límite inferior del IC90 es > 0 y la diferencia no es negativa en más de un fold.
Uso: python experiments/a7_regla_combinada.py nuevo=oof/X.npz,oof/X_f1.npz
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
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402


def mezcla(Ms, W):
    P = np.zeros_like(Ms[0])
    for k in range(4):
        P[..., k] = sum(w * m[..., k] for w, m in zip(W[k], Ms))
    return D.recorte_fisico(P)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nuevo", help="nombre=oof_F2F3.npz,oof_F1.npz")
    ap.add_argument("--sub", default="submissions/sub_09_8_con_10_semillas.json")
    ap.add_argument("--replicas", type=int, default=400)
    ap.add_argument("--extra", action="append", default=[], help="nombre=oof_F2F3.npz,oof_F1.npz ya aceptado (va en la base)")
    a = ap.parse_args()
    d = D.cargar(); f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    j = json.load(open(os.path.join(AQUI, "..", a.sub)))
    rutas = {m.split("=", 1)[0]: m.split("=", 1)[1].split(":")[0] for m in j["modelos"] if m.split("=", 1)[0] in F1_MIEMBROS}
    n_new, r_new = a.nuevo.split("=", 1); r23, r1 = r_new.split(",")
    M = {k: [leer(r, f[k]) for r in rutas.values()] for k in ("F2", "F3")}
    M1 = {n: leer(F1_MIEMBROS[n], f["F1"]) for n in rutas}
    for n, ch in CANALES.items():
        if n in M1:
            otros = [c for c in range(4) if c not in ch]; M1[n][..., otros] = M1["t3c"][..., otros]
    M["F1"] = list(M1.values())
    for ex in a.extra:                                # miembros ya aceptados después del #9 (p. ej. fno)
        _, rr = ex.split("=", 1); e23, e1 = rr.split(",")
        M["F2"].append(leer(e23, f["F2"])); M["F3"].append(leer(e23, f["F3"])); M["F1"].append(leer(e1, f["F1"]))
    N = {"F2": leer(r23, f["F2"]), "F3": leer(r23, f["F3"]), "F1": leer(r1, f["F1"])}
    Y = {k: d["Ytr"][f[k]] for k in ("F1", "F2", "F3")}
    uno = lambda k: np.ones(len(f[k]), bool)
    def pesos(folds, con):
        Ms = [np.concatenate([M[k][i] for k in folds]) for i in range(len(M["F2"]))]
        if con:
            Ms = Ms + [np.concatenate([N[k] for k in folds])]
        Yf = np.concatenate([Y[k] for k in folds])
        return [E.mejores_pesos(Ms, Yf, np.ones(len(Yf), bool), k) for k in range(4)]
    P0, P1 = {}, {}
    for k, fit in (("F2", ["F3"]), ("F3", ["F2"]), ("F1", ["F2", "F3"])):
        P0[k] = mezcla(M[k], pesos(fit, False)); P1[k] = mezcla(M[k] + [N[k]], pesos(fit, True))
    sc = lambda P, Yk: D.score(P, Yk)["score_oficial"]
    dk = {k: sc(P1[k], Y[k]) - sc(P0[k], Y[k]) for k in P0}
    # bootstrap por días sobre los 46 días juntos (cada fold aporta sus días)
    dias = {k: np.array([s[:8] for s in d["ttr"][f[k]]]) for k in P0}
    todos = [(k, x) for k in P0 for x in np.unique(dias[k])]
    rng = np.random.default_rng(0)
    A0 = np.concatenate([P0[k] for k in P0]); A1 = np.concatenate([P1[k] for k in P0]); AY = np.concatenate([Y[k] for k in P0])
    off = np.cumsum([0] + [len(f[k]) for k in P0])[:-1]; base = dict(zip(P0, off))
    pos = {(k, x): base[k] + np.where(dias[k] == x)[0] for k, x in todos}
    obs = sc(A1, AY) - sc(A0, AY)
    bs = []
    for _ in range(a.replicas):
        s = rng.integers(0, len(todos), len(todos))
        m = np.concatenate([pos[todos[i]] for i in s])
        bs.append(sc(A1[m], AY[m]) - sc(A0[m], AY[m]))
    lo, hi = np.percentile(bs, [5, 95])
    negativos = sum(v < 0 for v in dk.values())
    pasa = lo > 0 and negativos <= 1
    print(f"{n_new}: Δ F1 {dk['F1']:+.4f}  Δ F2 {dk['F2']:+.4f}  Δ F3 {dk['F3']:+.4f} | 46 días Δ {obs:+.4f} "
          f"IC90 [{lo:+.4f}, {hi:+.4f}] P(Δ>0) {np.mean(np.array(bs) > 0):.2f} -> {'PASA' if pasa else 'NO PASA'}")
    sys.exit(0 if pasa else 1)


if __name__ == "__main__":
    main()
