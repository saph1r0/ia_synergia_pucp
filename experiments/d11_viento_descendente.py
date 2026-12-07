"""
D11 · ¿Falla el viento que baja por la vertiente oeste cuando sopla del este? (docs/modelo/papers_2026.md, sección D.2)
========================================================================================================
Hipótesis (Liston y Elder 2006, MicroMet; resultados negativos de los emuladores GFS→WRF): con viento del este, el aire
baja acelerado por la vertiente oeste de la cordillera; el GFS (~25 km) no lo resuelve y la red podría quedarse corta.
J1 (`j1_t3c_mm`, t3c sobre la base MicroMet) no pasó la regla de 46 días; aquí se mira si ayuda justo donde debería.

Horas evaluadas de F2 y F3 (30 días de junio). Régimen por el u medio del GFS en el dominio (catálogo de horas):
este fuerte (u < −1 m/s), este débil (−1 ≤ u < 0) y oeste (u ≥ 0). Vertiente por el catálogo de píxeles.
Modelos: GFS interpolado · base MicroMet (calibrada con el train de cada fold, como `m7 --sobre micromet`) ·
t3c (`o_t3c_tta`, 3 semillas sin TTA) · j1_t3c_mm (mismas semillas) · mezcla del #17 (pesos por variable ajustados en
un fold y evaluados en el otro, como `a10_juez_doble.py`).
Métricas de U, V: error vectorial (RMSE de la diferencia de vectores) y sesgo de la velocidad (modelo − WRF).

Uso: python experiments/d11_viento_descendente.py   -> tablas en pantalla y en docs/modelo/informe_D11_viento_descendente.md
"""
import json
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a4_miembro_nuevo import leer  # noqa: E402

SUB = os.path.join(AQUI, "..", "submissions", "sub_17_fno_u2w_corr.json")
INFORME = os.path.join(AQUI, "..", "docs", "modelo", "informe_D11_viento_descendente.md")
REGIMENES = (("este fuerte (u < −1)", lambda u: u < -1), ("este débil (−1 ≤ u < 0)", lambda u: (u >= -1) & (u < 0)),
             ("oeste (u ≥ 0)", lambda u: u >= 0))


def regimen(u):
    r = np.full(len(u), "", object)
    for nom, f in REGIMENES:
        r[f(u)] = nom
    return r


def main():
    d = D.cargar()
    fs = {x["nombre"]: x for x in D.folds()}
    idx = np.concatenate([fs["F2"]["val_eval"], fs["F3"]["val_eval"]])
    fo = np.array(["F2"] * len(fs["F2"]["val_eval"]) + ["F3"] * len(fs["F3"]["val_eval"]))
    Y = d["Ytr"][idx]
    G_all = D._feature("gfs", "train")[0]
    G = G_all[idx]

    # base MicroMet: γ calibrado con el train de cada fold (cada 3 h, como m7), aplicado a su bloque val
    MM = G.copy()
    for nf in ("F2", "F3"):
        tr = fs[nf]["trn"]
        gam = D.calibrar_micromet(G_all[tr][::3], d["Ytr"][tr][::3])
        m = fo == nf
        MM[m, ..., 2:4] = D.viento_micromet(G[m], *gam)
        print(f"MicroMet {nf}: gs, gc, gd = {gam}", flush=True)

    # mezcla del #17 con pesos cruzados entre F2 y F3
    miembros = [m.split("=", 1)[1].split(":")[0] for m in json.load(open(SUB))["modelos"]]
    M = [leer(r, idx) for r in miembros]
    P17 = np.zeros_like(Y)
    for tr_, te_ in (("F2", "F3"), ("F3", "F2")):
        for k in range(4):
            w = E.mejores_pesos(M, Y, fo == tr_, k)
            P17[fo == te_, ..., k] = sum(wi * p[fo == te_, ..., k] for wi, p in zip(w, M))
    P17 = D.recorte_fisico(P17)

    modelos = {"GFS interpolado": G, "base MicroMet": MM, "t3c": leer("oof/o_t3c_tta.npz", idx),
               "j1_t3c_mm (t3c sobre MicroMet)": leer("oof/j1_t3c_mm.npz", idx), "mezcla #17": P17}

    ch = D.catalogo_horas()
    u_tr = ch[ch.conjunto == "train"].set_index("idx").loc[idx, "u_gfs"].to_numpy()
    reg = regimen(u_tr)
    vert = D.catalogo_pixeles().sort_values("pixel").vertiente.to_numpy().reshape(70, 35)

    # 1. cuánto pesa cada régimen: train (horas evaluadas), F2/F3 y test
    ev = ch[ch.evaluada]
    frec = {"train (feb–jun)": regimen(ev[ev.conjunto == "train"].u_gfs.to_numpy()),
            "F2 + F3 (jun)": reg, "test (jul–ago)": regimen(ev[ev.conjunto == "test"].u_gfs.to_numpy())}
    t_frec = pd.DataFrame({k: pd.Series(v).value_counts(normalize=True).reindex([r[0] for r in REGIMENES]).fillna(0)
                           for k, v in frec.items()}).map(lambda x: f"{100 * x:.0f} %")
    t_frec.index.name = "régimen del GFS"

    # 2. error vectorial y sesgo de la velocidad por régimen y vertiente
    Yuv, vY = Y[..., 2:4], np.hypot(Y[..., 2], Y[..., 3])
    filas = []
    for nom_r, _ in REGIMENES:
        h = reg == nom_r
        for v_ in ("oeste", "este"):
            px = vert == v_
            fila = {"régimen": nom_r, "vertiente": v_, "horas": int(h.sum()),
                    "vel. WRF": round(float(vY[h][:, px].mean()), 2)}
            for nm, P in modelos.items():
                e = (P[..., 2:4] - Yuv)[h][:, px]
                vel = np.hypot(P[..., 2], P[..., 3])[h][:, px]
                fila[f"{nm} · error"] = round(float(np.sqrt((e ** 2).sum(-1).mean())), 3)
                fila[f"{nm} · sesgo vel."] = round(float((vel - vY[h][:, px]).mean()), 3)
            filas.append(fila)
    T = pd.DataFrame(filas)
    t_err = T[["régimen", "vertiente", "horas", "vel. WRF"] + [f"{m} · error" for m in modelos]]
    t_err.columns = [c.replace(" · error", "") for c in t_err.columns]
    t_ses = T[["régimen", "vertiente", "horas", "vel. WRF"] + [f"{m} · sesgo vel." for m in modelos]]
    t_ses.columns = [c.replace(" · sesgo vel.", "") for c in t_ses.columns]

    # 3. ¿ayuda MicroMet donde debería? j1 − t3c por régimen y vertiente (negativo = j1 mejor), con IC90 por días
    dias = np.array([str(t)[:8] for t in d["ttr"][idx]])
    rng = np.random.default_rng(0)
    e_t = ((modelos["t3c"][..., 2:4] - Yuv) ** 2).sum(-1)
    e_j = ((modelos["j1_t3c_mm (t3c sobre MicroMet)"][..., 2:4] - Yuv) ** 2).sum(-1)
    filas = []
    for nom_r, _ in REGIMENES:
        for v_ in ("oeste", "este"):
            px = vert == v_
            h = reg == nom_r
            ud = np.unique(dias[h])
            dif = lambda sel: np.sqrt(e_j[sel][:, px].mean()) - np.sqrt(e_t[sel][:, px].mean())
            bs = []
            for _ in range(400):
                s = rng.choice(ud, len(ud))
                sel = np.concatenate([np.where(h & (dias == x))[0] for x in s])
                bs.append(dif(sel))
            obs = dif(np.where(h)[0])
            filas.append({"régimen": nom_r, "vertiente": v_, "j1 − t3c (error vectorial)": round(float(obs), 4),
                          "IC90": f"[{np.percentile(bs, 5):+.4f}, {np.percentile(bs, 95):+.4f}]", "días": len(ud)})
    t_j1 = pd.DataFrame(filas)

    md = ["# D11 · Viento que baja por la vertiente oeste con viento del este",
          "", "Generado por `experiments/d11_viento_descendente.py` (horas evaluadas de F2 y F3, 30 días de junio). "
          "Las conclusiones se escriben a mano al final.", "",
          "## 1. Cuánto pesa cada régimen (u medio del GFS en el dominio, horas evaluadas)", "", t_frec.to_markdown(), "",
          "## 2. Error vectorial de U, V (m/s, RMSE de la diferencia de vectores)", "", t_err.to_markdown(index=False), "",
          "## 3. Sesgo de la velocidad (modelo − WRF, m/s; negativo = se queda corto)", "", t_ses.to_markdown(index=False),
          "", "## 4. ¿Ayuda MicroMet donde debería? j1_t3c_mm − t3c (negativo = j1 mejor; IC90 bootstrap por días)", "",
          t_j1.to_markdown(index=False), ""]
    texto = "\n".join(md)
    print(texto)
    with open(INFORME, "w", encoding="utf-8") as fh:
        fh.write(texto)
    print(f"-> {INFORME}")


if __name__ == "__main__":
    main()
