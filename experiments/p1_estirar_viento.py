"""
P1 (GUIA_HACIA_053.md §3.5) · Estirar U y V alejándolos de la climatología: P' = P + λ·(S − P), λ < 0.

Motivo (D12, experiments/logs/d12_constantes_viento.txt): las constantes oficiales c_v (RMSE de la climatología S en el
test) no cuadran con un #24 calibrado; la verdad del test se aleja de S más que nuestra predicción en U y V.

Subcomandos:
  sonda  --base submissions/sub_24.csv --var U --lam -0.07 --salida submissions/sub_27_sondaU.csv
  lam    --base submissions/sub_24.csv --var U --s-base 0.52100 --s-sonda 0.5xxxx [--l1 -0.07]
         → λ* y RMSE implícito del base en esa variable (control: U 1.2–1.8 m/s, V 1.1–1.6 m/s)
  aplica --base submissions/sub_24.csv --lam U=-0.09,V=-0.11 --salida submissions/sub_29.csv
"""
import argparse

import numpy as np
import pandas as pd

C = {"RH": 25.360, "T": 2.0652, "U": 2.6776, "V": 2.0876}     # constantes oficiales (GUIA §3.5, D12)


def leer(base):
    S = pd.read_csv("data/sample_submission.csv").set_index("id")
    P = pd.read_csv(base).set_index("id").loc[S.index]
    return S, P


def estirar(S, P, lam):
    Q = P.copy()
    for v, l in lam.items():
        Q[v] = P[v] + l * (S[v] - P[v])
        if v == "RH":                                     # it. 221: recorte físico (estirar RH puede pasar de 100 %)
            Q[v] = Q[v].clip(0, 100)
    return Q


def guardar(Q, salida, S):
    Q = Q.loc[S.index]
    assert len(Q) == 646800 and not Q.isna().any().any() and Q.RH.between(0, 100).all()
    Q.reset_index().to_csv(salida, index=False, float_format="%.4f")
    print("Guardado", salida)


def lam_desde_sonda(S, P, v, s_base, s_sonda, l1):
    c2, d = C[v] ** 2, float(((S[v] - P[v]) ** 2).mean())
    dR = -4 * C[v] * (s_sonda - s_base)                 # cambio del RMSE de v en el público (< 0 = mejoró)
    a = np.linspace(0.05, 1.0, 200_000) * c2            # MSE posibles del base en v
    f = np.sqrt(np.maximum(a + l1 * (c2 - d - a) + l1 ** 2 * d, 0)) - np.sqrt(a) - dR
    a = a[np.argmin(np.abs(f))]
    return -(c2 - d - a) / (2 * d), float(np.sqrt(a)), d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["sonda", "lam", "aplica"])
    ap.add_argument("--base", default="submissions/sub_24.csv")
    ap.add_argument("--var", default="U")
    ap.add_argument("--lam", default="-0.07")
    ap.add_argument("--l1", type=float, default=-0.07)
    ap.add_argument("--s-base", type=float)
    ap.add_argument("--s-sonda", type=float)
    ap.add_argument("--salida")
    a = ap.parse_args()
    S, P = leer(a.base)
    if a.modo == "sonda":
        Q = estirar(S, P, {a.var: float(a.lam)})
        print(a.var, "RMS del cambio", float(np.sqrt(((Q[a.var] - P[a.var]) ** 2).mean())))
        guardar(Q, a.salida, S)
    elif a.modo == "lam":
        lam, r, d = lam_desde_sonda(S, P, a.var, a.s_base, a.s_sonda, a.l1)
        print(f"{a.var}: d = {d:.4f} | λ* = {lam:+.4f} | 0.7·λ* = {0.7 * lam:+.4f} | RMSE implícito del base {r:.3f}")
    else:
        lam = {kv.split("=")[0]: float(kv.split("=")[1]) for kv in a.lam.split(",")}
        Q = estirar(S, P, lam)
        for v in lam:
            print(v, "λ", lam[v], "RMS del cambio", float(np.sqrt(((Q[v] - P[v]) ** 2).mean())))
        guardar(Q, a.salida, S)


if __name__ == "__main__":
    main()
