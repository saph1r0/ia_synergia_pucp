"""Análisis de una mezcla (submission) en F2 y F3: dónde y cuándo falla, para orientar nuevas ideas.
Versión general de a2_analisis_sub6.py: lee los miembros y los pesos del .json de la submission.
Uso: python experiments/a3_analisis_mezcla.py --sub submissions/sub_09_8_con_10_semillas.json --nombre "#9" \
         --salida docs/modelo/analisis_sub9.md
(requiere los OOF de los miembros en experiments/oof/; el OOF del #9 es el mismo que el del #8: solo cambia el test)
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402


def cargar_mezcla(ruta_json, idx):
    """Miembros (OOF alineado con idx, recortado) y mezcla por variable con los pesos del .json (normalizados)."""
    j = json.load(open(ruta_json))
    M = {}
    for m in j["modelos"]:
        n, r = m.split("=", 1)
        o = np.load(os.path.join(AQUI, r.split(":")[0]))
        pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
        M[n] = D.recorte_fisico(o["oof_P"][[pos[i] for i in idx]])
    W = {v: np.array([j["pesos"][v].get(n, 0.0) for n in M], dtype=np.float64) for v in D.VARS}
    W = {v: w / w.sum() for v, w in W.items()}
    P = sum(M[n] * np.array([W[v][i] for v in D.VARS], dtype=np.float32) for i, n in enumerate(M))
    return D.recorte_fisico(P), M, W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", default="submissions/sub_09_8_con_10_semillas.json")
    ap.add_argument("--nombre", default="#9")
    ap.add_argument("--salida", default="docs/modelo/analisis_sub9.md")
    a = ap.parse_args()
    raiz = os.path.join(AQUI, "..")
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    idx = np.concatenate([f["F2"], f["F3"]]); fold = np.array(["F2"] * len(f["F2"]) + ["F3"] * len(f["F3"]))
    Y = d["Ytr"][idx]; t = d["ttr"][idx]; h = D.hora(t)
    P, M, W = cargar_mezcla(os.path.join(raiz, a.sub), idx)
    G = D._feature("gfs", "train")[0][idx]
    cha = D.catalogo_horas(); ch = cha[cha.conjunto == "train"].set_index("idx").loc[idx]
    cp = D.catalogo_pixeles()
    L = lambda E: float(np.sqrt((E ** 2).mean()))
    N = a.nombre
    md = [f"# Análisis de la submission {N} · F2 y F3 (16 días de junio cada uno, 8 horas evaluadas por día)", "",
          f"Mezcla `{a.sub}` ({', '.join(M)}). Generado con `experiments/a3_analisis_mezcla.py`. "
          "Score = 1 − ¼ Σ RMSE_v / c_v (c = constantes del juez).", ""]
    s = D.score(P, Y)
    md += ["## 1. Pérdida por variable (RMSE/c)", "",
           "| | RH | T | U | V | score |", "|---|---|---|---|---|---|",
           f"| {N} (F2+F3) | {s['loss_RH']:.3f} | {s['loss_T']:.3f} | {s['loss_U']:.3f} | {s['loss_V']:.3f} | {s['score_oficial']:.4f} |",
           f"| RMSE | {s['rmse_RH']:.2f} % | {s['rmse_T']:.3f} K | {s['rmse_U']:.3f} m/s | {s['rmse_V']:.3f} m/s | |", ""]
    tot = sum(s[f"loss_{v}"] for v in D.VARS)
    md += ["Parte de la pérdida: " + ", ".join(f"{v} {100 * s[f'loss_{v}'] / tot:.0f} %" for v in D.VARS), ""]
    filas = []
    for k in D.EVAL_H:
        m = h == k; sk = D.score(P[m], Y[m])
        filas.append(f"| {k:02d} ({(k - 5) % 24:02d}) | {sk['loss_RH']:.3f} | {sk['loss_T']:.3f} | {sk['loss_U']:.3f} | "
                     f"{sk['loss_V']:.3f} | {sk['score_oficial']:.3f} |")
    md += ["## 2. Por hora UTC (hora de Lima)", "", "| hora | RH | T | U | V | score |", "|---|---|---|---|---|---|"] + filas + [""]
    te = cha[(cha.conjunto == "test") & cha.evaluada]
    filas = []
    for col in ["regimen_viento", "sector_viento", "regimen_humedad"]:
        for g in sorted(ch[col].unique()):
            m = (ch[col] == g).to_numpy(); sk = D.score(P[m], Y[m])
            filas.append(f"| {col} = {g} | {100 * m.mean():.0f} % | {100 * (te[col] == g).mean():.0f} % | "
                         f"{sk['loss_U']:.3f} | {sk['loss_V']:.3f} | {sk['score_oficial']:.3f} |")
    md += ["## 3. Por régimen de la hora (según el GFS)", "",
           "| grupo | % horas F2+F3 | % horas test | U (RMSE/c) | V (RMSE/c) | score |", "|---|---|---|---|---|---|"] + filas + [""]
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
    md += ["## 5. Viento: sesgo de velocidad según la velocidad real (WRF)", "",
           f"| velocidad WRF (m/s) | % datos | sesgo {N} (m/s) |", "|---|---|---|"]
    md += [f"| {i} | {100 * r['count'] / ses['count'].sum():.1f} % | {r['mean']:+.2f} |" for i, r in ses.iterrows()]
    md += ["", f"Velocidad media: WRF {vy.mean():.2f}, {N} {vp.mean():.2f}, GFS {vg.mean():.2f} m/s; "
           f"p99: WRF {np.percentile(vy, 99):.2f}, {N} {np.percentile(vp, 99):.2f}.", ""]
    ang = lambda u, v: np.degrees(np.arctan2(u, v))
    dd = (ang(P[..., 2], P[..., 3]) - ang(Y[..., 2], Y[..., 3]) + 180) % 360 - 180
    fuerte = vy > 4
    md += [f"Error de dirección (vientos > 4 m/s): mediana |Δ| {np.median(np.abs(dd[fuerte])):.0f}°, "
           f"p90 {np.percentile(np.abs(dd[fuerte]), 90):.0f}°.", ""]
    md += ["## 6. Sesgo medio por fold (predicción − WRF)", "", "| fold | RH | T | U | V |", "|---|---|---|---|---|"]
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
    # 9. Diversidad: cuánto se parecen los errores de los miembros (solo las variables que cada uno aprendió)
    ref = "t3c" if "t3c" in M else list(M)[0]
    filas = []
    for k, v in enumerate(D.VARS):
        er = (M[ref][..., k] - Y[..., k]).ravel()
        for i, n in enumerate(M):
            if n != ref and np.allclose(M[n][..., k], M[ref][..., k]):
                continue                                   # canal copiado de t3c (especialista que no aprende v)
            c = 1.0 if n == ref else float(np.corrcoef(er, (M[n][..., k] - Y[..., k]).ravel())[0, 1])
            rm = L(M[n][..., k] - Y[..., k])
            filas.append(f"| {v} | {n} | {W[v][i]:.2f} | {rm:.3f} | {c:.3f} |")
    md += [f"## 9. Diversidad de la mezcla: correlación del error de cada miembro con el de {ref}", "",
           "| variable | miembro | peso | RMSE | corr. del error |", "|---|---|---|---|---|"] + filas
    md += ["", "Con correlaciones de 0.93–0.97, mezclar modelos parecidos ya casi no reduce el error: hace falta un miembro que "
           "se equivoque distinto (otra arquitectura, otras entradas u otra pérdida), aunque solo sea igual de bueno.", ""]
    # 10. Días con peor y mejor score
    fe = ch["fecha"].astype(str).to_numpy()
    dias = []
    for dia in np.unique(fe):
        m = fe == dia; sk = D.score(P[m], Y[m]); sub = ch[m]
        dias.append((dia, sk["score_oficial"], sk["loss_V"], sub.regimen_viento.mode()[0], sub.sector_viento.mode()[0],
                     sub.regimen_humedad.mode()[0], float(sub.vel_gfs.mean())))
    dias = pd.DataFrame(dias, columns=["día", "score", "V (RMSE/c)", "viento (GFS)", "sector", "humedad", "vel. GFS media"])
    dias = dias.sort_values("score")
    md += ["## 10. Días con peor y mejor score (F2+F3)", "", "Peores 6:", "", dias.head(6).round(3).to_markdown(index=False), "",
           "Mejores 6:", "", dias.tail(6).round(3).to_markdown(index=False), "",
           f"Desviación del score diario: {dias.score.std():.3f} (mín {dias.score.min():.3f}, máx {dias.score.max():.3f}).", ""]
    with open(os.path.join(raiz, a.salida), "w") as fh:
        fh.write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
