"""
P7 · Contraste con el paper base del reto (Carhuancho et al. 2025, AI in Geosciences 6:100143)
=============================================================================================
Producto · Equipo SynergIA. Solo lectura: usa train.npz/static.npz oficiales y las predicciones fuera de
fold de junio de 2024 del miembro t3c (experiments/oof/c_t3c.npz, 3 semillas, folds F2 y F3). No entrena nada.

Exporta prototipo/datos/paper.js (window.PAPER) para «Mapa vivo» y la portada del prototipo:
  1) Mapas como las figs. 8–11 del paper: GFS interpolado · modelo · WRF, para RH, T, U y V, en 3 días de
     junio elegidos con una regla fija (típico, ventoso, difícil), a las 13 h y 16 h de Lima.
  2) Error (RMSE) por hora del día y por banda de altura: GFS interpolado frente al modelo.
  3) Distribución de la rapidez del viento (GFS, modelo, WRF) y sesgo con viento fuerte (fig. 7 del paper).
  4) Perfil del relieve A→B como la fig. 1 del paper, con el «relieve que ve el GFS» (media de la celda de 27 km).
  5) Cifras citadas del paper (Tabla 8) separadas de las nuestras.

Notas:
  - prototipo/datos/semaforo.json se generó con oof/f_t3c.npz, que no está en esta copia; c_t3c es la misma
    receta (Marcará, peligro detectado: 65.5 % frente a 65.4 %).
  - Los extremos A y B del perfil se leyeron a ojo de la fig. 1 del paper [SUPUESTO].
  - No se comparan cifras con la Tabla 7 del paper: el reto usa los datos reprocesados.
Uso:  .venv/bin/python experiments/p7_contraste_paper.py | tee experiments/logs/p7_contraste_paper.txt
"""
import glob
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, "..")
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

OOF = os.path.join(AQUI, "oof", "c_t3c.npz")
SALIDA = os.path.join(RAIZ, "prototipo", "datos", "paper.js")
VARS = ["RH", "T", "U", "V"]
HORAS_MAPA = {18: 13, 21: 16}               # hora UTC -> hora de Lima de los mapas
BANDAS = [(0, 1500), (1500, 2500), (2500, 3500), (3500, 4500), (4500, 7000)]
A_PERFIL, B_PERFIL = (-10.10, -78.00), (-8.50, -77.20)   # (lat, lon) leídos de la fig. 1 [SUPUESTO]
R_LIMITES_KM = (56, 149)                    # cambios R1→R2 y R2→R3 en el eje de la fig. 1 (de 205 km) [SUPUESTO]
PUEBLOS = {"Marcará": (-9.32, -77.60), "Carhuaz": (-9.28, -77.65)}   # coordenadas aproximadas [POR VERIFICAR]


def rmse(a, b, eje=None):
    return np.sqrt(np.mean((a - b) ** 2, axis=eje))


def rmse4(P, Y):
    return {v: round(float(rmse(P[..., i], Y[..., i])), 3) for i, v in enumerate(VARS)}


def km_entre(lat1, lon1, lat2, lon2):
    r = np.pi / 180
    a = np.sin((lat2 - lat1) * r / 2) ** 2 + np.cos(lat1 * r) * np.cos(lat2 * r) * np.sin((lon2 - lon1) * r / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(a))


def bilineal(Z, lats, lons, lat, lon):
    """Valor de Z (fila 0 = sur, lats y lons ascendentes) en (lat, lon)."""
    i = np.clip(np.searchsorted(lats, lat) - 1, 0, len(lats) - 2)
    j = np.clip(np.searchsorted(lons, lon) - 1, 0, len(lons) - 2)
    fy = np.clip((lat - lats[i]) / (lats[i + 1] - lats[i]), 0, 1)
    fx = np.clip((lon - lons[j]) / (lons[j + 1] - lons[j]), 0, 1)
    return ((1 - fy) * (1 - fx) * Z[i, j] + (1 - fy) * fx * Z[i, j + 1]
            + fy * (1 - fx) * Z[i + 1, j] + fy * fx * Z[i + 1, j + 1])


def cercano(Z, lats, lons, lat, lon):
    return Z[np.abs(lats - lat).argmin(), np.abs(lons - lon).argmin()]


def campo(A, v):
    """Capa (70,35) redondeada para exportar: RH entero, T en °C con 1 decimal, U y V con 1 decimal."""
    if v == "RH":
        return np.round(A).astype(int).tolist()
    if v == "T":
        return np.round(A - 273.15, 1).tolist()
    return np.round(A, 1).tolist()


def main():
    d = D.cargar()
    z = np.load(OOF)
    idx = z["oof_idx"]
    t = d["ttr"][idx]
    Y = d["Ytr"][idx]
    G = D.gfs_interp(d["Xtr"])[idx]
    P = z["oof_P"]
    lats, lons, dem = d["wrf_lats"], d["wrf_lons"], d["dem"]
    hu = D.hora(t)
    dia = np.array([str(x)[:8] for x in t])
    c = np.array([25.360, 2.0652, 2.6776, 2.0876])          # constantes de la métrica oficial
    print(f"Junio 2024 · OOF t3c ({os.path.relpath(OOF, RAIZ)}) · {len(t)} horas evaluadas × {Y.shape[1] * Y.shape[2]} celdas")

    # ---------- Error global ----------
    glob_g, glob_m = rmse4(G, Y), rmse4(P, Y)
    print("RMSE junio (RH %, T K, U m/s, V m/s):")
    print("  GFS interpolado", glob_g)
    print("  modelo t3c     ", glob_m)

    # ---------- 1) Días para los mapas (regla fija a las 18 UTC) ----------
    i18 = np.where(hu == 18)[0]
    vel_wrf = np.array([np.hypot(Y[i, ..., 2], Y[i, ..., 3]).mean() for i in i18])
    perdida = np.array([float((rmse(P[i], Y[i], (0, 1)) / c).mean()) for i in i18])
    # típico = error del modelo más cercano a la mediana · ventoso = mayor viento medio del WRF · difícil = mayor error
    criterios = [("típico", np.argsort(np.abs(perdida - np.median(perdida)))),
                 ("ventoso", np.argsort(-vel_wrf)), ("difícil", np.argsort(-perdida))]
    elegidos, usados = [], set()
    for tipo, cands in criterios:
        k = next(k for k in cands if dia[i18[k]] not in usados)   # sin repetir día
        usados.add(dia[i18[k]])
        elegidos.append((tipo, dia[i18[k]]))
    dias = []
    for tipo, f in elegidos:
        horas = {}
        for h_utc, h_lima in HORAS_MAPA.items():
            w = np.where((dia == f) & (hu == h_utc))[0]
            if not len(w):
                continue
            i = w[0]
            horas[str(h_lima)] = {
                "rmse": {"gfs": rmse4(G[i], Y[i]), "modelo": rmse4(P[i], Y[i])},
                "campos": {v: {"gfs": campo(G[i, ..., k], v), "modelo": campo(P[i, ..., k], v),
                               "wrf": campo(Y[i, ..., k], v)} for k, v in enumerate(VARS)},
            }
        dias.append({"fecha": f, "tipo": tipo, "horas": horas})
        r13 = horas.get("13", {}).get("rmse", {})
        print(f"Día {tipo:8s} {f}: 13 h RMSE GFS {r13.get('gfs')} · modelo {r13.get('modelo')}")

    # ---------- 2) Error por hora de Lima y por banda de altura ----------
    horas_utc = sorted(set(hu.tolist()), key=lambda h: (h - 5) % 24)
    por_hora = {"hora_lima": [(h - 5) % 24 for h in horas_utc], "hora_utc": horas_utc,
                "gfs": {v: [] for v in VARS}, "modelo": {v: [] for v in VARS}}
    for h in horas_utc:
        m = hu == h
        for k, v in enumerate(VARS):
            por_hora["gfs"][v].append(round(float(rmse(G[m, ..., k], Y[m, ..., k])), 3))
            por_hora["modelo"][v].append(round(float(rmse(P[m, ..., k], Y[m, ..., k])), 3))
    print("\nRMSE por hora de Lima (modelo · GFS):")
    for j, hl in enumerate(por_hora["hora_lima"]):
        print(f"  {hl:2d} h  " + "  ".join(f"{v} {por_hora['modelo'][v][j]:5.2f}·{por_hora['gfs'][v][j]:5.2f}" for v in VARS))

    por_altura = {"bandas": [list(b) for b in BANDAS], "celdas": [], "gfs": {v: [] for v in VARS},
                  "modelo": {v: [] for v in VARS}}
    print("\nRMSE por banda de altura (modelo · GFS):")
    for a, b in BANDAS:
        mk = (dem >= a) & (dem < b)
        por_altura["celdas"].append(int(mk.sum()))
        for k, v in enumerate(VARS):
            por_altura["gfs"][v].append(round(float(rmse(G[:, mk, k], Y[:, mk, k])), 3))
            por_altura["modelo"][v].append(round(float(rmse(P[:, mk, k], Y[:, mk, k])), 3))
        print(f"  {a:4d}-{b:4d} m ({mk.sum():4d} celdas)  " + "  ".join(
            f"{v} {por_altura['modelo'][v][-1]:5.2f}·{por_altura['gfs'][v][-1]:5.2f}" for v in VARS))

    # ---------- 3) Rapidez del viento ----------
    sg, sm, sw = (np.hypot(A[..., 2], A[..., 3]).ravel() for A in (G, P, Y))
    bordes = list(range(0, 13)) + [99]
    hist = {n: (np.histogram(s, bordes)[0] / s.size * 100).round(2).tolist() for n, s in
            (("gfs", sg), ("modelo", sm), ("wrf", sw))}
    tramos = [(0, 4), (4, 6), (6, 8), (8, 10), (10, 99)]
    sesgo = {"tramos_wrf": [list(x) for x in tramos], "gfs": [], "modelo": [], "pct_horas": []}
    for a, b in tramos:
        m = (sw >= a) & (sw < b)
        sesgo["gfs"].append(round(float((sg[m] - sw[m]).mean()), 2))
        sesgo["modelo"].append(round(float((sm[m] - sw[m]).mean()), 2))
        sesgo["pct_horas"].append(round(float(m.mean() * 100), 2))
    viento = {"bordes_ms": bordes[:-1], "hist_pct": hist, "sesgo": sesgo,
              "media": {n: round(float(s.mean()), 2) for n, s in (("gfs", sg), ("modelo", sm), ("wrf", sw))},
              "p99": {n: round(float(np.percentile(s, 99)), 2) for n, s in (("gfs", sg), ("modelo", sm), ("wrf", sw))}}
    print(f"\nRapidez del viento (m/s): media {viento['media']} · p99 {viento['p99']}")
    print("Sesgo (predicho − WRF) por tramo de viento del WRF:", sesgo)

    # ---------- 4) Perfil A→B ----------
    desc, nombres = D.descriptores_dem()
    dem_gfs = dem - desc[..., nombres.index("desnivel_subcelda")]
    n = 160
    la = np.linspace(A_PERFIL[0], B_PERFIL[0], n)
    lo = np.linspace(A_PERFIL[1], B_PERFIL[1], n)
    dentro = (la >= lats.min()) & (la <= lats.max()) & (lo >= lons.min()) & (lo <= lons.max())
    km = km_entre(A_PERFIL[0], A_PERFIL[1], la, lo)
    largo = float(km[-1])
    perfil = {
        "A": list(A_PERFIL), "B": list(B_PERFIL), "largo_km": round(largo, 1),
        "km": np.round(km[dentro], 1).tolist(),
        "dem": [round(float(bilineal(dem, lats, lons, a, b))) for a, b in zip(la[dentro], lo[dentro])],
        "dem_gfs": [round(float(cercano(dem_gfs, lats, lons, a, b))) for a, b in zip(la[dentro], lo[dentro])],
        "regiones_km": [round(x * largo / 205, 1) for x in R_LIMITES_KM],
        "pueblos": [],
    }
    for nom, (pla, plo) in PUEBLOS.items():
        dist = km_entre(pla, plo, la, lo)
        j = int(dist.argmin())
        perfil["pueblos"].append({"nombre": nom, "km": round(float(km[j]), 1), "fuera_km": round(float(dist[j]), 1),
                                  "altura": round(float(bilineal(dem, lats, lons, pla, plo)))})
    print(f"\nPerfil A→B: {largo:.0f} km (fig. 1 del paper: 205 km) · {sum(dentro)} puntos dentro del dominio")
    for p in perfil["pueblos"]:
        print(f"  {p['nombre']}: km {p['km']} del corte, a {p['fuera_km']} km de la línea, {p['altura']} m")
    dz = np.abs(np.array(perfil["dem"]) - np.array(perfil["dem_gfs"]))
    print(f"  Diferencia entre el relieve real (3 km) y el que ve el GFS (27 km) en el corte: media {dz.mean():.0f} m, máx. {dz.max():.0f} m")

    # ---------- 5) Cifras: paper y nuestras ----------
    pesos = sorted(glob.glob(os.path.join(RAIZ, "models", "f_t3c_s?.pt")))
    tam_mb = round(sum(os.path.getsize(p) for p in pesos) / 1e6, 1)
    params = None
    try:
        import torch
        sd = torch.load(pesos[0], map_location="cpu", weights_only=False)
        params = int(sum(v.numel() for v in sd.values() if hasattr(v, "numel")))
    except Exception as e:  # sin torch: queda sin la cifra
        print("  (sin torch para contar parámetros:", type(e).__name__, ")")
    cifras = {
        "paper": {"cita": "Carhuancho, Villanueva, Yarlequé, Principe y Castromonte (2025). Artificial Intelligence in "
                          "Geosciences 6:100143. doi:10.1016/j.aiig.2025.100143",
                  "tabla8": {"ia_mb": 13, "wrf_gb": 2.306, "ia_s_dia": 0.08, "wrf_s_dia": 386,
                             "ia_parametros": 1121752},
                  "regiones": "R1 costa (la mejor), R2 cordillera (la peor, sobre todo en viento), R3 vertiente oriental"},
        "nuestro": {"modelo": "U-Net t3c (miembro de la mezcla #24), 5 semillas",
                    "pesos_mb": tam_mb, "parametros_por_semilla": params,
                    "latencia_cpu_s_72h": 6.33,
                    "latencia_fuente": "rama feat/soph123 · experiments/logs/p3_latencia.txt (Mac de desarrollo, CPU)",
                    "score_cv": {"gfs": [-0.1232, -0.1325], "modelo": [0.4920, 0.4924],
                                 "fuente": "experiments/oof/c_t3c_log.txt (F2, F3)"},
                    "lb_mezcla": 0.52100},
        "hallazgos": [
            {"titulo": "El WRF se reinicia a las 00 UTC", "envios": "#19 a #21", "lb": [0.51506, 0.51706],
             "fuente": "docs/modelo/HISTORIAL_LB.md"},
            {"titulo": "Interpolación aprendida por píxel", "envios": "#22 a #24", "lb": [0.51706, 0.52100],
             "fuente": "docs/modelo/HISTORIAL_LB.md"},
        ],
    }
    print(f"\nPesos t3c: {len(pesos)} archivos, {tam_mb} MB · parámetros por semilla: {params}")

    out = {
        "_nota": ("Generado por experiments/p7_contraste_paper.py. Junio de 2024, predicciones fuera de fold del "
                  "miembro t3c (oof/c_t3c.npz) frente al WRF. GFS = interpolación bilineal del GFS oficial. "
                  "Filas de los mapas: fila 0 = sur. No se comparan cifras con la Tabla 7 del paper (datos reprocesados)."),
        "malla": {"lats": np.round(lats, 4).tolist(), "lons": np.round(lons, 4).tolist()},
        "global": {"gfs": glob_g, "modelo": glob_m, "horas": int(len(t))},
        "dias": dias, "por_hora": por_hora, "por_altura": por_altura, "viento": viento,
        "perfil": perfil, "cifras": cifras,
    }
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write("window.PAPER=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print(f"\nExportado {os.path.relpath(SALIDA, RAIZ)} · {os.path.getsize(SALIDA) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
