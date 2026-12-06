"""
#21 = #20 + especialistas por hora con el esquema α (iteración 29 del objetivo 0.53, `b7_especialistas_hora.py`).
En cada hora h con especialista S_h:  P_21 = P_20 + α_v,h · (S_h − P_glob), donde P_glob es la mezcla global del #20 sin
las correcciones del #13f (así las correcciones quedan enteras) y α_v,h se ajusta por mínimos cuadrados en las horas h de
F1 + F2 + F3 (46 días; P_glob con los pesos de F2+F3 como en el #20), recortado a [0, 1]. Las 00 UTC quedan como el #20.

Uso: python experiments/armar_21_horas.py 3=oof/h03.npz,oof/h03_f1.npz,oof/h03_fin_test.npz [6=...]
       [--base submissions/sub_20_fnoan_h00 --salida submissions/sub_21_horas]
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
from a4_miembro_nuevo import leer  # noqa: E402
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402
from b1_posproceso import mezcla  # noqa: E402
from b4_hora00 import F1_FNO, leer_f1  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("esp", nargs="+", help="hora=oof_F2F3.npz,oof_F1.npz,test.npz")
    ap.add_argument("--base", default="submissions/sub_20_fnoan_h00")
    ap.add_argument("--glob", default="submissions/sub_20_global")
    ap.add_argument("--salida", default="submissions/sub_21_horas")
    ap.add_argument("--f1", action="append", default=[], help="nombre=oof_F1.npz de un miembro global nuevo (it. 65)")
    ap.add_argument("--alfa-comun", default="", help="it. 146: horas que comparten un α por variable, p. ej. 9,12,18,21")
    a = ap.parse_args()
    a.alfa_comun = [int(x) for x in a.alfa_comun.split(",")] if a.alfa_comun else []
    F1_FNO.update(dict(x.split("=", 1) for x in a.f1))
    esp = {int(x.split("=")[0]): x.split("=")[1].split(",") for x in a.esp}
    d = D.cargar()
    fs = {x["nombre"]: x["val_eval"] for x in D.folds()}
    ch = D.catalogo_horas(); cht = ch[ch.conjunto == "train"].set_index("idx")
    jg = json.load(open(os.path.join(RAIZ, a.glob + ".json")))
    mods = [m.split("=", 1) for m in jg["modelos"]]

    # mezcla global de validación (pesos de F2+F3, como el #20) en F1, F2 y F3
    M, Y, H = {}, {}, {}
    for F in ("F1", "F2", "F3"):
        Mf = {n: leer_f1(r.split(":")[0] if F != "F1" else {**F1_MIEMBROS, **F1_FNO}[n], fs[F]) for n, r in mods}
        if F == "F1":
            for n, c in CANALES.items():
                otros = [k for k in range(4) if k not in c]; Mf[n][..., otros] = Mf["t3c"][..., otros]
        M[F] = [D.recorte_fisico(m) for m in Mf.values()]; Y[F] = d["Ytr"][fs[F]]
        H[F] = cht.loc[fs[F], "hora_utc"].to_numpy()
    M23 = [np.concatenate([M["F2"][j], M["F3"][j]]) for j in range(len(mods))]
    Y23 = np.concatenate([Y["F2"], Y["F3"]])
    Wg = [E.mejores_pesos(M23, Y23, np.ones(len(Y23), bool), k) for k in range(4)]
    Pg = {F: D.recorte_fisico(mezcla(M[F], Wg)) for F in M}

    # α por hora y variable con los 46 días
    alfas = {}
    grupos = [[h] for h in esp if h not in a.alfa_comun] + ([a.alfa_comun] if a.alfa_comun else [])
    for g in grupos:                                    # it. 146: las horas de --alfa-comun comparten un α por variable
        dl, rr = [], []
        for h in g:
            r23, r1, _ = esp[h]
            for F in ("F1", "F2", "F3"):
                s = H[F] == h
                Sf = D.recorte_fisico(leer(r1 if F == "F1" else r23, fs[F][s]))
                dl.append(Sf - Pg[F][s]); rr.append(Y[F][s] - Pg[F][s])
        dl, rr = np.concatenate(dl).astype(np.float64), np.concatenate(rr).astype(np.float64)
        al = [float(np.clip((dl[..., k] * rr[..., k]).sum() / (dl[..., k] ** 2).sum(), 0, 1)) for k in range(4)]
        for h in g:
            alfas[h] = al
        print(f"{','.join(f'{h:02d}' for h in g)} UTC α (RH, T, U, V) = {np.round(al, 3).tolist()}")

    # test: mezcla global sin corregir (pesos del #20) y especialistas
    tte = np.asarray(d["tte"], dtype=str)
    Tg = []
    for n, r in mods:
        z = np.load(os.path.join(AQUI, r.split(":")[1])); pos = {k: i for i, k in enumerate(z["test_idx"].tolist())}
        Tg.append((z, pos))
    Wfin = [[jg["pesos"][v][n] for n, _ in mods] for v in D.VARS]
    b = pd.read_csv(os.path.join(RAIZ, a.base + ".csv")); nuevo = b.copy()
    p = b["id"].str.split("_", expand=True)
    for h, (_, _, rt) in esp.items():
        hs = np.array([t[8:10] == f"{h:02d}" for t in tte]); ti = np.where(hs)[0]
        Pgt = D.recorte_fisico(mezcla([z["test_P"][[pos[i] for i in ti]] for z, pos in Tg], Wfin)).astype(np.float64)
        zs = np.load(os.path.join(AQUI, rt)); ps = {k: i for i, k in enumerate(zs["test_idx"].tolist())}
        St = D.recorte_fisico(zs["test_P"][[ps[i] for i in ti]]).astype(np.float64)
        posh = {t: i for i, t in enumerate(tte[ti])}
        sel = p[0].isin(posh).to_numpy()
        tix = p[0][sel].map(posh).to_numpy(int); r = p[1][sel].astype(int).to_numpy(); c = p[2][sel].astype(int).to_numpy()
        for k, v in enumerate(D.VARS):
            nuevo.loc[sel, v] = (b.loc[sel, v].to_numpy() + alfas[h][k] * (St[tix, r, c, k] - Pgt[tix, r, c, k])).round(4)
        print(f"{h:02d} UTC: {sel.sum()} filas; RMS del cambio " +
              str({v: round(float(np.sqrt(((nuevo[v] - b[v])[sel] ** 2).mean())), 4) for v in D.VARS}))
    nuevo["RH"] = nuevo["RH"].clip(0, 100)
    s = pd.read_csv(os.path.join(RAIZ, "data", "sample_submission.csv"))
    ok = (len(nuevo) == 646800 and (nuevo.id.values == s.id.values).all() and not nuevo.isna().any().any()
          and nuevo["T"].between(240, 320).all())
    print("SANIDAD", "OK" if ok else "FALLA")
    if not ok:
        sys.exit(1)
    nuevo.to_csv(os.path.join(RAIZ, a.salida + ".csv"), index=False)
    jb = json.load(open(os.path.join(RAIZ, a.base + ".json")))
    jb["base"] = a.base + ".csv"
    jb["especialistas_hora"] = {f"{h:02d}": {"archivos": esp[h], "alfa": dict(zip(D.VARS, np.round(alfas[h], 4).tolist()))}
                                for h in esp}
    json.dump(jb, open(os.path.join(RAIZ, a.salida + ".json"), "w"), indent=1, ensure_ascii=False)
    print("Guardado", a.salida + ".csv")


if __name__ == "__main__":
    main()
