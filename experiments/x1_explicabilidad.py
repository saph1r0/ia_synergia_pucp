"""
X1 · Explicabilidad del modelo (ridge + U-Net residual + LightGBM).
====================================================================
Todo se calcula en el fold F3 (val 16–30 jun, el más parecido al test), con el juez de datos.py.

  1. ridge     Mapas de coeficientes del ridge por (hora, píxel): cuánto "confía" en el GFS de la misma
               variable (suma de coeficientes estandarizados en t−2..t+2). Chequeo físico.
  2. errores   Error del modelo por régimen de la hora (humedad, viento, sector), vertiente, tipo de relieve
               y hora UTC, para cualquier .npz con oof_idx/oof_P (p. ej. la U-Net y el ensamble).
  3. permut    Importancia por permutación de grupos de canales de la U-Net: Δscore al barajar el grupo
               entre horas (se conserva la estructura espacial). Es agnóstico al modelo.
  4. saliencia Integrated Gradients (Sundararajan et al. 2017) de la U-Net para U/V/T/RH en píxeles clave,
               agregado sobre horas como en González-Abad et al. 2023 (ASM): mapa de "de dónde mira" la red
               y peso de cada grupo de canales.
  5. shap      TreeSHAP del LightGBM residual (pred_contrib de LightGBM) en una muestra del val de F3.

Uso:
    python experiments/x1_explicabilidad.py --partes ridge,errores --oof unet=oof/unet_R19.npz
    python experiments/x1_explicabilidad.py --partes permut,saliencia      # entrena 1 U-Net en F3 (~min)
    python experiments/x1_explicabilidad.py --partes shap
Salidas: experiments/figs/x1/*.png y docs/modelo/informe_X1_explicabilidad.md (se agrega por secciones).
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

FIGS = os.path.join(AQUI, "figs", "x1")
INFORME = os.path.join(AQUI, "..", "docs", "modelo", "informe_X1_explicabilidad.md")
FOLD = "F3"
# misma configuración que R19 / sub #2
ARGS_R19 = dict(feats="gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo", ridge_in=True, coords=True,
                wd=0.05, drop=0.3, ema=0.999, epocas=30, lote=16, lr=2e-3, base=48, cada=10, ruido=0.0,
                peso_eval=1.0, vida_media=None, peso_regimen=False, peso_viento=0.0, static=0)


def plt_():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def escribir(titulo, texto):
    """Agrega (o reemplaza) una sección del informe."""
    previo = open(INFORME).read() if os.path.exists(INFORME) else "# X1 · Explicabilidad del modelo\n"
    marca = f"\n## {titulo}\n"
    if marca in previo:
        ini = previo.index(marca); fin = previo.find("\n## ", ini + len(marca))
        previo = previo[:ini] + (previo[fin:] if fin >= 0 else "")
    open(INFORME, "w").write(previo.rstrip() + "\n" + marca + texto.strip() + "\n")
    print(marca + texto)


def mapa(ax, A, titulo, cmap="RdBu_r", centro=True):
    v = np.nanpercentile(np.abs(A), 98) if centro else None
    im = ax.imshow(A, origin="lower", cmap=cmap, vmin=-v if centro else None, vmax=v if centro else None)
    ax.contour(D._datos()["dem"], levels=[3000, 4500], colors="k", linewidths=0.4)
    ax.set_title(titulo, fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    return im


# ----------------------------------------------------------------------------- 1. ridge
def parte_ridge():
    from fase2_validacion import fit_mos
    plt = plt_()
    d = D.cargar()
    F = D.ventana(D.gfs_interp(d["Xtr"]), d["ttr"])
    h = D.hora(d["ttr"]); ev = np.isin(h, D.EVAL_H)
    M = fit_mos(d["Ytr"][ev], F[ev], h[ev], lam=10.0)
    nl = len(D.LAGS)
    fig, ax = plt.subplots(2, 4, figsize=(11, 8))
    filas = []
    for r, hh in enumerate((9, 21)):                         # 04 h y 16 h locales
        beta = M[hh][0]                                       # (70,35,1+20,4)
        for k, v in enumerate(D.VARS):
            c = sum(beta[..., 1 + li * 4 + k, k] for li in range(nl))   # coef. del GFS de la misma variable
            sd_y = d["Ytr"][ev][h[ev] == hh][..., k].std(0) + 1e-6
            conf = c / sd_y                                   # ≈ fracción de la variabilidad explicada por el GFS propio
            im = mapa(ax[r, k], conf, f"{v} · {hh:02d} UTC", cmap="viridis", centro=False)
            fig.colorbar(im, ax=ax[r, k], shrink=0.6)
            cp = D.catalogo_pixeles().sort_values(["fila", "col"])
            for t in ("valle", "ladera", "cresta"):
                filas.append({"hora": hh, "var": v, "relieve": t,
                              "confianza_media": float(conf.ravel()[cp["tipo_relieve"].to_numpy() == t].mean())})
    fig.suptitle("Ridge: Σ coeficientes del GFS propio (t−2..t+2) / desv. del WRF · contornos 3000 y 4500 m")
    os.makedirs(FIGS, exist_ok=True); fig.savefig(os.path.join(FIGS, "ridge_confianza_gfs.png"), dpi=120); plt.close(fig)
    T = pd.DataFrame(filas).pivot_table(index=["hora", "var"], columns="relieve", values="confianza_media")
    escribir("1. Ridge: cuánto confía en el GFS", (
        "Mapa `figs/x1/ridge_confianza_gfs.png`. Valor ≈ 1: el WRF sigue al GFS de la misma variable; ≈ 0: el GFS "
        "propio no explica el píxel y pesan otras variables/lags o la media local (relieve).\n\n"
        + T.round(3).to_markdown()))


# ----------------------------------------------------------------------------- 2. errores
def parte_errores(oofs):
    d = D.cargar()
    ch = D.catalogo_horas(); ch = ch[ch.conjunto == "train"].set_index("idx")
    cp = D.catalogo_pixeles().sort_values(["fila", "col"])
    idx = {f["nombre"]: f["val_eval"] for f in D.folds()}[FOLD]
    Y = d["Ytr"][idx]
    salida = []
    for nombre, ruta in oofs:
        o = np.load(ruta if os.path.isabs(ruta) else os.path.join(AQUI, ruta))
        pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
        P = D.recorte_fisico(o["oof_P"][[pos[i] for i in idx]])
        E2 = (P.astype(np.float64) - Y) ** 2 / D.CONST ** 2        # error² normalizado por c_v
        tot = E2.sum()
        partes = []
        for col in ("regimen_viento", "regimen_humedad", "sector_viento", "hora_utc"):
            g = ch.loc[idx, col].to_numpy()
            for k in pd.unique(g):
                m = g == k
                partes.append({"eje": col, "grupo": str(k), "%horas": 100 * m.mean(),
                               "%pérdida": 100 * E2[m].sum() / tot,
                               **{f"rmse_{v}": float(np.sqrt(((P[m][..., j] - Y[m][..., j]) ** 2).mean()))
                                  for j, v in enumerate(D.VARS)}})
        for col in ("vertiente", "tipo_relieve", "banda_altura"):
            g = cp[col].to_numpy().reshape(70, 35)
            for k in pd.unique(g.ravel()):
                m = g == k
                partes.append({"eje": col, "grupo": str(k), "%horas": 100 * m.mean(),
                               "%pérdida": 100 * E2[:, m].sum() / tot,
                               **{f"rmse_{v}": float(np.sqrt(((P[:, m, j] - Y[:, m, j]) ** 2).mean()))
                                  for j, v in enumerate(D.VARS)}})
        T = pd.DataFrame(partes).rename(columns={"%horas": "%muestras"})
        # sesgo del viento fuerte (contracción hacia la media)
        s_y = np.hypot(Y[..., 2], Y[..., 3]); s_p = np.hypot(P[..., 2], P[..., 3])
        b = [(lo, hi, float((s_p - s_y)[(s_y >= lo) & (s_y < hi)].mean()), float(((s_y >= lo) & (s_y < hi)).mean() * 100))
             for lo, hi in ((0, 2), (2, 4), (4, 6), (6, 8), (8, 99))]
        sesgo = pd.DataFrame(b, columns=["desde", "hasta", "sesgo velocidad (m/s)", "% píxel-horas"])
        salida.append(f"### {nombre} · score {D.score(P, Y)['score_oficial']:.4f}\n\n"
                      + T.round(3).to_markdown(index=False) + "\n\nSesgo de la velocidad por rango del viento real:\n\n"
                      + sesgo.round(3).to_markdown(index=False))
    escribir(f"2. Dónde se equivoca el modelo ({FOLD})", (
        "`%pérdida` = parte del error² normalizado (por c_v, como el score) que cae en cada grupo. Un grupo con "
        "%pérdida ≫ %muestras es donde conviene mejorar.\n\n" + "\n\n".join(salida)))


# ----------------------------------------------------------------------------- U-Net de F3
def unet_f3(semilla=0):
    import torch
    import m7_unet_residual as M7
    a = argparse.Namespace(**ARGS_R19)
    M7.MASCARA_VARS = torch.ones(4)
    D.cargar()
    R = dict(np.load(M7.RIDGE24))
    feats = tuple(a.feats.split(","))
    Dt = M7.preparar(FOLD, R, feats, a.ridge_in, a.coords)
    t0 = time.time()
    net, curva = M7.entrenar(Dt, a, semilla)
    print(f"U-Net F3 semilla {semilla}: curva {curva} | {time.time() - t0:.0f}s", flush=True)
    # nombres de canales en el orden de preparar(): features + ridge(4) + coords(2)
    _, _, meta = D.pedir("val", fold=FOLD, features=feats, solo_eval=True)
    nombres = meta.attrs["canales"] + [f"ridge_{v}" for v in D.VARS] + ["coord_fila", "coord_col"]
    assert len(nombres) == Dt["Xv"].shape[1], (len(nombres), Dt["Xv"].shape)
    return M7, net, Dt, nombres


def grupos_canales(nombres):
    """Grupos legibles: GFS por variable, GFS por lag, relieve, ridge, hora, coordenadas."""
    G = {}
    for i, n in enumerate(nombres):
        if n.startswith("gfs_"):
            _, v, lag = n.split("_")
            G.setdefault(f"GFS {v} (todos los lags)", []).append(i)
            G.setdefault(f"GFS lag {lag}", []).append(i)
        elif n.startswith("ridge_"):
            G.setdefault("predicción del ridge", []).append(i)
        elif n.startswith("hora"):
            G.setdefault("hora del día", []).append(i)
        elif n.startswith("coord"):
            G.setdefault("coordenadas", []).append(i)
        elif n in ("flujo_pendiente", "viento_valle"):
            G.setdefault("viento × relieve", []).append(i)
        else:
            G.setdefault("relieve (dem, descriptores, abrigo)", []).append(i)
    return G


# ----------------------------------------------------------------------------- 3. permutación
def parte_permut(M7, net, Dt, nombres, repeticiones=3):
    import torch
    Xv = Dt["Xv"]; Y = Dt["Yv"]
    base = D.score(M7.predecir(net, Xv.to(M7.DEV), Dt["rv"]), Y)
    rng = np.random.default_rng(0)
    filas = []
    for g, cols in grupos_canales(nombres).items():
        ds = []
        for _ in range(repeticiones):
            Xp = Xv.clone(); perm = torch.from_numpy(rng.permutation(len(Xv)))
            Xp[:, cols] = Xv[perm][:, cols]
            s = D.score(M7.predecir(net, Xp.to(M7.DEV), Dt["rv"]), Y)
            ds.append([base["score_oficial"] - s["score_oficial"]]
                      + [s[f"rmse_{v}"] - base[f"rmse_{v}"] for v in D.VARS])
        m = np.mean(ds, 0)
        filas.append({"grupo": g, "n_canales": len(cols), "Δscore (pérdida al barajar)": m[0],
                      **{f"ΔRMSE {v}": m[1 + j] for j, v in enumerate(D.VARS)}})
    T = pd.DataFrame(filas).sort_values("Δscore (pérdida al barajar)", ascending=False)
    escribir("3. Importancia por permutación (U-Net, F3)", (
        f"Score de referencia {base['score_oficial']:.4f}. Cada grupo de canales se baraja entre horas del val "
        f"({repeticiones} repeticiones); se reporta cuánto empeora. Los grupos por variable y por lag se solapan "
        "(un mismo canal está en los dos).\n\n" + T.round(4).to_markdown(index=False)))


# ----------------------------------------------------------------------------- 4. saliencia
def parte_saliencia(M7, net, Dt, nombres, n_horas=48, pasos=24):
    """Integrated Gradients de la salida (residuo) en un píxel respecto de todas las entradas; línea base =
    0 (= media del train, porque las entradas están normalizadas). Se agrega |atribución| sobre horas (ASM)."""
    import torch
    plt = plt_()
    cp = D.catalogo_pixeles().sort_values(["fila", "col"]).reset_index(drop=True)
    # píxeles clave: cresta más alta, valle más profundo (tpi), y el píxel de la vertiente oeste con más error de viento
    Y, rv = Dt["Yv"], Dt["rv"]
    P = M7.predecir(net, Dt["Xv"].to(M7.DEV), rv)
    ev = (((P[..., 2:] - Y[..., 2:]) ** 2).sum(-1)).mean(0).ravel()
    oeste = cp["vertiente"].to_numpy() == "oeste"
    claves = {"cresta": int(cp["tpi_r9"].idxmax()), "valle": int(cp["tpi_r9"].idxmin()),
              "peor viento (oeste)": int(np.where(oeste, ev, -1).argmax())}
    rng = np.random.default_rng(0)
    sel = torch.from_numpy(np.sort(rng.choice(len(Dt["Xv"]), min(n_horas, len(Dt["Xv"])), replace=False)))
    X = Dt["Xv"][sel].to(M7.DEV)
    net.eval()
    G = grupos_canales(nombres)
    filas, mapas = [], {}
    for nombre_px, p in claves.items():
        fi, co = divmod(p, 35)
        for k, v in enumerate(D.VARS):
            tot = torch.zeros_like(X)
            for a in torch.linspace(1 / pasos, 1, pasos, device=X.device):
                xa = (a * X).requires_grad_(True)
                out = net(xa)[:, k, fi, co].sum()
                tot += torch.autograd.grad(out, xa)[0]
            ig = (X * tot / pasos).detach().abs().cpu().numpy()      # (n, c, 70, 35)
            por_canal = ig.sum((0, 2, 3)); por_canal = por_canal / por_canal.sum()
            mapas[(nombre_px, v)] = ig.sum((0, 1))
            yy, xx = np.mgrid[:70, :35]
            dist = np.hypot((yy - fi) * 3, (xx - co) * 3)            # km (celdas de 3 km)
            w = ig.sum((0, 1)); w = w / w.sum()
            filas.append({"píxel": f"{nombre_px} ({fi},{co}) {cp.loc[p, 'altura']:.0f} m", "var": v,
                          "dist. media de la atribución (km)": float((w * dist).sum()),
                          "% en 15 km": float(100 * w[dist <= 15].sum()),
                          **{g: float(100 * por_canal[c].sum()) for g, c in G.items() if "lag" not in g}})
    fig, ax = plt.subplots(len(claves), 4, figsize=(11, 4 * len(claves)))
    for r, nombre_px in enumerate(claves):
        fi, co = divmod(claves[nombre_px], 35)
        for k, v in enumerate(D.VARS):
            mapa(ax[r, k], mapas[(nombre_px, v)], f"{nombre_px} · {v}", cmap="magma", centro=False)
            ax[r, k].plot(co, fi, "c+", ms=10)
    fig.suptitle("Integrated Gradients agregado (|atribución| sumada en canales y horas) · contornos 3000/4500 m")
    os.makedirs(FIGS, exist_ok=True); fig.savefig(os.path.join(FIGS, "saliencia_ig.png"), dpi=110); plt.close(fig)
    T = pd.DataFrame(filas)
    escribir("4. Saliencia (Integrated Gradients, U-Net F3)", (
        f"{len(sel)} horas del val, {pasos} pasos. Mapa: `figs/x1/saliencia_ig.png`. Columnas de grupos = % de la "
        "atribución total. Si la atribución se concentra cerca del píxel y en GFS + relieve, la red usa información "
        "físicamente razonable; si se dispersa a bordes o coordenadas, es una señal de alerta (González-Abad 2023).\n\n"
        + T.round(1).to_markdown(index=False)))


# ----------------------------------------------------------------------------- 5. SHAP del LightGBM
def parte_shap(n_filas=40000):
    import m3_lgbm_residual as M3
    D.cargar()
    R = dict(np.load(M3.RIDGE))
    f = {x["nombre"]: x for x in D.folds()}[FOLD]
    Xa, Ya, ra, _, nombres = M3.tabla("train", f, R, f"{FOLD}_trn")
    params = dict(M3.PARAMS); params["num_threads"] = os.cpu_count()
    t0 = time.time()
    mods = M3.entrenar(Xa, Ya - ra, params, M3.N_ITER)
    print(f"LightGBM F3 entrenado en {time.time() - t0:.0f}s", flush=True)
    del Xa
    Xv, _, _, _, _ = M3.tabla("val", f, R, f"{FOLD}_val")
    sel = np.random.default_rng(0).choice(len(Xv), min(n_filas, len(Xv)), replace=False)
    filas = {}
    for k, v in enumerate(D.VARS):
        C = mods[k].predict(Xv[sel], pred_contrib=True)[:, :-1]     # TreeSHAP; última col = valor esperado
        filas[v] = np.abs(C).mean(0)
    T = pd.DataFrame(filas, index=nombres)
    T = T / T.sum()
    top = pd.concat({v: T[v].sort_values(ascending=False).head(10).rename("peso") for v in D.VARS})
    escribir("5. TreeSHAP del LightGBM residual (F3)", (
        f"|SHAP| medio normalizado (suma 1 por variable) en {len(sel)} filas (hora × píxel) del val. Top 10 por variable. "
        "`h_*` = contexto de gran escala de la hora (media del GFS en el dominio).\n\n"
        + top.round(3).reset_index().rename(columns={"level_0": "var", "level_1": "feature"}).to_markdown(index=False)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--partes", default="ridge,errores,permut,saliencia,shap")
    ap.add_argument("--oof", nargs="*", default=[], help="nombre=ruta.npz para la parte 'errores'")
    ap.add_argument("--semilla", type=int, default=0)
    a = ap.parse_args()
    partes = a.partes.split(",")
    if "ridge" in partes:
        parte_ridge()
    if "errores" in partes and a.oof:
        parte_errores([x.split("=") for x in a.oof])
    if "permut" in partes or "saliencia" in partes:
        M7, net, Dt, nombres = unet_f3(a.semilla)
        if "permut" in partes:
            parte_permut(M7, net, Dt, nombres)
        if "saliencia" in partes:
            parte_saliencia(M7, net, Dt, nombres)
    if "shap" in partes:
        parte_shap()


if __name__ == "__main__":
    main()
