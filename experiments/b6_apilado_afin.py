"""
B6 · Apilado afín de la mezcla global (iteración 28 del objetivo 0.53). Hoy los pesos por variable están en el símplex
(≥ 0 y suman 1). Variantes, por variable, ajustadas en un fold y evaluadas en otro (F2 con F3, F3 con F2, F1 con F2+F3):
  libre      Y ≈ a + Σ w_i·P_i, w sin restricciones (mínimos cuadrados)
  no neg.    Y ≈ a + Σ w_i·P_i, w ≥ 0 (NNLS), sin suma 1
Miembros de la mezcla global del #20 (sub_20_global.json). Regla: Δ > 0 en F1, F2 y F3 y 46 días ≥ +0.001.
Uso: python experiments/b6_apilado_afin.py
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


def ajustar(Ms, Y, k, modo):
    X = np.stack([m[..., k].ravel().astype(np.float64) for m in Ms], 1)
    y = Y[..., k].ravel().astype(np.float64)
    mx, my = X.mean(0), y.mean()
    if modo == "libre":
        w = np.linalg.lstsq(X - mx, y - my, rcond=None)[0]
    else:
        A = X - mx
        G, b = A.T @ A / len(y), A.T @ (y - my) / len(y)  # NNLS: gradiente proyectado sobre la forma normal
        w = np.full(len(G), 1 / len(G)); paso = 1 / np.linalg.eigvalsh(G).max()
        for _ in range(200000):
            w_n = np.maximum(w - paso * (G @ w - b), 0)
            if np.abs(w_n - w).max() < 1e-12:
                break
            w = w_n
    return my - mx @ w, w


def main():
    d = D.cargar()
    fs = {x["nombre"]: x["val_eval"] for x in D.folds()}
    mods = [m.split("=", 1) for m in json.load(open(os.path.join(AQUI, "..", "submissions/sub_20_global.json")))["modelos"]]
    M, Y = {}, {}
    for F in ("F1", "F2", "F3"):
        Mf = {n: leer_f1(r.split(":")[0] if F != "F1" else {**F1_MIEMBROS, **F1_FNO}[n], fs[F]) for n, r in mods}
        if F == "F1":
            for n, c in CANALES.items():
                otros = [k for k in range(4) if k not in c]; Mf[n][..., otros] = Mf["t3c"][..., otros]
        M[F] = [D.recorte_fisico(m) for m in Mf.values()]; Y[F] = d["Ytr"][fs[F]]
    sc = lambda P, F: D.score(D.recorte_fisico(P), Y[F])["score_oficial"]
    planes = (("F2", ["F3"]), ("F3", ["F2"]), ("F1", ["F2", "F3"]))
    P = {"símplex": {}, "libre": {}, "no neg.": {}}
    for te, tr in planes:
        Ms = [np.concatenate([M[F][j] for F in tr]) for j in range(len(mods))]
        Yt = np.concatenate([Y[F] for F in tr])
        P["símplex"][te] = mezcla(M[te], [E.mejores_pesos(Ms, Yt, np.ones(len(Yt), bool), k) for k in range(4)])
        for modo in ("libre", "no neg."):
            Q = np.zeros_like(Y[te])
            for k in range(4):
                a, w = ajustar(Ms, Yt, k, modo)
                Q[..., k] = a + sum(wi * m[..., k] for wi, m in zip(w, M[te]))
                if te == "F1":
                    print(f"  {modo} {D.VARS[k]}: a {a:+.3f}, Σw {w.sum():.3f}, w {np.round(w, 2).tolist()}")
            P[modo][te] = Q
    base = {te: sc(P["símplex"][te], te) for te, _ in planes}
    YY = np.concatenate([Y[F] for F in ("F1", "F2", "F3")])
    s46 = lambda Pm: D.score(D.recorte_fisico(np.concatenate([Pm[F] for F in ("F1", "F2", "F3")])), YY)["score_oficial"]
    for modo in ("libre", "no neg."):
        dd = {te: sc(P[modo][te], te) - base[te] for te, _ in planes}
        d46 = s46(P[modo]) - s46(P["símplex"])
        ok = min(dd.values()) > 0 and d46 >= 0.001
        print(f"{modo:8s} Δ F1 {dd['F1']:+.4f}  Δ F2 {dd['F2']:+.4f}  Δ F3 {dd['F3']:+.4f} | 46 días Δ {d46:+.5f} -> "
              f"{'PASA' if ok else 'NO PASA'}")


if __name__ == "__main__":
    main()
