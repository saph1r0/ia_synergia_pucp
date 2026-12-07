"""Análisis de la submission #6 (LB 0.50479): dónde y cuándo falla la mezcla T3c + B3 + #3 + #2 en F2 y F3.
Genera docs/modelo/analisis_sub6.md (tablas) para orientar nuevas ideas.
Uso: python experiments/a2_analisis_sub6.py   (requiere los OOF de los miembros en experiments/oof/)
"""
import json
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

MIEMBROS = {"t3c": "oof/c_t3c.npz", "b3": "oof/b3_gfs17.npz", "u3": "oof/t3a_5s.npz", "u2": "oof/unet_ema_5s_full.npz"}


def main():
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    idx = np.concatenate([f["F2"], f["F3"]]); fold = np.array(["F2"] * len(f["F2"]) + ["F3"] * len(f["F3"]))
    Y = d["Ytr"][idx]; t = d["ttr"][idx]; h = D.hora(t)
    pesos = json.load(open(os.path.join(AQUI, "..", "submissions", "sub_06_mezcla_t3c_b3_u3_u2.json")))["pesos"]
    P = np.zeros_like(Y)
    for n, r in MIEMBROS.items():
        o = np.load(os.path.join(AQUI, r)); pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
        Pm = D.recorte_fisico(o["oof_P"][[pos[i] for i in idx]])
        P += Pm * np.array([pesos[v][n] for v in D.VARS], dtype=np.float32)
    P = D.recorte_fisico(P)
    G = D._feature("gfs", "train")[0][idx]
    ch = D.catalogo_horas(); ch = ch[ch.conjunto == "train"].set_index("idx").loc[idx]
    cp = D.catalogo_pixeles()
    L = lambda E: float(np.sqrt((E ** 2).mean()))
    md = ["# Análisis de la submission #6 (LB 0.50479) · F2 y F3", "",
          "Mezcla T3c + B3 + #3 + #2 con los pesos del envío (`submissions/sub_06_mezcla_t3c_b3_u3_u2.json`).",
          "Generado con `experiments/a2_analisis_sub6.py`. Score = 1 − ¼ Σ RMSE_v / c_v.", ""]
    s = D.score(P, Y)
    md += ["## 1. Pérdida por variable (RMSE/c)", "",
           "| | RH | T | U | V | score |", "|---|---|---|---|---|---|",
           f"| #6 (F2+F3) | {s['loss_RH']:.3f} | {s['loss_T']:.3f} | {s['loss_U']:.3f} | {s['loss_V']:.3f} | {s['score_oficial']:.4f} |",
           f"| RMSE | {s['rmse_RH']:.2f} % | {s['rmse_T']:.3f} K | {s['rmse_U']:.3f} m/s | {s['rmse_V']:.3f} m/s | |", ""]
    tot = sum(s[f"loss_{v}"] for v in D.VARS)
    md += ["Parte de la pérdida: " + ", ".join(f"{v} {100 * s[f'loss_{v}'] / tot:.0f} %" for v in D.VARS), ""]
    filas = []
    for k in D.EVAL_H:
        m = h == k; sk = D.score(P[m], Y[m])
        filas.append(f"| {k:02d} ({(k - 5) % 24:02d}) | {sk['loss_RH']:.3f} | {sk['loss_T']:.3f} | {sk['loss_U']:.3f} | "
                     f"{sk['loss_V']:.3f} | {sk['score_oficial']:.3f} |")
    md += ["## 2. Por hora UTC (Lima)", "", "| hora | RH | T | U | V | score |", "|---|---|---|---|---|---|"] + filas + [""]
    filas = []
    for col in ["regimen_viento", "sector_viento", "regimen_humedad"]:
        for g in sorted(ch[col].unique()):
            m = (ch[col] == g).to_numpy(); sk = D.score(P[m], Y[m])
            filas.append(f"| {col} = {g} | {100 * m.mean():.0f} % | {sk['loss_V']:.3f} | {sk['score_oficial']:.3f} |")
    md += ["## 3. Por régimen de la hora (GFS)", "", "| grupo | % horas | V (RMSE/c) | score |", "|---|---|---|---|"] + filas
    md += ["", "Mezcla del test (horas evaluadas): viento fuerte 53 %, seco 58 %, del este 71 %.", ""]
    filas = []
    for col in ["vertiente", "tipo_relieve", "banda_altura"]:
        for g in sorted(cp[col].unique()):
            mm = (cp[col] == g).to_numpy().reshape(70, 35)
            e = [L(P[:, mm][..., k] - Y[:, mm][..., k]) / D.CONST[k] for k in range(4)]
            filas.append(f"| {col} = {g} | {100 * mm.mean():.0f} % | {e[0]:.3f} | {e[1]:.3f} | {e[2]:.3f} | {e[3]:.3f} | {1 - np.mean(e):.3f} |")
    md += ["## 4. Por zona del mapa", "", "| grupo | % píxeles | RH | T | U | V | score |", "|---|---|---|---|---|---|---|"] + filas + [""]
    vy, vp, vg = np.hypot(Y[..., 2], Y[..., 3]), np.hypot(P[..., 2], P[..., 3]), np.hypot(G[..., 2], G[..., 3])
    b = pd.cut(vy.ravel(), [0, 2, 4, 6, 8, 10, 40])
    ses = pd.DataFrame({"b": b, "s": (vp - vy).ravel()}).groupby("b", observed=True)["s"].agg(["mean", "count"])
    md += ["## 5. Viento: sesgo de velocidad por rango de velocidad real del WRF", "",
           "| velocidad WRF (m/s) | % datos | sesgo #6 (m/s) |", "|---|---|---|"]
    md += [f"| {i} | {100 * r['count'] / ses['count'].sum():.1f} % | {r['mean']:+.2f} |" for i, r in ses.iterrows()]
    md += ["", f"Velocidad media: WRF {vy.mean():.2f}, #6 {vp.mean():.2f}, GFS {vg.mean():.2f} m/s; "
           f"p99: WRF {np.percentile(vy, 99):.2f}, #6 {np.percentile(vp, 99):.2f}.", ""]
    ang = lambda u, v: np.degrees(np.arctan2(u, v))
    dd = (ang(P[..., 2], P[..., 3]) - ang(Y[..., 2], Y[..., 3]) + 180) % 360 - 180
    fuerte = vy > 4
    md += [f"Error de dirección (vientos > 4 m/s): mediana |Δ| {np.median(np.abs(dd[fuerte])):.0f}°, "
           f"p90 {np.percentile(np.abs(dd[fuerte]), 90):.0f}°.", ""]
    md += ["## 6. Sesgo medio por fold", "", "| fold | RH | T | U | V |", "|---|---|---|---|---|"]
    for k in ("F2", "F3"):
        m = fold == k; b_ = (P[m] - Y[m]).mean((0, 1, 2))
        md.append(f"| {k} | {b_[0]:+.2f} | {b_[1]:+.3f} | {b_[2]:+.3f} | {b_[3]:+.3f} |")
    err = ((P[..., 3] - Y[..., 3]) ** 2).mean(0)
    orden = np.argsort(err.ravel())[::-1]
    md += ["", "## 7. Concentración del error de V en el mapa", "",
           f"El 10 % de los píxeles con más error aporta el {100 * err.ravel()[orden[:245]].sum() / err.sum():.0f} % del error "
           f"cuadrático de V; el 20 %, el {100 * err.ravel()[orden[:490]].sum() / err.sum():.0f} %.", ""]
    top = pd.DataFrame({"fila": orden[:10] // 35, "col": orden[:10] % 35})
    top = top.merge(cp[["fila", "col", "lat", "lon", "altura", "vertiente", "tipo_relieve"]], on=["fila", "col"])
    top["rmse_V"] = [float(np.sqrt(err[r, c])) for r, c in zip(top.fila, top.col)]
    md += ["Los 10 píxeles con más error de V:", "", top.round(2).to_markdown(index=False), ""]
    E = ((P - Y) ** 2).mean((1, 2))
    comun = [float(((P[..., k] - Y[..., k]).mean((1, 2)) ** 2).mean() / E[:, k].mean()) for k in range(4)]
    md += ["## 8. ¿Error de toda la hora o patrón espacial?", "",
           "Fracción del MSE explicada por el sesgo medio del dominio en cada hora: " +
           ", ".join(f"{v} {c:.2f}" for v, c in zip(D.VARS, comun)) +
           ". Lo que no es sesgo común es patrón espacial (qué píxeles).", ""]
    with open(os.path.join(AQUI, "..", "docs", "modelo", "analisis_sub6.md"), "w") as fh:
        fh.write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
