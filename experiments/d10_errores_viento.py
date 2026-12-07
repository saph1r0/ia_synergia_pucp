"""
D10 (Jesús) · ¿Dónde y cuándo falla el viento?  + D12 (err_ridge en los catálogos)
===================================================================================
Usa el ridge de la submission #1 (R01: λ=5, GFS t−1..t+1) en validación cruzada (F1–F3, horas
evaluadas) y analiza sus errores de U y V por zona, altura, relieve, hora y régimen de viento.

Salidas (todas derivadas de la data, fuera de git salvo figuras e informe):
    experiments/oof/ridge_R01_oof.npz          predicciones fuera de fold (idx del train, P)
    experiments/catalogos/*.parquet            con err_ridge_* llenos (D12)
    experiments/figs/d10/*.png                 mapas y curvas
    docs/modelo/informe_D10_viento.md          tablas (las conclusiones se escriben a mano)

Uso:  python experiments/d10_errores_viento.py
"""
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from fase2_validacion import fit_mos, pred_mos  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

FIGS = os.path.join(AQUI, "figs", "d10")
OOF = os.path.join(AQUI, "oof")


def oof_ridge():
    """OOF del ridge R01 en las horas evaluadas de F1–F3 (+ GFS interpolado como referencia)."""
    idx, P, G = [], [], []
    for f in D.folds():
        kw = dict(features=("gfs_ventana",), lags=(-1, 0, 1), normalizar=False)
        Xa, Ya, ma = D.pedir("train", fold=f, **kw)
        Xv, _, mv = D.pedir("val", fold=f, **kw)
        p = pred_mos(fit_mos(Ya, Xa, ma["hora_utc"].to_numpy(), lam=5.0), Xv, mv["hora_utc"].to_numpy())
        p[..., 0] = np.clip(p[..., 0], 0, 100)
        idx.append(mv["idx"].to_numpy()); P.append(p); G.append(Xv[..., 4:8])   # canales de t
    return np.concatenate(idx), np.concatenate(P), np.concatenate(G)


def tabla(grupo, E2, n, nombre):
    """RMSE de U, V y velocidad por grupo + % de la pérdida de viento que aporta cada grupo."""
    df = pd.DataFrame({"g": grupo, "eU": E2[0], "eV": E2[1], "eS": E2[2], "n": n})
    a = df.groupby("g").agg(eU=("eU", "sum"), eV=("eV", "sum"), eS=("eS", "sum"), n=("n", "sum"))
    out = pd.DataFrame({
        "% datos": 100 * a["n"] / a["n"].sum(),
        "RMSE U": np.sqrt(a["eU"] / a["n"]), "RMSE V": np.sqrt(a["eV"] / a["n"]),
        "RMSE vel": np.sqrt(a["eS"] / a["n"]),
        "% pérdida viento": 100 * (a["eU"] / D.CONST[2] ** 2 + a["eV"] / D.CONST[3] ** 2)
        / (a["eU"] / D.CONST[2] ** 2 + a["eV"] / D.CONST[3] ** 2).sum(),
    })
    out.index.name = nombre
    return out


def main():
    d = D.cargar()
    os.makedirs(FIGS, exist_ok=True); os.makedirs(OOF, exist_ok=True)
    idx, P, G = oof_ridge()
    Y = d["Ytr"][idx]
    np.savez_compressed(os.path.join(OOF, "ridge_R01_oof.npz"), idx=idx, P=P)
    s = D.score(P, Y)
    print(f"OOF R01: score {s['score_oficial']:.4f} (promedio global; el CV medio por fold es 0.4097)")

    # ---------------------------------------------------------------- D12
    D.llenar_err_ridge({"idx": idx, "P": P})
    ch, cp = D.catalogo_horas(), D.catalogo_pixeles()
    print("D12: err_ridge_* llenos en los catálogos ("
          f"{ch['err_ridge_U'].notna().sum()} horas, {cp['err_ridge_U'].notna().sum()} píxeles)")

    # ---------------------------------------------------------------- errores
    EU, EV = P[..., 2] - Y[..., 2], P[..., 3] - Y[..., 3]
    vel_p, vel_y, vel_g = np.hypot(P[..., 2], P[..., 3]), np.hypot(Y[..., 2], Y[..., 3]), np.hypot(G[..., 2], G[..., 3])
    ES = vel_p - vel_y
    h_cat = ch[ch.conjunto == "train"].set_index("idx").loc[idx].reset_index()

    # por píxel (suma sobre horas)
    px = [(EU ** 2).sum(0).ravel(), (EV ** 2).sum(0).ravel(), (ES ** 2).sum(0).ravel()]
    n_px = np.full(2450, len(idx))
    # por hora (suma sobre píxeles)
    hr = [(EU ** 2).sum((1, 2)), (EV ** 2).sum((1, 2)), (ES ** 2).sum((1, 2))]
    n_hr = np.full(len(idx), 2450)

    T = {
        "zona / vertiente": tabla(cp["zona"] + " / " + cp["vertiente"], px, n_px, "zona / vertiente"),
        "banda de altura": tabla(cp["banda_altura"], px, n_px, "banda"),
        "tipo de relieve": tabla(cp["tipo_relieve"], px, n_px, "relieve"),
        "hora UTC (Lima)": tabla(h_cat["hora_utc"].map(lambda k: f"{k:02d} ({(k - 5) % 24:02d})"), hr, n_hr, "hora"),
        "régimen de viento GFS": tabla(h_cat["regimen_viento"], hr, n_hr, "régimen"),
        "sector de donde viene el viento GFS": tabla(h_cat["sector_viento"], hr, n_hr, "sector"),
        "fold": tabla(h_cat["fold"], hr, n_hr, "fold"),
    }
    # sesgo de velocidad: el WRF tiene vientos más fuertes que el GFS
    sesgo = pd.DataFrame({
        "vel WRF": [vel_y.mean()], "vel ridge": [vel_p.mean()], "vel GFS interp": [vel_g.mean()],
        "p99 WRF": [np.percentile(vel_y, 99)], "p99 ridge": [np.percentile(vel_p, 99)],
        "p99 GFS": [np.percentile(vel_g, 99)],
    }).round(2)
    # relación error ~ descriptores (por píxel)
    rm_px = np.sqrt((px[0] + px[1]) / (2 * len(idx)))
    corr = pd.Series({c: np.corrcoef(rm_px, cp[c])[0, 1] for c in
                      ["altura", "pendiente", "curvatura", "tpi_r3", "tpi_r9", "desnivel_subcelda",
                       "abrigo_este", "abrigo_oeste"]}).round(2)
    # error por velocidad real del WRF (el ridge subestima los vientos fuertes)
    bins = pd.cut(vel_y.ravel(), [0, 2, 4, 6, 8, 10, 40])
    por_vel = pd.DataFrame({"b": bins, "es": ES.ravel()}).groupby("b", observed=True)["es"].agg(
        ["mean", "count"]).rename(columns={"mean": "sesgo vel (ridge-WRF)", "count": "n"})
    por_vel["% datos"] = 100 * por_vel["n"] / por_vel["n"].sum()
    por_vel = por_vel.drop(columns="n").round(2)
    por_vel.index = por_vel.index.astype(str); por_vel.index.name = "vel WRF (m/s)"

    # ---------------------------------------------------------------- figuras
    ext = [d["wrf_lons"][0], d["wrf_lons"][-1], d["wrf_lats"][0], d["wrf_lats"][-1]]
    mapas = {"RMSE U (m/s)": np.sqrt(px[0] / len(idx)).reshape(70, 35),
             "RMSE V (m/s)": np.sqrt(px[1] / len(idx)).reshape(70, 35),
             "sesgo velocidad ridge−WRF (m/s)": ES.mean(0),
             "velocidad media WRF (m/s)": vel_y.mean(0)}
    fig, ax = plt.subplots(1, 4, figsize=(15, 6.5))
    for a, (t, m) in zip(ax, mapas.items()):
        kw = dict(cmap="RdBu_r", vmin=-np.abs(m).max(), vmax=np.abs(m).max()) if "sesgo" in t else dict(cmap="magma_r")
        im = a.imshow(m, origin="lower", extent=ext, **kw)
        a.contour(np.linspace(ext[0], ext[1], 35), np.linspace(ext[2], ext[3], 70), d["dem"],
                  levels=[2000, 4000, 5000], colors="k", linewidths=0.4)
        a.set_title(t, fontsize=10); fig.colorbar(im, ax=a, shrink=0.7)
    fig.suptitle("Errores del ridge R01 en validación cruzada (F1–F3). Curvas: 2000/4000/5000 m")
    fig.tight_layout(); fig.savefig(os.path.join(FIGS, "mapas_error_viento.png"), dpi=100); plt.close(fig)

    th = T["hora UTC (Lima)"]
    fig, a = plt.subplots(figsize=(7, 3.5))
    a.plot(range(8), th["RMSE U"], "o-", label="U"); a.plot(range(8), th["RMSE V"], "s-", label="V")
    a.set_xticks(range(8), th.index, rotation=30, fontsize=8); a.set_ylabel("RMSE (m/s)")
    a.set_title("Error del viento por hora (UTC, entre paréntesis Lima)"); a.legend(); a.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(FIGS, "error_viento_por_hora.png"), dpi=100); plt.close(fig)

    # ---------------------------------------------------------------- informe (tablas)
    md = ["# D10 · ¿Dónde y cuándo falla el viento? (tablas)", "",
          f"Modelo: ridge R01 (λ=5, GFS t−1..t+1), predicciones fuera de fold F1–F3, solo horas evaluadas "
          f"({len(idx)} horas × 2450 píxeles). `% pérdida viento` = parte de Σ(error²/c²) de U y V que aporta "
          "cada grupo; compararla con `% datos`.", ""]
    for t, df in T.items():
        md += [f"## Por {t}", "", df.round(2).to_markdown(), ""]
    md += ["## Velocidad: el ridge no alcanza los vientos fuertes del WRF", "", sesgo.to_markdown(index=False), "",
           por_vel.to_markdown(), "",
           "## Correlación (por píxel) entre RMSE del viento y descriptores del relieve", "",
           corr.to_frame("corr").to_markdown(), "",
           "Figuras: `figs/d10/mapas_error_viento.png`, `figs/d10/error_viento_por_hora.png`.", ""]
    with open(os.path.join(AQUI, "..", "docs", "modelo", "informe_D10_tablas.md"), "w") as f:
        f.write("\n".join(md))
    for t, df in T.items():
        print(f"\n== {t}\n{df.round(2).to_string()}")
    print("\n== velocidad\n", sesgo.to_string(index=False)); print(por_vel.to_string())
    print("\n== corr RMSE viento ~ descriptor\n", corr.to_string())


if __name__ == "__main__":
    main()
