"""
A13 · Ablación del relieve y del «lugar» por tipo de zona (regla en docs/modelo/registor.md, sección A13)
======================================================================================================
Solo lectura: predicciones fuera de muestra de la cola `experiments/colas/cola_a13_ablacion.sh` (F2 y F3, semillas 0–2):
  ab_ref (t3c) · ab_sinrel (sin relieve) · ab_sinlugar (sin coordenadas ni mapa estático) · ab_sinnada (sin ambos).

Grupos de celdas (todos sobre la grilla de 70×35; las regiones del artículo y de Pulgar Vidal son APROXIMACIONES):
  - R1/R2/R3 del artículo (aproximación topográfica de a12_aporte_r2_viento.py).
  - Regiones naturales de Pulgar Vidal por altura [límites POR VERIFICAR en la obra original, varían según la edición]:
    Chala < 500 m · Yunga 500–2300 (marítima al oeste de la divisoria, fluvial al este) · Quechua 2300–3500 ·
    Suni 3500–4000 · Puna 4000–4800 · Janca > 4800. El dominio NO tiene selva (Rupa-Rupa ni Omagua).
  - Vertiente: Pacífico (oeste de la divisoria) y Atlántico (este).
  - Latitud: tercios norte / centro / sur del dominio.
  - Clima (aproximación sin datos externos): tercios de la RH media del WRF en el train (seco / intermedio / húmedo).
  - Relieve que el GFS no ve: tercios de |altura − media de su celda GFS de 27 km|.
  - Zonas piloto (Marcará + Carhuaz + Yungay) y Huaraz.

Para cada grupo: L = media de RMSE_v / c_v (la pérdida del score) y error vectorial del viento, promedio de 3 semillas,
y la diferencia pareada por semilla y fold frente a ab_ref (6 pares). «Consistente» = los 6 pares con el mismo signo.

Uso:  python experiments/a13_ablacion_regiones.py | tee experiments/logs/a13_ablacion_regiones.txt
"""
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from a12_aporte_r2_viento import mascara_zona, regiones  # noqa: E402

OOF = os.path.join(AQUI, "oof")
CONST = np.array([25.360, 2.0652, 2.6776, 2.0876])
VARIANTES = {"ab_ref": "t3c completo", "ab_sinrel": "sin relieve", "ab_sinlugar": "sin lugar (coords + mapa)",
             "ab_sinnada": "sin relieve ni lugar"}
PULGAR = [("Chala (<500)", -1, 500), ("Yunga (500–2300)", 500, 2300), ("Quechua (2300–3500)", 2300, 3500),
          ("Suni (3500–4000)", 3500, 4000), ("Puna (4000–4800)", 4000, 4800), ("Janca (>4800)", 4800, 1e5)]


def grupos() -> dict:
    d = D.cargar()
    dem = d["dem"]
    H, W = dem.shape
    oeste = np.arange(W)[None, :] < D._linea_cresta()[:, None]   # igual que catalogo_pixeles(), sin leer el parquet
    reg = regiones()
    g = {f"Artículo {k}": reg == k for k in ("R1", "R2", "R3")}
    for nom, lo, hi in PULGAR:
        m = (dem >= lo) & (dem < hi)
        if nom.startswith("Yunga"):
            g["Yunga marítima (oeste)"] = m & oeste
            g["Yunga fluvial (este)"] = m & ~oeste
        else:
            g[nom] = m
    g["Vertiente del Pacífico"], g["Vertiente del Atlántico"] = oeste, ~oeste
    lat = np.repeat(d["wrf_lats"][:, None], W, 1)
    q1, q2 = np.quantile(d["wrf_lats"], [1 / 3, 2 / 3])
    g["Latitud sur"], g["Latitud centro"], g["Latitud norte"] = lat < q1, (lat >= q1) & (lat < q2), lat >= q2
    rh = d["Ytr"][..., 0].mean(0)
    r1, r2 = np.quantile(rh, [1 / 3, 2 / 3])
    g["Clima seco (RH baja)"], g["Clima intermedio"], g["Clima húmedo (RH alta)"] = rh < r1, (rh >= r1) & (rh < r2), rh >= r2
    A, nm = D.descriptores_dem()
    dz = np.abs(A[..., nm.index("desnivel_subcelda")])
    t1, t2 = np.quantile(dz, [1 / 3, 2 / 3])
    g["Relieve plano (|Δz| bajo)"], g["Relieve medio"], g["Relieve abrupto (|Δz| alto)"] = dz < t1, (dz >= t1) & (dz < t2), dz >= t2
    g["Zonas piloto"] = np.any([mascara_zona(z) for z in ("Marcará", "Carhuaz", "Yungay")], axis=0)
    g["Huaraz"] = mascara_zona("Huaraz")
    g["Dominio"] = np.ones((H, W), bool)
    return {k: v for k, v in g.items() if v.any()}


def medir(P, Y, m):
    e = (P - Y)[:, m]
    r = np.sqrt((e ** 2).mean(axis=(0, 1)))
    return float((r / CONST).mean()), float(np.sqrt((e[..., 2] ** 2 + e[..., 3] ** 2).mean())), r


def main():
    d = D.cargar()
    G = grupos()
    pd.set_option("display.width", 250)
    print("Celdas por grupo:")
    dem = d["dem"]
    for k, m in G.items():
        print(f"  {k:30s} {m.sum():5d} celdas · altura {dem[m].min():5.0f}–{dem[m].max():5.0f} m")

    # ---------------------------------------------------------------- 1. tipo de zona con los modelos vigentes
    print("\n" + "=" * 100 + "\n1. Error por tipo de zona: GFS interpolado, t3c (producto) y #24 · F2 + F3 (junio de 2024)\n" + "=" * 100)
    t3 = np.load(os.path.join(OOF, "t3c_5s.npz"))
    i0 = t3["oof_idx"]
    pq = np.load(os.path.join(OOF, "paq_24.npz"))
    assert np.array_equal(np.concatenate([pq["F2_idx"], pq["F3_idx"]]), i0)
    Y0, G0 = d["Ytr"][i0], D.gfs_interp(d["Xtr"])[i0]
    mods = {"GFS": G0, "t3c": t3["oof_P"], "#24": np.concatenate([pq["F2_P"], pq["F3_P"]])}
    filas = []
    for k, m in G.items():
        f = {"grupo": k}
        for nom, P in mods.items():
            L, vec, r = medir(P, Y0, m)
            f[f"L {nom}"], f[f"vec {nom}"] = L, vec
            if nom != "t3c":
                f[f"RH {nom}"], f[f"T {nom}"] = r[0], r[1]
        f["−% vec (#24 vs GFS)"] = 100 * (1 - f["vec #24"] / f["vec GFS"])
        f["−% T (#24 vs GFS)"] = 100 * (1 - f["T #24"] / f["T GFS"])
        filas.append(f)
    print("L = media de RMSE_v/c_v · vec = error vectorial del viento (m/s) · RH en % · T en K")
    print(pd.DataFrame(filas).to_string(index=False, float_format=lambda x: f"{x:6.2f}"))

    # ---------------------------------------------------------------- 2. ablación
    print("\n" + "=" * 100 + "\n2. Ablación (A13): ¿qué aporta el relieve y qué aporta «memorizar el lugar»?\n" + "=" * 100)
    faltan = [v for v in VARIANTES if not os.path.exists(os.path.join(OOF, f"{v}.npz"))]
    if faltan:
        print(f"Faltan resultados de la cola: {faltan}. Se analizan las variantes disponibles.")
    var = {v: np.load(os.path.join(OOF, f"{v}.npz")) for v in VARIANTES if v not in faltan}
    if "ab_ref" not in var:
        print("Sin ab_ref no hay comparación pareada. Fin.")
        return
    idx = var["ab_ref"]["oof_idx"]
    for v, z in var.items():
        assert np.array_equal(z["oof_idx"], idx), v
    Y = d["Ytr"][idx]
    fo = {f["nombre"]: f for f in D.folds()}
    fold = {f: np.isin(idx, fo[f]["val_eval"]) for f in ("F2", "F3")}
    print("Puntaje del dominio por variante (3 semillas promediadas): "
          + " · ".join(f"{VARIANTES[v]} L = {medir(z['oof_P'], Y, G['Dominio'])[0]:.4f}" for v, z in var.items()))

    filas = []
    for k, m in G.items():
        ref = {(s, f): medir(var["ab_ref"][f"oof_P_s{s}"][fold[f]], Y[fold[f]], m) for s in range(3) for f in fold}
        Lr, Vr, Rr = medir(var["ab_ref"]["oof_P"], Y, m)
        fila = {"grupo": k, "L ref": Lr, "vec ref": Vr, "T ref": Rr[1]}
        for v in VARIANTES:
            if v == "ab_ref" or v not in var:
                continue
            dif = [medir(var[v][f"oof_P_s{s}"][fold[f]], Y[fold[f]], m)[0] - ref[(s, f)][0] for s in range(3) for f in fold]
            difv = [medir(var[v][f"oof_P_s{s}"][fold[f]], Y[fold[f]], m)[1] - ref[(s, f)][1] for s in range(3) for f in fold]
            pos, neg = sum(x > 0 for x in dif), sum(x < 0 for x in dif)
            fila[f"ΔL {v[3:]}"] = 1000 * float(np.mean(dif))
            fila[f"Δvec {v[3:]}"] = float(np.mean(difv))
            fila[f"signo {v[3:]}"] = ("6/6 peor" if pos == 6 else "6/6 mejor" if neg == 6
                                      else f"mixto ({pos} peor, {neg} mejor)")
        filas.append(fila)
    T = pd.DataFrame(filas)
    pd.set_option("display.width", 250)
    print("\nL = media de RMSE_v/c_v de ab_ref (3 semillas promediadas). ΔL ×1000 = variante − ab_ref, media de 6 pares "
          "(semilla × fold); > 0 = quitar esa información EMPEORA (o sea, la información ayuda). Δvec en m/s.")
    print(T.to_string(index=False, float_format=lambda x: f"{x:7.3f}"))

    # Lectura automática con la regla escrita antes: solo signos 6/6
    print("\nConclusiones según la regla (6 de 6 pares con el mismo signo):")
    for v, nom in VARIANTES.items():
        if v == "ab_ref" or v not in var:
            continue
        ayuda = T[T[f"signo {v[3:]}"] == "6/6 peor"]["grupo"].tolist()
        dana = T[T[f"signo {v[3:]}"] == "6/6 mejor"]["grupo"].tolist()
        print(f"  {nom}: quitarla empeora en todos los pares en → {ayuda or 'ninguno'}")
        print(f"  {' ' * len(nom)}  quitarla mejora en todos los pares en → {dana or 'ninguno'}")

    # ---------------------------------------------------------------- 3. ¿cambia el semáforo de quema?
    # Mismas métricas que a12 (sección E): clases FFWI por celda contra el WRF, horas de quema 10/13/16 h de Lima.
    print("\n" + "=" * 100 + "\n3. Semáforo FFWI por variante (3 semillas promediadas) · celdas · horas de quema 10, 13 y 16 h de Lima\n"
          + "=" * 100)
    sys.path.insert(0, os.path.join(AQUI, "..", "app"))
    from semaforo import clase, ffwi  # noqa: E402  (fuente única de las reglas del semáforo)
    quema = np.isin((D.hora(d["ttr"][idx]) - 5) % 24, (10, 13, 16))
    Wc = clase(ffwi(Y[..., 0], Y[..., 1], Y[..., 2], Y[..., 3]))
    filas = []
    for nom_g in ("Zonas piloto", "Artículo R2", "Quechua (2300–3500)", "Dominio"):
        m = G[nom_g]
        w = Wc[quema][:, m]
        nv, rojo = w >= 1, w == 2
        for v, z in var.items():
            P = z["oof_P"]
            c = clase(ffwi(P[..., 0], P[..., 1], P[..., 2], P[..., 3]))[quema][:, m]
            filas.append({"grupo": nom_g, "variante": VARIANTES[v],
                          "peligro det. %": 100 * (c[nv] >= 1).mean(),
                          "rojo det. %": 100 * (c[rojo] == 2).mean() if rojo.any() else np.nan,
                          "rojos falsos %": 100 * ((c == 2) & ~rojo).sum() / max((c == 2).sum(), 1),
                          "acierto 2 niveles %": 100 * ((c >= 1) == nv).mean()})
    print(pd.DataFrame(filas).to_string(index=False, float_format=lambda x: f"{x:6.1f}"))


if __name__ == "__main__":
    main()
