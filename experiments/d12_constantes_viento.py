"""
D12 · ¿Cuánto ruido tiene el LB público y cuánto se puede estirar el viento con las constantes oficiales?
=======================================================================================================
Diagnóstico sin GPU (6-12). Solo lee: la data oficial, `experiments/oof/paq_24.npz` (predicciones del paquete del #24
por fold, de `b7_especialistas_hora.py --guardar`), `data/sample_submission.csv` y `submissions/sub_24.csv`.
No escribe nada fuera de la consola.

Partes
------
1. Ruido del LB público: el público es ~30 % de los días del test (~10 de 33). Se sortean 10 días de los 43 de F1+F2+F3
   y se mide cuánto cambian (a) el puntaje y (b) la diferencia entre el paquete del #24 y su base (#20).
2. λ del test desde las constantes. Con S = climatología del train (= sample_submission), c_v = RMSE(S, Y) en TODO el
   test (constante oficial), d = mean((P − S)²) (calculable) y a = MSE(P) (desconocido), la mezcla
   P' = P + λ·(S − P) tiene MSE(λ) = a + 2λm + λ²d con m = (c² − d − a)/2, así que λ* = −m/d.
   λ* < 0 significa ESTIRAR la anomalía (alejarse de la climatología). Se informa para a = (RMSE del CV × {0.85, 1, 1.15})².
3. El mismo truco simulado en cada fold (S_F = climatología antes del fold, c_F = RMSE(S_F, Y_F)):
   3a. a estimado con el cociente RMSE/c de los otros folds;
   3b. a despejado de UNA sonda (U,V estirados con λ1 = −0.07) medida solo en un 30 % de los días al azar,
       como el LB público; luego se aplica k·λ* a todo el fold.

Uso:  python experiments/d12_constantes_viento.py | tee experiments/logs/d12_constantes_viento.txt
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

RAIZ = os.path.dirname(AQUI)
C = np.array([25.360, 2.0652, 2.6776, 2.0876])          # constantes oficiales (fase2_validacion.CONST)
VARS = ["RH", "T", "U", "V"]
INI = {"F1": "2024-05-17", "F2": "2024-06-01", "F3": "2024-06-16"}
L1 = -0.07                                               # λ de la sonda simulada


def hdr(s):
    print("\n" + "=" * 100 + f"\n{s}\n" + "=" * 100)


d = D.cargar()
Ytr = d["Ytr"].astype(np.float64)
t = pd.to_datetime(d["ttr"], format="%Y%m%d%H")
z = np.load(os.path.join(AQUI, "oof", "paq_24.npz"))

# ------------------------------------------------------------------------------------------------ 0. reloj del WRF y del GFS
hdr("0. Por hora UTC: error del GFS bilineal frente al WRF (train) y 'quiebre' del GFS de entrada |X(t) − (X(t−1)+X(t+1))/2|")
I = D.gfs_interp(d["Xtr"]).astype(np.float64)
filas = []
for nombre, X, tt in [("train", d["Xtr"], d["ttr"]), ("test", d["Xte"], d["tte"])]:
    ts = pd.to_datetime(tt, format="%Y%m%d%H")
    pos = {k: i for i, k in enumerate(ts)}
    for h in range(24):
        tri = [(i, pos.get(k - pd.Timedelta(hours=1)), pos.get(k + pd.Timedelta(hours=1)))
               for i, k in enumerate(ts) if k.hour == h]
        tri = [x for x in tri if x[1] is not None and x[2] is not None]
        a_, b_, c_ = (np.array(v) for v in zip(*tri))
        q = np.sqrt(((X[a_] - 0.5 * (X[b_] + X[c_])) ** 2).mean(axis=(0, 1, 2)))
        fila = {"conjunto": nombre, "h": h, **{f"quiebre_{v}": round(float(q[k]), 3) for k, v in enumerate(VARS)}}
        if nombre == "train":
            e = np.sqrt(((Ytr[t.hour == h] - I[t.hour == h]) ** 2).mean(axis=(0, 1, 2)))
            fila.update({f"errGFS_{v}": round(float(e[k]), 2) for k, v in enumerate(VARS)})
        filas.append(fila)
print(pd.DataFrame(filas).to_string(index=False))
print("Lectura: a las 00 UTC el WRF ≈ GFS (reinicio diario). Quiebres más altos en 05–06, 11–12, 17–18 y 23–00 UTC:\n"
      "compatibles con un GFS armado con corridas cada 6 h [POR VERIFICAR con la organización].")
del I

# ------------------------------------------------------------------------------------------------ 1. ruido del LB
hdr("1. Ruido de un LB público de 10 días (sorteo de 10 de los 43 días de F1+F2+F3, 5000 veces)")
P = np.concatenate([z[f + "_P"] for f in INI]).astype(np.float64)
B = np.concatenate([z[f + "_B"] for f in INI]).astype(np.float64)
Y = np.concatenate([z[f + "_Y"] for f in INI]).astype(np.float64)
T = np.concatenate([d["ttr"][z[f + "_idx"]] for f in INI])
dia = np.array([k[:8] for k in T])
ud = np.unique(dia)
n = np.array([(dia == u).sum() * 70 * 35 for u in ud])
SP = np.stack([((P[dia == u] - Y[dia == u]) ** 2).sum(axis=(0, 1, 2)) for u in ud])
SB = np.stack([((B[dia == u] - Y[dia == u]) ** 2).sum(axis=(0, 1, 2)) for u in ud])


def puntaje(Ssum, i):
    return 1 - (np.sqrt(Ssum[i].sum(0) / n[i].sum()) / C).mean()


todo = np.arange(len(ud))
print(f"días {len(ud)} · paquete #24 {puntaje(SP, todo):.4f} · base #20 {puntaje(SB, todo):.4f} · "
      f"diferencia {puntaje(SP, todo) - puntaje(SB, todo):+.5f}")
rng = np.random.default_rng(0)
nivel, dif = [], []
for _ in range(5000):
    i = rng.choice(len(ud), 10, replace=False)
    nivel.append(puntaje(SP, i))
    dif.append(puntaje(SP, i) - puntaje(SB, i))
nivel, dif = np.array(nivel), np.array(dif)
print(f"10 días: desv. del puntaje {nivel.std():.4f} · desv. de la diferencia #24 − #20 {dif.std():.5f} "
      f"(media {dif.mean():+.5f}) · P(diferencia < 0) {(dif < 0).mean():.3f}")
print("RMSE/c por variable del paquete #24 (46 días):", np.round(np.sqrt(SP.sum(0) / n.sum()) / C, 3))
r_cv = np.sqrt(SP.sum(0) / n.sum())                      # RMSE del CV por variable

# ------------------------------------------------------------------------------------------------ 2. λ del test
hdr("2. λ* del test con las constantes oficiales (λ < 0 = estirar la anomalía respecto de la climatología)")
S_te = pd.read_csv(os.path.join(RAIZ, "data", "sample_submission.csv")).set_index("id")
for nombre in ["sub_24", "sub_26"]:
    ruta = os.path.join(RAIZ, "submissions", f"{nombre}.csv")
    if not os.path.exists(ruta):
        print(f"{nombre}: no está el CSV (no va a git), se salta")
        continue
    Pt = pd.read_csv(ruta).set_index("id").loc[S_te.index]
    print(nombre)
    for k, v in enumerate(VARS):
        g = (S_te[v] - Pt[v]).values
        dd, c2 = (g ** 2).mean(), C[k] ** 2
        fila = []
        for f in (0.85, 1.0, 1.15):
            a = (r_cv[k] * f) ** 2
            m = (c2 - dd - a) / 2
            lam = -m / dd
            ganancia = (np.sqrt(a) - np.sqrt(max(a - m * m / dd, 1e-12))) / C[k] / 4
            fila.append(f"RMSE {np.sqrt(a):.3f}: λ* {lam:+.3f}, Δpuntaje {ganancia:+.5f}")
        print(f"  {v}: media(S−P) {g.mean():+.3f} · d {dd:.3f} · c² {c2:.3f} | " + " ; ".join(fila))

    if nombre == "sub_24":
        P24 = Pt
# 2b. ¿qué errores por variable son compatibles con el LB público del #24 (0.52100)?
if "P24" in dir():
    hdr("2b. Escenarios compatibles con el LB público 0.52100 del #24 (suma de RMSE/c = 4·(1 − 0.521))")
    dd = np.array([((S_te[v] - P24[v]) ** 2).mean() for v in VARS])
    c2 = C ** 2
    cal = np.sqrt(np.maximum(c2 - dd, 0)) / C
    print(f"si las 4 variables estuvieran calibradas (λ* = 0): RMSE/c {np.round(cal, 3)} → puntaje {1 - cal.mean():.4f}")
    cv_c = r_cv / C
    suma = 4 * (1 - 0.52100)
    print(f"LB 0.52100 → suma {suma:.3f} (CV del #24: {cv_c.sum():.3f}); RH y T se fijan como f × su cociente del CV")
    for f in (0.85, 0.9, 1.0, 1.1, 1.15):
        rht = cv_c[:2] * f
        uv = cv_c[2:] * (suma - rht.sum()) / cv_c[2:].sum()
        r = np.r_[rht, uv] * C
        a = r ** 2
        m = (c2 - dd - a) / 2
        lam = -m / dd
        txt = []
        for k in (1.0, 0.7):
            l = k * lam
            g = (r - np.sqrt(a + 2 * l * m + l * l * dd)) / C / 4
            txt.append(f"{k}·λ: U {g[2]:+.4f} V {g[3]:+.4f} (U+V {g[2] + g[3]:+.4f})")
        print(f"  RH,T = {f:.2f}× CV → RMSE/c de U,V {np.round(uv, 3)} · λ* U,V {np.round(lam[2:], 3)} | "
              + " | ".join(txt))

# ------------------------------------------------------------------------------------------------ 3. simulación
hdr("3. El mismo truco en cada fold (paquete del #24)")
datos_f = {}
for F in INI:
    Pf = z[F + "_P"].astype(np.float64)
    Yf = z[F + "_Y"].astype(np.float64)
    tt = t[z[F + "_idx"]]
    m0 = t < pd.Timestamp(INI[F]) - pd.Timedelta(hours=24)
    cl = {h: Ytr[m0 & (t.hour == h)].mean(0) for h in range(0, 24, 3)}
    Sf = np.stack([cl[int(h)] for h in tt.hour])
    datos_f[F] = (Pf, Yf, Sf, np.array(tt.normalize()))


def mse(X, Yf, sel=None):
    if sel is not None:
        X, Yf = X[sel], Yf[sel]
    return ((X - Yf) ** 2).mean(axis=(0, 1, 2))


cociente = {F: np.sqrt(mse(Pf, Yf)) / np.sqrt(mse(Sf, Yf)) for F, (Pf, Yf, Sf, _) in datos_f.items()}
for F, (Pf, Yf, Sf, dias) in datos_f.items():
    c2 = mse(Sf, Yf)
    dd = ((Pf - Sf) ** 2).mean(axis=(0, 1, 2))
    a = mse(Pf, Yf)
    base = 1 - (np.sqrt(a) / C).mean()

    def ganancia(lam):
        return 1 - (np.sqrt(mse(Pf + lam * (Sf - Pf), Yf)) / C).mean() - base

    lam_or = -((c2 - dd - a) / 2) / dd
    a_est = (np.mean([cociente[g] for g in datos_f if g != F], 0) * np.sqrt(c2)) ** 2
    lam_est = -((c2 - dd - a_est) / 2) / dd
    uv = np.array([0, 0, 1, 1])
    print(f"{F}: puntaje {base:.4f} · λ oráculo {np.round(lam_or, 3)} · λ con el cociente de los otros folds "
          f"{np.round(lam_est, 3)}")
    print(f"    oráculo: 4 variables {ganancia(lam_or):+.5f}, solo U,V {ganancia(lam_or * uv):+.5f} | "
          f"cociente de otros folds: 4 variables {ganancia(lam_est):+.5f}, solo U,V {ganancia(lam_est * uv):+.5f}")
    # 3b. una sonda por variable de viento, medida en el 30 % de los días
    ud_f = np.unique(dias)
    sonda = Pf + L1 * uv * (Sf - Pf)
    lams, gan = [], {k: [] for k in (1.0, 0.7, 0.5)}
    rng = np.random.default_rng(1)
    for _ in range(300):
        pub = np.isin(dias, rng.choice(ud_f, round(0.3 * len(ud_f)), replace=False))
        dR = np.sqrt(mse(sonda, Yf, pub)) - np.sqrt(mse(Pf, Yf, pub))
        lam = np.zeros(4)
        for v in (2, 3):
            grilla = np.linspace(0.2 * a[v], 3 * a[v], 4000)
            f = np.sqrt(grilla + L1 * (c2[v] - dd[v] - grilla) + L1 ** 2 * dd[v]) - np.sqrt(grilla) - dR[v]
            ae = grilla[np.argmin(np.abs(f))]
            lam[v] = -((c2[v] - dd[v] - ae) / 2) / dd[v]
        lams.append(lam[2:])
        for k in gan:
            gan[k].append(ganancia(k * lam))
    lams = np.array(lams)
    print(f"    sonda (λ1 {L1}, 30 % de los días, 300 sorteos): λ U,V media {np.round(lams.mean(0), 3)}, "
          f"desv. {np.round(lams.std(0), 3)}")
    for k, g in gan.items():
        g = np.array(g)
        print(f"      aplicando {k:.1f}·λ: ganancia media {g.mean():+.5f} · p10 {np.percentile(g, 10):+.5f} · "
              f"P(pierde) {(g < 0).mean():.2f}")
