"""
M10 (Angelo) · Ensamble ridge + LightGBM + U-Net con pesos por variable optimizados sobre las OOF.
=================================================================================================
Pesos: para cada variable, combinación convexa (pesos ≥ 0 que suman 1) que minimiza el RMSE OOF en
F1–F3 (búsqueda en grilla de paso PASO). Score HONESTO: los pesos de cada fold se eligen con los
otros dos (no con el fold evaluado). Los pesos finales (todos los folds) se aplican al test.

E3 (--grupos): pesos por (variable, grupo) en vez de solo por variable. Grupos legibles:
    vertiente  oeste / este de la divisoria (catálogo de píxeles)
    bloque     00–09 UTC (noche/madrugada local) / 12–21 UTC (día local)
    (Schulz & Lerch 2022: modelos "localmente adaptativos" en posprocesamiento.)
E4 (--recal-viento): después del ensamble, U y V se recalibran con Y ≈ a·P + b por (vertiente, hora UTC),
    ajustado fuera de fold: corrige la contracción hacia la media del viento fuerte (D10). Son 2 números
    por celda, se imprimen en una tabla.
I4 (--iw λ, propuestas_sub10.md): los pesos se ajustan con cada hora ponderada por (p_test / p_conjunto)^λ de su
    régimen del GFS (datos.pesos_iw, Sugiyama et al. 2007), para que las horas parecidas al test (viento fuerte,
    seco) cuenten más. Sigue siendo UN juego de pesos por variable. La misma corrida reporta la mezcla sin IW y con
    IW, cada una con el juez normal y con el juez ponderado al test (λ = 1), para comparar pareado.

Uso:
    python experiments/m10_ensamble.py ridge=oof/ridge_M1.npz lgbm=oof/lgbm_M3.npz unet=oof/unet_X.npz \
        [--grupos vertiente,bloque] [--recal-viento] [--csv submissions/sub_02.csv]
Cada .npz debe tener oof_idx/oof_P (val de F1–F3) y, para el CSV, test_idx/test_P.
"""
import argparse
import itertools
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

PASO = 0.05
FOLDS = ("F1", "F2", "F3")


def grilla(n):
    pasos = np.round(np.arange(0, 1 + 1e-9, PASO), 4)
    return [w + (round(1 - sum(w), 4),) for w in itertools.product(pasos, repeat=n - 1) if sum(w) <= 1 + 1e-9]


def _simplex(v):
    """Proyección euclídea sobre {w >= 0, suma(w) = 1}."""
    u = np.sort(v)[::-1]; c = np.cumsum(u) - 1
    r = np.nonzero(u - c / np.arange(1, len(v) + 1) > 0)[0][-1]
    return np.maximum(v - c[r] / (r + 1), 0)


def mejores_pesos(P, Y, mask, k, px=None, w_h=None):
    """Pesos convexos para la variable k que minimizan el MSE en `mask` (mínimos cuadrados en el
    símplex, resuelto con gradiente proyectado sobre la matriz de Gram m×m: exacto y rápido).
    px: máscara (70, 35) de píxeles del grupo (None = todos).
    w_h: peso por hora (largo = mask), I4; None = todas iguales."""
    # como Σw = 1, el error del ensamble es E·w con E = errores de cada modelo: min wᵀ(EᵀE)w
    sel = (lambda a: a[mask][:, px, k]) if px is not None else (lambda a: a[mask, ..., k])
    y = sel(Y).ravel().astype(np.float64)
    E = np.stack([sel(p).ravel().astype(np.float64) - y for p in P], 1)
    if w_h is None:
        G = E.T @ E / len(y)
    else:                                                    # cada hora pesa w_h en todos sus píxeles
        wp = np.repeat(w_h[mask].astype(np.float64), len(y) // int(mask.sum()))
        G = (E * wp[:, None]).T @ E / wp.sum()
    w = np.full(len(P), 1 / len(P)); paso = 1 / np.linalg.eigvalsh(G).max()
    for _ in range(200000):
        w_n = _simplex(w - paso * (G @ w))
        if np.abs(w_n - w).max() < 1e-12:
            break
        w = w_n
    return w


def pesos_caruana(P, Y, mask, k, dias, pasos=40, bolsas=20, frac=0.8, semilla=0, px=None):
    """P2 (backlog de Mauricio; Caruana et al. 2004): selección codiciosa CON reemplazo, empezando por el mejor miembro;
    los pesos son las frecuencias. Bagging: se repite con el 80 % de los DÍAS de `mask` y se promedian los pesos."""
    rng = np.random.default_rng(semilla)
    dias_m = np.unique(dias[mask])
    W = np.zeros(len(P))
    for _ in range(bolsas):
        sel_d = rng.choice(dias_m, max(1, int(frac * len(dias_m))), replace=False)
        m = mask & np.isin(dias, sel_d)
        sel = (lambda a: a[m][:, px, k]) if px is not None else (lambda a: a[m, ..., k])
        Pm = [sel(p).astype(np.float64) for p in P]
        y = sel(Y).astype(np.float64)
        cuenta = np.zeros(len(P)); suma = np.zeros_like(y)
        for paso in range(pasos):
            mejor, e_mejor = None, np.inf
            for j in range(len(P)):
                e = np.mean(((suma + Pm[j]) / (paso + 1) - y) ** 2)
                if e < e_mejor:
                    mejor, e_mejor = j, e
            cuenta[mejor] += 1; suma += Pm[mejor]
        W += cuenta / cuenta.sum()
    return W / bolsas


def combinar(P, W):
    return np.stack([sum(W[k][j] * P[j][..., k] for j in range(len(P))) for k in range(4)], -1)


def grupos(h, modo):
    """Lista de (nombre, máscara de muestras según la hora h, máscara de píxeles (70,35))."""
    gh = [("todas", lambda x: np.ones(len(x), bool))]
    if "bloque" in modo:
        gh = [("00-09", lambda x: x < 12), ("12-21", lambda x: x >= 12)]
    gp = [("todos", np.ones((70, 35), bool))]
    if "vertiente" in modo:
        o = (D.catalogo_pixeles().sort_values(["fila", "col"])["vertiente"].to_numpy() == "oeste").reshape(70, 35)
        gp = [("oeste", o), ("este", ~o)]
    return [(f"{a}/{b}", fh(h), mp) for a, fh in gh for b, mp in gp]


def ajustar_grupos(P, Y, mask, h, modo, ajustar=None):
    """{grupo: [pesos de RH, T, U, V]} ajustados en `mask` con `ajustar(P, Y, mask, k, px)` (símplex por defecto)."""
    ajustar = ajustar or mejores_pesos
    return {g: [ajustar(P, Y, mask & mh, v, mp) for v in range(4)] for g, mh, mp in grupos(h, modo)}


def combinar_grupos(P, Wg, h, modo):
    out = np.empty_like(P[0])
    for g, mh, mp in grupos(h, modo):
        C = combinar([p[mh] for p in P], Wg[g])
        tmp = out[mh]; tmp[:, mp] = C[:, mp]; out[mh] = tmp
    return out


def ajustar_recal(E, Y, mask, h):
    """E4: (a, b) por (vertiente, hora UTC, componente U/V) con mínimos cuadrados en `mask`."""
    o = (D.catalogo_pixeles().sort_values(["fila", "col"])["vertiente"].to_numpy() == "oeste").reshape(70, 35)
    R = {}
    for hh in np.unique(h[mask]):
        m = mask & (h == hh)
        for nv, mp in (("oeste", o), ("este", ~o)):
            for k in (2, 3):
                p = E[m][:, mp, k].ravel().astype(np.float64); y = Y[m][:, mp, k].ravel().astype(np.float64)
                a = np.cov(p, y, bias=True)[0, 1] / max(p.var(), 1e-9)
                a = float(np.clip(a, 0.8, 1.5))                 # límite de seguridad (y legible)
                R[(int(hh), nv, k)] = (a, float(y.mean() - a * p.mean()), mp)
    return R


def aplicar_recal(E, h, R):
    E = E.copy()
    for (hh, _, k), (a, b, mp) in R.items():
        m = h == hh
        if m.any():
            tmp = E[m]; tmp[:, mp, k] = a * tmp[:, mp, k] + b; E[m] = tmp
    return E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modelos", nargs="+", help="nombre=ruta.npz (rutas relativas a experiments/)")
    ap.add_argument("--csv", default=None)
    ap.add_argument("--metodo", default="simplex", choices=["simplex", "caruana"],
                    help="simplex: mínimos cuadrados en el símplex; caruana: selección codiciosa con bagging por días (P2)")
    ap.add_argument("--grupos", default="", help="E3: '', 'vertiente', 'bloque' o 'vertiente,bloque'")
    ap.add_argument("--recal-viento", action="store_true", help="E4: Y ≈ a·P + b en U, V por (vertiente, hora)")
    ap.add_argument("--guardar-npz", default=None,
                    help="I7: guarda la mezcla como .npz (oof_P FUERA DE FOLD, con los pesos de los otros folds; "
                         "test_P con los pesos finales), para usarla de profesor en m7 --pseudo")
    ap.add_argument("--iw", type=float, default=None,
                    help="I4: λ de los pesos de importancia por régimen al AJUSTAR los pesos (p. ej. 0.5 o 1)")
    a = ap.parse_args()
    if a.iw is not None and a.metodo != "simplex":
        sys.exit("--iw solo con --metodo simplex")
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    abrir = lambda r: np.load(r if os.path.isabs(r) else os.path.join(AQUI, r))
    # cada modelo: nombre=oof.npz  o  nombre=oof.npz:test.npz (test en un archivo aparte)
    archivos = []
    for m in a.modelos:
        n, ruta = m.split("=", 1)
        r_oof, _, r_test = ruta.partition(":")
        archivos.append((n, abrir(r_oof), abrir(r_test) if r_test else None))
    # se usan solo los folds que tienen TODOS los modelos (p. ej. F2 y F3 si alguno no tiene F1)
    folds_ok = [k for k in FOLDS if all(set(f[k]) <= set(o["oof_idx"].tolist()) for _, o, _ in archivos)]
    print("folds usados:", folds_ok)
    idx = np.concatenate([f[k] for k in folds_ok])
    fold = np.concatenate([[k] * len(f[k]) for k in folds_ok])
    Y = d["Ytr"][idx]
    nombres, P, T = [], [], []
    for n, o, ot in archivos:
        pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
        P.append(D.recorte_fisico(o["oof_P"][[pos[i] for i in idx]]))
        src = ot if ot is not None else (o if "test_P" in o else None)
        if src is not None:
            tp = {k: i for i, k in enumerate(src["test_idx"].tolist())}
            T.append(D.recorte_fisico(src["test_P"][[tp[i] for i in sorted(tp)]]))
            t_idx = np.array(sorted(tp))
        nombres.append(n)
        s = [D.score(P[-1][fold == k], Y[fold == k])["score_oficial"] for k in folds_ok]
        print(f"{n:8s} folds {np.round(s, 4).tolist()} CV {np.mean(s):.4f}")

    dias = np.array([k[:8] for k in d["ttr"][idx]])
    def iw(mask):
        """I4: peso por hora (largo = idx) con la distribución de regímenes de las horas de `mask` como referencia."""
        w = np.zeros(len(idx))
        w[mask] = D.pesos_iw(idx[mask], lam=a.iw)
        return w

    def ajustador(mask_ajuste, con_iw):
        if a.metodo == "caruana":
            return lambda P_, Y_, m_, v_, px=None: pesos_caruana(P_, Y_, m_, v_, dias, px=px)
        w_h = iw(mask_ajuste) if con_iw else None
        return lambda P_, Y_, m_, v_, px=None: mejores_pesos(P_, Y_, m_, v_, px=px, w_h=w_h)

    print("método de pesos:", a.metodo, "| grupos:", a.grupos or "ninguno", "| recal viento:", a.recal_viento,
          "| IW lambda:", a.iw)
    # score honesto: pesos de cada fold elegidos con los demás folds
    h = D.hora(d["ttr"][idx])
    variantes = [False, True] if a.iw is not None else [False]          # I4: sin IW y con IW, pareado
    res = {v: ([], [], []) for v in variantes}                           # (score, score ponderado al test, filas)
    E_oof = np.full_like(P[0], np.nan)                                   # I7: mezcla fuera de fold (variante elegida)
    for k in folds_ok:
        tr, te = fold != k, fold == k
        w_te = D.pesos_iw(idx[te], lam=1.0) if a.iw is not None else None    # juez ponderado al test (siempre λ = 1)
        for con_iw in variantes:
            Wg = ajustar_grupos(P, Y, tr, h, a.grupos, ajustador(tr, con_iw))
            E_all = combinar_grupos(P, Wg, h, a.grupos)
            if a.recal_viento:                               # E4: (a, b) ajustados SOLO con los otros folds
                E_all = aplicar_recal(E_all, h, ajustar_recal(E_all, Y, tr, h))
            E = D.recorte_fisico(E_all[te])
            if con_iw == variantes[-1]:
                E_oof[te] = E
            s = D.score(E, Y[te])
            res[con_iw][0].append(s["score_oficial"]); res[con_iw][2].append(s)
            if w_te is not None:
                res[con_iw][1].append(D.score(E, Y[te], w=w_te)["score_oficial"])
    for con_iw in variantes:
        sc, sw, filas = res[con_iw]
        rm = np.mean([[s[f"rmse_{v}"] for v in D.VARS] for s in filas], 0)
        etiqueta = "ENSAMBLE" if a.iw is None else f"ENSAMBLE {'con IW lambda=' + str(a.iw) if con_iw else 'sin IW':12s}"
        print(f"{etiqueta} (fuera de fold) folds {np.round(sc, 4).tolist()} CV {np.mean(sc):.4f} ± "
              f"{np.std(sc, ddof=1) if len(sc) > 1 else 0:.4f} | F3 {sc[folds_ok.index('F3')]:.4f} | RMSE "
              f"{np.round(rm, 3).tolist()}" + (f" | juez ponderado al test {np.round(sw, 4).tolist()} {np.mean(sw):.4f}"
                                               if sw else ""))
    if a.iw is not None:
        d0, d1 = np.array(res[True][0]) - res[False][0], np.array(res[True][1]) - res[False][1]
        print(f"I4 - delta (con IW - sin IW): juez normal {np.round(d0, 4).tolist()} | juez ponderado {np.round(d1, 4).tolist()}")
    sc = res[variantes[-1]][0]                               # lo que se guarda en el JSON = la variante elegida
    todo = np.ones(len(idx), bool)
    Wg = ajustar_grupos(P, Y, todo, h, a.grupos, ajustador(todo, a.iw is not None))
    if not a.grupos:                                         # formato de siempre: {variable: {modelo: peso}}
        pesos = {v: dict(zip(nombres, np.round(Wg["todas/todos"][k], 4).tolist())) for k, v in enumerate(D.VARS)}
        print("pesos finales:", json.dumps(pesos))
    else:                                                    # E3: {grupo: {variable: {modelo: peso}}}
        pesos = {g: {v: dict(zip(nombres, np.round(W[k], 4).tolist())) for k, v in enumerate(D.VARS)}
                 for g, W in Wg.items()}
        print("pesos finales por grupo:")
        for g, pv in pesos.items():
            print(f"  {g:14s} " + " | ".join(f"{v}: " + ", ".join(f"{n} {x:.2f}" for n, x in w.items())
                                            for v, w in pv.items()))
    Rc = None
    if a.recal_viento:
        Rc = ajustar_recal(combinar_grupos(P, Wg, h, a.grupos), Y, todo, h)
        print("recalibración del viento (a, b) por hora UTC × vertiente:")
        for (hh, nv, k), (aa, bb, _) in sorted(Rc.items()):
            print(f"  {hh:02d} UTC {nv:6s} {D.VARS[k]}: a {aa:.3f}  b {bb:+.3f}")
    if a.guardar_npz:                                        # I7: profesor para m7 --pseudo
        sal = {"oof_idx": idx, "oof_P": E_oof.astype(np.float32), "folds": np.array(folds_ok)}
        if len(T) == len(P):
            sal.update(test_idx=t_idx, test_P=D.recorte_fisico(combinar_grupos(
                T, Wg, D.hora(d["tte"][t_idx]), a.grupos) if Rc is None else aplicar_recal(
                combinar_grupos(T, Wg, D.hora(d["tte"][t_idx]), a.grupos), D.hora(d["tte"][t_idx]), Rc)).astype(np.float32))
        ruta = a.guardar_npz if os.path.isabs(a.guardar_npz) else os.path.join(AQUI, a.guardar_npz)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        np.savez_compressed(ruta, **sal)
        print(f"Guardado {a.guardar_npz} (oof fuera de fold{', test' if 'test_P' in sal else ', sin test'})")
    if a.csv:
        assert len(T) == len(P), "todos los modelos deben tener test_P para el CSV"
        ht = D.hora(d["tte"][t_idx])
        Et = combinar_grupos(T, Wg, ht, a.grupos)
        if Rc is not None:
            Et = aplicar_recal(Et, ht, Rc)
        Et = D.recorte_fisico(Et)
        os.makedirs(os.path.dirname(os.path.abspath(a.csv)), exist_ok=True)
        sub = D.armar_submission(Et, t=d["tte"][t_idx], ruta_csv=a.csv)
        json.dump({"modelos": a.modelos, "pesos": pesos, "metodo": a.metodo, "grupos": a.grupos,
                   "recal_viento": a.recal_viento, "iw": a.iw, "cv": float(np.mean(sc)), "folds": sc,
                   "recal": None if Rc is None else {f"{hh:02d}_{nv}_{D.VARS[k]}": [aa, bb]
                                                     for (hh, nv, k), (aa, bb, _) in sorted(Rc.items())}},
                  open(a.csv.replace(".csv", ".json"), "w"), indent=1)
        print(f"CSV {a.csv} ({len(sub)} filas). Media por variable: {sub[D.VARS].mean().round(2).to_dict()}")


if __name__ == "__main__":
    main()
