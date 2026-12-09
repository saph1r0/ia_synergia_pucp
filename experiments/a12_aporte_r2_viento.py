"""
A12 · Nuestro aporte frente al artículo base: región de cordillera (R2), relieve, arranque del WRF y viento
=========================================================================================================
Solo lectura: usa la data oficial (train.npz, static.npz) y predicciones fuera de muestra ya guardadas.
No entrena nada ni toca models/ ni submissions/.

Artículo: Carhuancho et al. (2025), AIIG 6, 100143 (doi:10.1016/j.aiig.2025.100143; ver docs/referencias/papers/README.md). Divide el dominio en R1 (oeste,
costa árida), R2 (centro, cordillera) y R3 (este, influencia amazónica) y reporta que R2 tiene el mayor error,
sobre todo en el viento (Tabla 7; pp. 9 y 11), y que la altura ayudó en R1 y R3 pero empeoró R2 (p. 8).

Regiones de este script = APROXIMACIÓN topográfica (el artículo usa Köppen-Geiger + SRTM y no publica la máscara):
  R3 = al este de la divisoria de la Cordillera Blanca (`datos._linea_cresta`).
  R1 = al oeste de la cresta de la Cordillera Negra (máximo del relieve suavizado al oeste del fondo del valle del
       Santa, mediana móvil de 11 filas).
  R2 = entre ambas crestas: Callejón de Huaylas y las dos cordilleras.

Secciones:
  A. RMSE por región y variable: GFS interpolado, t3c (5 semillas, el miembro del producto) y el paquete del #24.
  B. Relieve y arranque del WRF: error vectorial del viento por hora UTC y por desnivel con el GFS (lo que el GFS
     de 27 km no ve). Incluye el núcleo del arranque `n00` (interpolador tipo WPS aprendido; it. 54).
  C. Viento fuerte por región: sesgo de la velocidad (modelo − WRF) por tramo de velocidad del WRF.
  D. Dispersión entre semillas de t3c como confianza en vivo: ¿el error crece con la dispersión?
  E. Prueba de producto (regla escrita ANTES de correr): mapeo de cuantiles de la velocidad del viento por hora UTC
     y región, ajustado en un fold y aplicado en el otro (F2 → F3 y F3 → F2), solo para el semáforo FFWI.
     Regla: se propone para el producto si, en las 3 zonas piloto juntas, sube la detección de horas de peligro
     (ámbar + rojo) y la de rojos, y el acierto de 2 niveles en 10–16 h de Lima no baja más de 1 punto.
     Variante E2 (también fijada antes): mapeo de cuantiles del viento y de la RH.

Uso:  python experiments/a12_aporte_r2_viento.py | tee experiments/logs/a12_aporte_r2_viento.txt
"""
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
sys.path.insert(0, os.path.join(AQUI, "..", "app"))
from semaforo import ZONAS, caja, clase, ffwi  # noqa: E402  (fuente única de las reglas del semáforo)

OOF = os.path.join(AQUI, "oof")
VARS = ["RH", "T", "U", "V"]
CONST = np.array([25.360, 2.0652, 2.6776, 2.0876])
PILOTO = ("Marcará", "Carhuaz", "Yungay")
HORAS_QUEMA_LIMA = (10, 13, 16)
# Tabla 7 del artículo, conjunto de test, paso t (RMSE de U, m/s): R1 1.40 · R2 2.61 · R3 1.72
ARTICULO_U_T = {"R1": 1.40, "R2": 2.61, "R3": 1.72}


def regiones() -> np.ndarray:
    d = D.cargar()
    dem = d["dem"].astype(float)
    zs = D._media_caja(dem, 3)
    cb = np.round(D._linea_cresta()).astype(int)
    H, W = dem.shape
    cn = np.zeros(H)
    for r in range(H):
        lo = max(0, cb[r] - 14)
        cv = lo + int(np.argmin(zs[r, lo:cb[r]])) if cb[r] > lo else 0
        cn[r] = int(np.argmax(zs[r, :cv + 1])) if cv > 0 else 0
    cn = np.round(pd.Series(cn).rolling(11, center=True, min_periods=1).median().to_numpy()).astype(int)
    reg = np.empty((H, W), dtype="<U2")
    for r in range(H):
        reg[r, :cn[r]] = "R1"
        reg[r, cn[r]:cb[r] + 1] = "R2"
        reg[r, cb[r] + 1:] = "R3"
    return reg


def mascara_zona(nombre):
    d = D.cargar()
    r, c = caja(d["wrf_lats"], d["wrf_lons"], *ZONAS[nombre])
    m = np.zeros(d["dem"].shape, bool)
    m[np.ix_(r, c)] = True
    return m


def rmse_mask(P, Y, m):
    e = (P - Y)[:, m]                                   # (n, k, 4)
    r = np.sqrt((e ** 2).mean(axis=(0, 1)))
    vec = float(np.sqrt((e[..., 2] ** 2 + e[..., 3] ** 2).mean()))
    return r, vec


def hdr(s):
    print("\n" + "=" * 100 + f"\n{s}\n" + "=" * 100)


def main():
    d = D.cargar()
    Ytr, ttr = d["Ytr"], d["ttr"]
    G_all = D.gfs_interp(d["Xtr"])
    reg = regiones()
    dem = d["dem"]
    zonas = {z: mascara_zona(z) for z in ZONAS}
    piloto = np.any([zonas[z] for z in PILOTO], axis=0)

    hdr("0. Regiones (aproximación topográfica de R1/R2/R3 del artículo)")
    for k, (lo, hi) in {"R1": (48, 3798), "R2": (891, 6688), "R3": (1644, 4652)}.items():
        m = reg == k
        print(f"{k}: {m.sum():4d} celdas · altura {dem[m].min():5.0f}–{dem[m].max():5.0f} m "
              f"(artículo, SRTM 30 m: {lo}–{hi} m)")
    for z, m in zonas.items():
        rr, n = np.unique(reg[m], return_counts=True)
        print(f"  {z:8s}: {m.sum():2d} celdas · región {dict(zip(rr, n.tolist()))}")

    # ---------------------------------------------------------------- A. por región
    t3 = np.load(os.path.join(OOF, "t3c_5s.npz"))
    idx = t3["oof_idx"]
    Y, G, M = Ytr[idx], G_all[idx], t3["oof_P"]
    pq = np.load(os.path.join(OOF, "paq_24.npz"))
    P24 = {f: pq[f"{f}_P"] for f in ("F1", "F2", "F3")}
    I24 = {f: pq[f"{f}_idx"] for f in ("F1", "F2", "F3")}
    assert np.array_equal(np.concatenate([I24["F2"], I24["F3"]]), idx), "orden de F2+F3 distinto"
    P24_23 = np.concatenate([P24["F2"], P24["F3"]])

    hdr("A. RMSE por región, F2 + F3 (junio de 2024, 232 horas evaluadas)")
    print("L = media de RMSE_v / c_v (la pérdida del score oficial; menor es mejor). Vec = error vectorial del viento (m/s).")
    filas = []
    areas = [("R1", reg == "R1"), ("R2", reg == "R2"), ("R3", reg == "R3"),
             ("Piloto (Marcará+Carhuaz+Yungay)", piloto), ("Huaraz", zonas["Huaraz"]),
             ("Dominio", np.ones_like(piloto))]
    for nom, m in areas:
        for mod, P in (("GFS interpolado", G), ("t3c 5 sem. (producto)", M), ("#24 paquete", P24_23)):
            r, vec = rmse_mask(P, Y, m)
            filas.append({"área": nom, "modelo": mod, "RH": r[0], "T": r[1], "U": r[2], "V": r[3],
                          "vec": vec, "L": float((r / CONST).mean())})
    A = pd.DataFrame(filas)
    print(A.to_string(index=False, float_format=lambda x: f"{x:6.3f}"))
    print("\nReducción del error frente al GFS (%, t3c / #24):")
    for nom, _ in areas:
        a = A[A["área"] == nom].set_index("modelo")
        g = a.loc["GFS interpolado"]
        txt = " · ".join(f"{c} {100 * (1 - a.loc['t3c 5 sem. (producto)', c] / g[c]):5.1f} / "
                         f"{100 * (1 - a.loc['#24 paquete', c] / g[c]):5.1f}" for c in ("RH", "T", "U", "V", "vec"))
        print(f"  {nom:32s} {txt}")
    print("\nCociente R2/R1 y R3/R1 del RMSE de U (el artículo, Tabla 7 test paso t: "
          f"R2/R1 = {ARTICULO_U_T['R2'] / ARTICULO_U_T['R1']:.2f}, R3/R1 = {ARTICULO_U_T['R3'] / ARTICULO_U_T['R1']:.2f}):")
    for mod in ("GFS interpolado", "t3c 5 sem. (producto)", "#24 paquete"):
        a = A[A["modelo"] == mod].set_index("área")["U"]
        print(f"  {mod:24s} R2/R1 = {a['R2'] / a['R1']:.2f} · R3/R1 = {a['R3'] / a['R1']:.2f} "
              f"· U: R1 {a['R1']:.2f}, R2 {a['R2']:.2f}, R3 {a['R3']:.2f} m/s")
    print("  OJO: el artículo usa otra partición y otra tarea (t, t+1, t+2); solo los cocientes son comparables, y con cautela.")

    # ---------------------------------------------------------------- B. relieve y arranque
    hdr("B. Relieve × hora desde el arranque del WRF (00 UTC), F1 + F2 + F3 (46 días), error vectorial del viento (m/s)")
    A_dem, nm = D.descriptores_dem()
    des = np.abs(A_dem[..., nm.index("desnivel_subcelda")])
    q1, q2 = np.quantile(des, [1 / 3, 2 / 3])
    clases_rel = {"plano (|Δz| bajo)": des < q1, "medio": (des >= q1) & (des < q2), "abrupto (|Δz| alto)": des >= q2}
    print(f"|Δz| = |altura − media de su celda GFS de 27 km| (lo que el GFS no ve). Terciles: {q1:.0f} y {q2:.0f} m.")
    idx46 = np.concatenate([I24[f] for f in ("F1", "F2", "F3")])
    Y46, G46 = Ytr[idx46], G_all[idx46]
    P46 = np.concatenate([P24[f] for f in ("F1", "F2", "F3")])
    h46 = D.hora(ttr[idx46])
    n00 = np.concatenate([np.load(os.path.join(OOF, "n00_f1.npz"))["oof_P"], np.load(os.path.join(OOF, "n00.npz"))["oof_P"]])
    n00_idx = np.concatenate([np.load(os.path.join(OOF, "n00_f1.npz"))["oof_idx"], np.load(os.path.join(OOF, "n00.npz"))["oof_idx"]])
    assert np.array_equal(n00_idx, idx46), "n00 no está en el mismo orden"

    def vec_err(P, Yr, sel, m):
        e = (P[sel] - Yr[sel])[:, m]
        return float(np.sqrt((e[..., 2] ** 2 + e[..., 3] ** 2).mean()))

    filas = []
    for h in D.EVAL_H if hasattr(D, "EVAL_H") else (0, 3, 6, 9, 12, 15, 18, 21):
        sel = h46 == h
        f = {"UTC": f"{h:02d}", "Lima": f"{(h - 5) % 24:02d}"}
        for cn_, m in clases_rel.items():
            f[f"GFS {cn_[:7]}"] = vec_err(G46, Y46, sel, m)
            f[f"#24 {cn_[:7]}"] = vec_err(P46, Y46, sel, m)
        f["#24 abr/plano"] = f["#24 abrupto"] / f["#24 plano ("]
        f["GFS abr/plano"] = f["GFS abrupto"] / f["GFS plano ("]
        f["n00 plano"] = vec_err(n00, Y46, sel, clases_rel["plano (|Δz| bajo)"]) if h == 0 else np.nan
        f["n00 abrupto"] = vec_err(n00, Y46, sel, clases_rel["abrupto (|Δz| alto)"]) if h == 0 else np.nan
        filas.append(f)
    B = pd.DataFrame(filas)
    print(B.to_string(index=False, float_format=lambda x: f"{x:5.2f}"))
    print("n00 = núcleo lineal del arranque (it. 54), ajustado y usado SOLO a las 00 UTC (en el archivo, las otras horas "
          "son el GFS bilineal: no se muestran).")
    for nom_r in ("R1", "R2", "R3"):
        m = reg == nom_r
        v = [vec_err(P46, Y46, h46 == h, m) for h in (0, 3, 21)]
        g = [vec_err(G46, Y46, h46 == h, m) for h in (0, 3, 21)]
        print(f"  {nom_r}: #24 00 UTC {v[0]:.2f} · 03 UTC {v[1]:.2f} · 21 UTC {v[2]:.2f}   |   GFS {g[0]:.2f} · {g[1]:.2f} · {g[2]:.2f}")

    # ---------------------------------------------------------------- C. viento fuerte
    hdr("C. Viento fuerte: sesgo de la velocidad (modelo − WRF, m/s) por tramo de velocidad del WRF, F2 + F3")
    sw = np.hypot(Y[..., 2], Y[..., 3])
    tramos = [(0, 4), (4, 6), (6, 8), (8, 10), (10, 99)]
    filas = []
    for nom, m in [("R1", reg == "R1"), ("R2", reg == "R2"), ("R3", reg == "R3"), ("Piloto", piloto)]:
        for mod, P in (("GFS", G), ("t3c", M), ("#24", P24_23)):
            sp = np.hypot(P[..., 2], P[..., 3])
            f = {"área": nom, "modelo": mod}
            for a, b in tramos:
                k = (sw >= a) & (sw < b) & m[None]
                f[f"{a}-{b if b < 99 else '+'}"] = float((sp - sw)[k].mean()) if k.any() else np.nan
            filas.append(f)
    print(pd.DataFrame(filas).to_string(index=False, float_format=lambda x: f"{x:6.2f}"))
    for nom, m in [("R1", reg == "R1"), ("R2", reg == "R2"), ("R3", reg == "R3"), ("Piloto", piloto)]:
        k = m[None] & np.ones_like(sw, bool)
        print(f"  % de celdas·hora con WRF ≥ 8 m/s en {nom}: {100 * (sw[k] >= 8).mean():4.1f} %")

    # ---------------------------------------------------------------- D. dispersión entre semillas
    hdr("D. ¿La dispersión entre las 5 semillas de t3c anticipa el error? (F2 + F3, todas las celdas)")
    S = np.stack([t3[f"oof_P_s{k}"] for k in range(5)])                 # (5, n, 70, 35, 4)
    disp = np.sqrt(S[..., 2].std(0) ** 2 + S[..., 3].std(0) ** 2)      # dispersión vectorial del viento
    err = np.hypot(M[..., 2] - Y[..., 2], M[..., 3] - Y[..., 3])
    qs = np.quantile(disp, [0.2, 0.4, 0.6, 0.8])
    b = np.digitize(disp, qs)
    print("quintil de dispersión | dispersión media | error vectorial RMS del promedio (m/s) | % con error > 3 m/s")
    for k in range(5):
        s = b == k
        print(f"  Q{k + 1}                  | {disp[s].mean():5.2f}            | {np.sqrt((err[s] ** 2).mean()):5.2f}"
              f"                                 | {100 * (err[s] > 3).mean():5.1f}")
    rho = pd.Series(disp.ravel()).rank().corr(pd.Series(err.ravel()).rank())
    print(f"  Spearman(dispersión, error) = {rho:.3f}")
    for nom, m in [("R2", reg == "R2"), ("Piloto", piloto)]:
        e2, d2 = err[:, m].ravel(), disp[:, m].ravel()
        print(f"  {nom}: Spearman = {pd.Series(d2).rank().corr(pd.Series(e2).rank()):.3f}")
    # Lo mismo para el FFWI: dispersión del índice entre semillas frente a su error
    F_s = np.stack([ffwi(S[k, ..., 0], S[k, ..., 1], S[k, ..., 2], S[k, ..., 3]) for k in range(5)])
    F_m, F_w = ffwi(M[..., 0], M[..., 1], M[..., 2], M[..., 3]), ffwi(Y[..., 0], Y[..., 1], Y[..., 2], Y[..., 3])
    dF, eF = F_s.std(0), np.abs(F_m - F_w)
    print(f"  FFWI: Spearman(dispersión, |error|) = {pd.Series(dF.ravel()).rank().corr(pd.Series(eF.ravel()).rank()):.3f}")
    qf = np.quantile(dF, [0.2, 0.4, 0.6, 0.8])
    bf = np.digitize(dF, qf)
    W_c, M_c = clase(F_w), clase(F_m)
    print("  FFWI por quintil de dispersión: |error| medio · acierto de 2 niveles (peligro sí/no) frente al WRF")
    for k in range(5):
        s = bf == k
        print(f"    Q{k + 1}: dispersión {dF[s].mean():5.2f} · |error| {eF[s].mean():5.2f} · "
              f"acierto 2 niveles {100 * ((M_c[s] >= 1) == (W_c[s] >= 1)).mean():5.1f} %")

    # ---------------------------------------------------------------- E. mapeo de cuantiles para el semáforo
    hdr("E. Prueba de producto: mapeo de cuantiles (MC) del viento para el semáforo FFWI · ajuste cruzado F2 ↔ F3")
    fo = {f["nombre"]: f for f in D.folds()}
    en = {f: np.isin(idx, fo[f]["val_eval"]) for f in ("F2", "F3")}
    h = D.hora(ttr[idx])
    QS = np.linspace(0.005, 0.995, 199)

    def ajustar_mc(Pf, Yf, hf, var):
        tabla = {}
        for hh in np.unique(hf):
            for rn in ("R1", "R2", "R3"):
                m = reg == rn
                if var == "viento":
                    p, y = np.hypot(Pf[hf == hh][:, m, 2], Pf[hf == hh][:, m, 3]), np.hypot(Yf[hf == hh][:, m, 2], Yf[hf == hh][:, m, 3])
                else:
                    p, y = Pf[hf == hh][:, m, 0], Yf[hf == hh][:, m, 0]
                tabla[(hh, rn)] = (np.quantile(p, QS), np.quantile(y, QS))
        return tabla

    def aplicar_mc(Pf, hf, tabla, var):
        Q = Pf.copy()
        for (hh, rn), (qp, qy) in tabla.items():
            m = reg == rn
            sel = hf == hh
            if var == "viento":
                u, v = Pf[sel][:, m, 2], Pf[sel][:, m, 3]
                sp = np.hypot(u, v)
                nuevo = np.interp(sp, qp, qy)                  # fuera del rango: se recorta al extremo
                f = np.where(sp > 1e-6, nuevo / np.maximum(sp, 1e-6), 1.0)
                blk = Q[sel]
                blk[:, m, 2], blk[:, m, 3] = u * f, v * f
                Q[sel] = blk
            else:
                blk = Q[sel]
                blk[:, m, 0] = np.clip(np.interp(Pf[sel][:, m, 0], qp, qy), 0, 100)
                Q[sel] = blk
        return Q

    Mc1 = M.copy()
    Mc2 = M.copy()
    for fit, app in (("F2", "F3"), ("F3", "F2")):
        tv = ajustar_mc(M[en[fit]], Y[en[fit]], h[en[fit]], "viento")
        Mc1[en[app]] = aplicar_mc(M[en[app]], h[en[app]], tv, "viento")
        tr = ajustar_mc(M[en[fit]], Y[en[fit]], h[en[fit]], "rh")
        Mc2[en[app]] = aplicar_mc(Mc1[en[app]], h[en[app]], tr, "rh")

    hl = (h - 5) % 24
    quema = np.isin(hl, HORAS_QUEMA_LIMA)

    def met(Pm, m):
        Wc = clase(ffwi(Y[..., 0], Y[..., 1], Y[..., 2], Y[..., 3]))[:, m]
        Mc = clase(ffwi(Pm[..., 0], Pm[..., 1], Pm[..., 2], Pm[..., 3]))[:, m]
        q = np.broadcast_to(quema[:, None], Wc.shape)
        nv, rojo = Wc >= 1, Wc == 2
        return {"peligro det.": 100 * (Mc[nv] >= 1).mean() if nv.any() else np.nan,
                "rojo det.": 100 * (Mc[rojo] == 2).mean() if rojo.any() else np.nan,
                "rojos falsos": 100 * ((Mc == 2) & ~rojo).sum() / max((Mc == 2).sum(), 1),
                "peligro falsos": 100 * ((Mc >= 1) & ~nv).sum() / max((Mc >= 1).sum(), 1),
                "acierto 2niv 10-16h": 100 * ((Mc >= 1) == nv)[q].mean(),
                "RMSE vel.": float(np.sqrt(((np.hypot(Pm[..., 2], Pm[..., 3]) - np.hypot(Y[..., 2], Y[..., 3]))[:, m] ** 2).mean())),
                "RMSE RH": float(np.sqrt(((Pm[..., 0] - Y[..., 0])[:, m] ** 2).mean()))}

    filas = []
    for nom, m in [("Piloto (3 zonas)", piloto), ("Marcará", zonas["Marcará"]), ("Carhuaz", zonas["Carhuaz"]),
                   ("Yungay", zonas["Yungay"]), ("R2", reg == "R2"), ("Dominio", np.ones_like(piloto))]:
        for var, Pm in (("t3c", M), ("t3c + MC viento", Mc1), ("t3c + MC viento y RH", Mc2)):
            filas.append({"área": nom, "variante": var, **met(Pm, m)})
    E = pd.DataFrame(filas)
    print(E.to_string(index=False, float_format=lambda x: f"{x:6.1f}" if abs(x) >= 10 else f"{x:6.2f}"))
    base = E[(E["área"] == "Piloto (3 zonas)") & (E["variante"] == "t3c")].iloc[0]
    for var in ("t3c + MC viento", "t3c + MC viento y RH"):
        c = E[(E["área"] == "Piloto (3 zonas)") & (E["variante"] == var)].iloc[0]
        ok = (c["peligro det."] > base["peligro det."]) and (c["rojo det."] > base["rojo det."]) \
            and (c["acierto 2niv 10-16h"] >= base["acierto 2niv 10-16h"] - 1.0)
        print(f"Regla (zonas piloto) · {var}: peligro {base['peligro det.']:.1f} → {c['peligro det.']:.1f} · "
              f"rojo {base['rojo det.']:.1f} → {c['rojo det.']:.1f} · 2 niveles {base['acierto 2niv 10-16h']:.1f} → "
              f"{c['acierto 2niv 10-16h']:.1f} → {'PASA' if ok else 'NO PASA'}")

    # ---------------------------------------------------------------- F. confianza validada fuera de muestra
    hdr("F. Confianza en vivo por dispersión del FFWI entre semillas · cortes en un fold, medida en el otro (F2 ↔ F3)")
    print("Cortes = terciles de la dispersión del FFWI en las celdas·hora de quema (10–16 h de Lima) del fold de ajuste:")
    print("alta = tercio con menos dispersión · media · baja = tercio con más dispersión. Se mide en el OTRO fold.")
    Wc_all = clase(F_w)
    Mc_all = clase(F_m)
    for nom, m in [("Piloto (3 zonas)", piloto), ("R2", reg == "R2"), ("Huaraz", zonas["Huaraz"]),
                   ("Dominio", np.ones_like(piloto))]:
        acc = {k: [0, 0] for k in ("alta", "media", "baja")}
        for fit, app in (("F2", "F3"), ("F3", "F2")):
            sf = en[fit] & quema
            c1, c2 = np.quantile(dF[sf][:, m], [1 / 3, 2 / 3])
            sa = en[app] & quema
            dd, ok = dF[sa][:, m], ((Mc_all[sa] >= 1) == (Wc_all[sa] >= 1))[:, m]
            for k, s in (("alta", dd < c1), ("media", (dd >= c1) & (dd < c2)), ("baja", dd >= c2)):
                acc[k][0] += int(ok[s].sum())
                acc[k][1] += int(s.sum())
        txt = " · ".join(f"{k} {100 * a / max(n, 1):5.1f} % (n={n})" for k, (a, n) in acc.items())
        print(f"  {nom:18s} acierto de 2 niveles: {txt}")
    print("  Por zona y hora (como lo ve el producto: nivel de zona = percentil 75 de sus celdas; dispersión de zona = mediana):")
    from semaforo import nivel_zona  # noqa: E402
    r_ = {}
    for z in PILOTO:
        rr, cc = caja(d["wrf_lats"], d["wrf_lons"], *ZONAS[z])
        nz_m = np.array(nivel_zona(Mc_all, rr, cc))
        nz_w = np.array(nivel_zona(Wc_all, rr, cc))
        dz = np.median(dF[:, rr][:, :, cc].reshape(len(dF), -1), axis=1)
        r_[z] = (nz_m, nz_w, dz)
    acc = {k: [0, 0] for k in ("alta", "media", "baja")}
    for fit, app in (("F2", "F3"), ("F3", "F2")):
        dfit = np.concatenate([r_[z][2][en[fit] & quema] for z in PILOTO])
        c1, c2 = np.quantile(dfit, [1 / 3, 2 / 3])
        for z in PILOTO:
            nz_m, nz_w, dz = r_[z]
            sa = en[app] & quema
            ok = (nz_m[sa] >= 1) == (nz_w[sa] >= 1)
            dd = dz[sa]
            for k, s in (("alta", dd < c1), ("media", (dd >= c1) & (dd < c2)), ("baja", dd >= c2)):
                acc[k][0] += int(ok[s].sum())
                acc[k][1] += int(s.sum())
    print("   " + " · ".join(f"{k} {100 * a / max(n, 1):5.1f} % (n={n})" for k, (a, n) in acc.items())
          + "  [zona·hora de quema, 3 zonas piloto]")


if __name__ == "__main__":
    main()
