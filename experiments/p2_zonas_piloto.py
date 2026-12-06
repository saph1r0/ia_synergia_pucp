"""
P2 · ¿Aporta el modelo en las zonas piloto (Carhuaz, Yungay) y no solo en el dominio entero?
============================================================================================
Producto · Equipo SynergIA. Solo lectura: usa train.npz/test.npz/static.npz oficiales y las predicciones
ya guardadas del miembro t3c (experiments/oof/f_t3c.npz). No entrena nada.

1) Junio 2024 (OOF, hay WRF de referencia): por zona y por banda de altura, cuánto detectan el GFS y el
   modelo las horas de peligro del WRF (semáforo FFWI: verde < 20, ámbar 20–40, rojo >= 40; umbrales
   ilustrativos) y cuánto coincide el semáforo en las horas de quema (10, 13, 16 h de Lima).
2) Exporta prototipo/datos/semaforo.json (y una copia semaforo.js para abrir sin servidor):
   - "junio": por zona y hora, nivel del WRF, del GFS y del modelo (validación, con verdad).
   - "temporada": julio–agosto 2024 (test), nivel del GFS y del modelo. SIN WRF: no se puede medir acierto.
   - mapas de 70×35 a las 13 h de Lima (GFS frente al modelo) para la cortina.
   - valores del modelo por zona (mediana de celdas): RH %, T °C y viento km/h, para «¿Por qué?».

Nota: p1_decision_quema.py apunta a oof/c_t3c.npz; el archivo existente es oof/f_t3c.npz.
Las cajas de zona son ±0.06° (~13 km) alrededor de coordenadas aproximadas del pueblo [POR VERIFICAR].
Uso:  python experiments/p2_zonas_piloto.py | tee experiments/logs/p2_zonas_piloto.txt
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from p1_decision_quema import clase, ffwi  # noqa: E402

OOF = os.path.join(AQUI, "oof", "f_t3c.npz")
STATIC = os.path.join(AQUI, "..", "data", "static.npz")
SALIDA = os.path.join(AQUI, "..", "prototipo", "datos", "semaforo.json")

# Coordenadas aproximadas (lat, lon) de cada pueblo [POR VERIFICAR]
ZONAS = {
    "Marcará": (-9.32, -77.60),
    "Carhuaz": (-9.28, -77.65),
    "Yungay": (-9.14, -77.75),
    "Huaraz": (-9.53, -77.53),
}
RADIO = 0.06
HORAS_QUEMA = (10, 13, 16)  # hora de Lima evaluada dentro de 10–16 h


def semaforo(A):
    return clase(ffwi(A[..., 0], A[..., 1], A[..., 2], A[..., 3]))


def caja(lats, lons, lat, lon):
    return np.where(abs(lats - lat) <= RADIO)[0], np.where(abs(lons - lon) <= RADIO)[0]


def metricas(W, G, M, quema):
    rojo, nv = W == 2, W >= 1
    q = np.broadcast_to(quema[:, None, None], W.shape)
    return {
        "wrf_rojo_pct": float(rojo.mean() * 100),
        "wrf_peligro_pct": float(nv.mean() * 100),
        "peligro_detectado_gfs": float((G[nv] >= 1).mean() * 100) if nv.any() else None,
        "peligro_detectado_modelo": float((M[nv] >= 1).mean() * 100) if nv.any() else None,
        "rojo_detectado_gfs": float((G[rojo] == 2).mean() * 100) if rojo.any() else None,
        "rojo_detectado_modelo": float((M[rojo] == 2).mean() * 100) if rojo.any() else None,
        "rojos_falsos_modelo": float(((M == 2) & ~rojo).sum() / max((M == 2).sum(), 1) * 100),
        "acierto_quema_gfs": float((G == W)[q].mean() * 100),
        "acierto_quema_modelo": float((M == W)[q].mean() * 100),
        # 2 niveles (peligro sí/no) en horas de quema: lo que ve el agricultor
        "acierto2_quema_gfs": float(((G >= 1) == nv)[q].mean() * 100),
        "acierto2_quema_modelo": float(((M >= 1) == nv)[q].mean() * 100),
    }


def fmt(x):
    return "  —  " if x is None else f"{x:5.1f}"


def nivel_zona(C, r, c):
    """Nivel de la zona por hora = el más alto de sus celdas en la mediana? Usamos el percentil 75
    de las celdas (un nivel 'representativo' sin dejar que una sola celda domine)."""
    sub = C[:, r][:, :, c].reshape(C.shape[0], -1)
    return np.percentile(sub, 75, axis=1, method="lower").astype(int).tolist()


def main():
    d = D.cargar()
    z = np.load(OOF)
    s = np.load(STATIC)
    lats, lons, dem = s["wrf_lats"], s["wrf_lons"], s["dem"]

    # ---------- 1) Junio 2024: OOF con WRF ----------
    idx = z["oof_idx"]
    t_jun = d["ttr"][idx]
    W = semaforo(d["Ytr"][idx])
    G = semaforo(D.gfs_interp(d["Xtr"])[idx])
    M = semaforo(z["oof_P"])
    hl = (D.hora(t_jun) - 5) % 24
    quema = np.isin(hl, HORAS_QUEMA)

    print(f"Junio 2024 (OOF t3c) · {W.shape[0]} horas × {W.shape[1] * W.shape[2]} celdas")
    print("Columnas: % de horas de PELIGRO (ámbar+rojo) del WRF detectadas · % de ROJOS detectados · "
          "semáforo 3 colores = WRF en 10–16 h · semáforo 2 niveles = WRF en 10–16 h")
    cab = f"{'zona':16s} {'celdas':>7s} {'altura m':>11s} | {'peligro GFS→mod':>16s} | {'rojo GFS→mod':>14s} {'falsos':>6s} | {'3col GFS→mod':>13s} | {'2niv GFS→mod':>13s}"
    print(cab)
    print("-" * len(cab))
    res = {}
    zonas = dict(ZONAS)
    zonas["Todo el dominio"] = None
    for n, v in zonas.items():
        if v:
            r, c = caja(lats, lons, *v)
        else:
            r, c = np.arange(len(lats)), np.arange(len(lons))
        sub = lambda A: A[:, r][:, :, c]  # noqa: E731
        m = metricas(sub(W), sub(G), sub(M), quema)
        dz = dem[np.ix_(r, c)]
        m.update(celdas=int(len(r) * len(c)), altura_min=float(dz.min()), altura_max=float(dz.max()))
        res[n] = m
        print(f"{n:16s} {m['celdas']:7d} {dz.min():5.0f}-{dz.max():5.0f} | "
              f"{fmt(m['peligro_detectado_gfs'])} → {fmt(m['peligro_detectado_modelo'])} | "
              f"{fmt(m['rojo_detectado_gfs'])} → {fmt(m['rojo_detectado_modelo'])} {m['rojos_falsos_modelo']:5.0f}% | "
              f"{m['acierto_quema_gfs']:5.1f} → {m['acierto_quema_modelo']:5.1f} | "
              f"{m['acierto2_quema_gfs']:5.1f} → {m['acierto2_quema_modelo']:5.1f}")

    print("\nPor banda de altura (todo el dominio):")
    tot_rojo = (W == 2).sum()
    for a, b in [(0, 1500), (1500, 2500), (2500, 3500), (3500, 4500), (4500, 6000)]:
        mk = (dem >= a) & (dem < b)
        mm = np.broadcast_to(mk, W.shape)
        rojo, nv = (W == 2) & mm, (W >= 1) & mm
        print(f"  {a:4d}-{b:4d} m: {mk.sum():4d} celdas · WRF rojo {rojo.sum() / mm.sum() * 100:4.1f}% "
              f"({rojo.sum() / tot_rojo * 100:3.0f}% de todos los rojos) · rojos detectados modelo "
              f"{(M[rojo] == 2).mean() * 100:4.1f}% · peligro detectado GFS {(G[nv] >= 1).mean() * 100:3.0f}% "
              f"→ modelo {(M[nv] >= 1).mean() * 100:3.0f}%")

    # ---------- 2) Exportar datos para el prototipo ----------
    tidx = z["test_idx"]
    t_tem = d["tte"][tidx] if "tte" in d else None
    if t_tem is None:
        raise SystemExit("No se encontró d['tte'] (tiempos de test) en datos.cargar()")
    Gt = semaforo(D.gfs_interp(d["Xte"])[tidx])
    Pt = z["test_P"]
    Mt = semaforo(Pt)

    def serie(tiempos, capas, r, c):
        return {
            "t_utc": [str(x) for x in tiempos],
            **{k: nivel_zona(C, r, c) for k, C in capas.items()},
        }

    out = {
        "_nota": ("Generado por experiments/p2_zonas_piloto.py. Niveles 0 verde, 1 ámbar, 2 rojo (FFWI, umbrales "
                  "ilustrativos). Modelo = miembro t3c (no la mezcla #24). 'junio' tiene WRF (validación). "
                  "'temporada' (jul–ago 2024) NO tiene WRF: no es medible su acierto. Nivel de zona = percentil 75 "
                  "de sus celdas. Coordenadas de zona aproximadas [POR VERIFICAR]."),
        "metricas_junio": res,
        "zonas": {},
        "mapa_13h": {"lats": lats.round(4).tolist(), "lons": lons.round(4).tolist(), "dias": {}},
    }
    for n, v in ZONAS.items():
        r, c = caja(lats, lons, *v)
        out["zonas"][n] = {
            "lat": v[0], "lon": v[1],
            "junio": serie(t_jun, {"wrf": W, "gfs": G, "modelo": M}, r, c),
            "temporada": serie(t_tem, {"gfs": Gt, "modelo": Mt}, r, c),
        }
        # Valores del modelo (mediana de las celdas de la zona) para «¿Por qué?»
        sub = Pt[:, r][:, :, c].reshape(Pt.shape[0], -1, 4)
        med = np.median(sub, axis=1)
        out["zonas"][n]["temporada"]["rh"] = np.round(med[:, 0], 0).tolist()
        out["zonas"][n]["temporada"]["t_c"] = np.round(med[:, 1] - 273.15, 1).tolist()
        out["zonas"][n]["temporada"]["viento_kmh"] = np.round(np.median(np.hypot(sub[..., 2], sub[..., 3]), axis=1) * 3.6, 0).tolist()
    # Mapas a las 13 h de Lima (18 UTC) de la temporada: GFS frente al modelo (fila 0 = sur)
    for i, t in enumerate(t_tem):
        if str(t).endswith("18"):
            out["mapa_13h"]["dias"][str(t)[:8]] = {"gfs": Gt[i].tolist(), "modelo": Mt[i].tolist()}

    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    with open(SALIDA[:-5] + ".js", "w", encoding="utf-8") as f:  # para abrir el prototipo sin servidor
        f.write("window.SEMAFORO=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print(f"\nExportado {os.path.relpath(SALIDA, os.path.join(AQUI, '..'))} · "
          f"{len(out['mapa_13h']['dias'])} mapas de temporada · {os.path.getsize(SALIDA) / 1e6:.2f} MB")

    # Resumen de la temporada (sin verdad): cuántas horas de quema marca cada uno como peligro por zona
    print("\nTemporada jul–ago 2024 (test, SIN WRF): % de horas de quema (10–16 h) en peligro (nivel de zona ≥ ámbar)")
    hq = np.isin((D.hora(t_tem) - 5) % 24, HORAS_QUEMA)
    for n in ZONAS:
        zt = out["zonas"][n]["temporada"]
        g = np.array(zt["gfs"])[hq]
        m = np.array(zt["modelo"])[hq]
        print(f"  {n:10s} GFS {(g >= 1).mean() * 100:5.1f}% · modelo {(m >= 1).mean() * 100:5.1f}% "
              f"(rojo: GFS {(g == 2).mean() * 100:4.1f}% · modelo {(m == 2).mean() * 100:4.1f}%)")


if __name__ == "__main__":
    main()
