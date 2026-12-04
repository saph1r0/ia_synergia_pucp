"""
#19 = #18 (sub_18_fno10s_corr.csv, sin cambios en 03–21 UTC) + mezcla propia a las 00 UTC (b4_hora00.py, iteración 11
del objetivo 0.53). El WRF se reinicia a las 00 UTC: a esa hora los pesos globales del #17 no sirven (la FNO pesa mucho y
ahí es la peor) y los análogos y el ridge son los mejores candidatos.

Pesos a las 00 UTC: por variable, ajustados en las 00 UTC de F1 + F2 + F3 (46 días; validados con la regla de 46 días de
b4: Δ +0.0013, IC90 [+0.0008, +0.0021]) con los 9 miembros del #18 + ridge, ridge_w y análogos.
Después, las mismas correcciones del #13f que lleva el #18 (RH +1.2 %, T −0.15 K, T −0.1 K/km sobre la altura media).

Generalizado para el #20: --base (submission con la mezcla global y las correcciones ya aplicadas), --salida,
--f1 nombre=oof_F1.npz (F1 de un miembro global nuevo) y --mas nombre=oof_F2F3.npz,oof_F1.npz,test.npz (candidato extra
solo a las 00 UTC, p. ej. el especialista h00).

Uso: python experiments/armar_19_h00.py [--base submissions/sub_18_fno10s_corr --salida submissions/sub_19_h00]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, "..")
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402
from b1_posproceso import mezcla  # noqa: E402
from b4_hora00 import EXTRAS, F1_EXTRA, F1_FNO, leer_f1  # noqa: E402

BASE = "submissions/sub_18_fno10s_corr"
SALIDA = "submissions/sub_19_h00"
EXTRAS_TEST = {"ridge": ("oof/ridge_M1_24h.npz", "test"), "ridge_w": ("oof/ridge_M1w_24h.npz", "test"),
               "analogos": ("oof/analogos_v2_24h.npz", "final_val")}


def main():
    global BASE, SALIDA
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--salida", default=SALIDA)
    ap.add_argument("--f1", action="append", default=[])
    ap.add_argument("--mas", action="append", default=[])
    a = ap.parse_args()
    F1_FNO.update(dict(x.split("=", 1) for x in a.f1))
    for x in a.mas:
        n, r = x.split("=", 1); r23, r1, rt = r.split(",")
        EXTRAS[n] = r23; F1_EXTRA[r23] = r1; EXTRAS_TEST[n] = (rt, "test")
    BASE, SALIDA = a.base, a.salida
    d = D.cargar()
    j = json.load(open(os.path.join(RAIZ, BASE + ".json")))
    mods = [m.split("=", 1) for m in j["modelos"]]
    nombres = [n for n, _ in mods] + list(EXTRAS)
    fs = {x["nombre"]: x["val_eval"] for x in D.folds()}
    ch = D.catalogo_horas()
    cht = ch[ch.conjunto == "train"].set_index("idx")

    # OOF de las 00 UTC de F1, F2 y F3
    C, Ys = [], []
    for F in ("F1", "F2", "F3"):
        i = fs[F][cht.loc[fs[F], "hora_utc"].to_numpy() == 0]
        rutas = {n: (r.split(":")[0] if F != "F1" else {**F1_MIEMBROS, **F1_FNO}[n]) for n, r in mods}
        Mf = {n: leer_f1(r, i) for n, r in rutas.items()}
        if F == "F1":                                    # especialistas de F1: canales no aprendidos = t3c (como a5)
            for n, c in CANALES.items():
                otros = [k for k in range(4) if k not in c]; Mf[n][..., otros] = Mf["t3c"][..., otros]
        C.append([D.recorte_fisico(m) for m in Mf.values()] + [D.recorte_fisico(leer_f1(r, i)) for r in EXTRAS.values()])
        Ys.append(d["Ytr"][i])
        print(f"{F}: {len(i)} horas de 00 UTC")
    C = [np.concatenate([c[m] for c in C]) for m in range(len(nombres))]
    Y = np.concatenate(Ys); todo = np.ones(len(Y), bool)
    W = [E.mejores_pesos(C, Y, todo, k) for k in range(4)]
    for k, v in enumerate(D.VARS):
        print(f"pesos 00 UTC {v}: " + ", ".join(f"{n} {w:.3f}" for n, w in zip(nombres, W[k]) if w > 0.0005))
    print("00 UTC dentro de la muestra (46 días): ", round(D.score(D.recorte_fisico(mezcla(C, W)), Y)["score_oficial"], 4))

    # predicciones del test a las 00 UTC
    tte = np.asarray(d["tte"], dtype=str)
    h0 = np.array([t[8:10] == "00" for t in tte])
    T = []
    for n, r in mods:
        z = np.load(os.path.join(AQUI, r.split(":")[1]))
        pos = {k: i for i, k in enumerate(z["test_idx"].tolist())}
        T.append(D.recorte_fisico(z["test_P"][[pos[i] for i in np.where(h0)[0]]]))
    for n, (r, c) in EXTRAS_TEST.items():
        z = np.load(os.path.join(AQUI, r))
        pos = {k: i for i, k in enumerate(z[f"{c}_idx"].tolist())}
        T.append(D.recorte_fisico(z[f"{c}_P"][[pos[i] for i in np.where(h0)[0]]]))
    P0 = D.recorte_fisico(mezcla(T, W)).astype(np.float64)
    print(f"test: {h0.sum()} horas de 00 UTC")

    # correcciones del #13f (las mismas del #18)
    dem = d["dem"].astype(np.float64)
    P0[..., 0] = np.clip(P0[..., 0] + 1.2, 0, 100)
    P0[..., 1] = P0[..., 1] - 0.15 - 0.0001 * (dem - dem.mean())

    b = pd.read_csv(os.path.join(RAIZ, BASE + ".csv"))
    s = pd.read_csv(os.path.join(RAIZ, "data", "sample_submission.csv"))
    p = b["id"].str.split("_", expand=True)
    pos0 = {t: i for i, t in enumerate(tte[h0])}
    sel = p[0].isin(pos0).to_numpy()
    ti = p[0][sel].map(pos0).to_numpy(int); r = p[1][sel].astype(int).to_numpy(); c = p[2][sel].astype(int).to_numpy()
    nuevo = b.copy()
    for k, v in enumerate(D.VARS):
        nuevo.loc[sel, v] = P0[ti, r, c, k].round(4)
    dif = {v: float(np.sqrt(((nuevo[v] - b[v])[sel] ** 2).mean())) for v in D.VARS}
    ok = (len(nuevo) == 646800 and (nuevo.id.values == s.id.values).all() and not nuevo.isna().any().any()
          and nuevo.RH.between(0, 100).all() and nuevo["T"].between(240, 320).all() and (nuevo[~sel] == b[~sel]).all().all())
    print(f"filas de 00 UTC cambiadas: {sel.sum()} de {len(b)} | RMS del cambio {dif} | SANIDAD {'OK' if ok else 'FALLA'}")
    if not ok:
        sys.exit(1)
    nuevo.to_csv(os.path.join(RAIZ, SALIDA + ".csv"), index=False)
    j19 = dict(j); j19["base"] = BASE + ".csv"
    j19["hora00"] = {"candidatos": [m for m in j["modelos"]] + [f"{n}={r}:{c}" for n, (r, c) in EXTRAS_TEST.items()],
                     "pesos": {v: {n: round(float(w), 4) for n, w in zip(nombres, W[k])} for k, v in enumerate(D.VARS)},
                     "ajuste": "00 UTC de F1+F2+F3", "validacion": "b4_hora00.py: 46 días Δ +0.0013 IC90 [+0.0008, +0.0021]"}
    json.dump(j19, open(os.path.join(RAIZ, SALIDA + ".json"), "w"), indent=1, ensure_ascii=False)
    print("Guardado", SALIDA + ".csv")


if __name__ == "__main__":
    main()
