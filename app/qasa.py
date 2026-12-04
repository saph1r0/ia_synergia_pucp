"""Consulta escolar sobre mapas horarios RH,T,U,V; primer paso del producto."""
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

PERU = timezone(timedelta(hours=-5))
ROOT = Path(__file__).resolve().parents[1]


def hora_local(value):
    return datetime.strptime(str(value), "%Y%m%d%H").replace(tzinfo=timezone.utc).astimezone(PERU)


def consultar(Y, times, static, *, nombre, lat, lon, altura=None, fecha=None,
              radio_km=5.0, fuente="wrf-referencia", modelo_id=None):
    """Resume 06, 07 y 08 h locales. El entorno no representa un camino trazado."""
    if fuente not in ("wrf-referencia", "modelo"):
        raise ValueError("Fuente desconocida")
    if fuente == "modelo" and not modelo_id:
        raise ValueError("Identifica el modelo que generó los mapas con --modelo-id")
    if not nombre.strip():
        raise ValueError("Falta el nombre del punto o escuela")
    lats = np.asarray(static["wrf_lats"], dtype=float)
    lons = np.asarray(static["wrf_lons"], dtype=float)
    dem = np.asarray(static["dem"], dtype=float)
    Y = np.asarray(Y)
    if (lats.ndim != 1 or lons.ndim != 1 or len(lats) < 2 or len(lons) < 2
            or not np.isfinite(lats).all() or not np.isfinite(lons).all()
            or not (np.diff(lats) > 0).all() or not (np.diff(lons) > 0).all()):
        raise ValueError("La grilla debe tener coordenadas crecientes: fila 0 al sur")
    if dem.shape != (len(lats), len(lons)) or not np.isfinite(dem).all():
        raise ValueError("DEM inválido o incompatible con la grilla")
    if Y.shape != (len(times), len(lats), len(lons), 4) or len(times) == 0:
        raise ValueError("Se esperan mapas Y con forma (horas, latitudes, longitudes, 4)")
    if not np.isfinite([lat, lon, radio_km]).all() or radio_km <= 0:
        raise ValueError("Coordenadas y radio deben ser finitos; el radio debe ser positivo")
    if not (lats.min() <= lat <= lats.max() and lons.min() <= lon <= lons.max()):
        raise ValueError("El punto está fuera del dominio del modelo")
    if altura is not None and (not np.isfinite(altura) or not 0 <= altura <= 6000):
        raise ValueError("La altura debe estar entre 0 y 6000 m")
    dates = [hora_local(t) for t in times]
    if len(set(dates)) != len(dates):
        raise ValueError("Hay horas duplicadas")
    if fecha is None:
        candidates = sorted({d.date() for d in dates})
        fecha = next((day.isoformat() for day in candidates
                      if {d.hour for d in dates if d.date() == day} >= {6, 7, 8}), None)
        if fecha is None:
            raise ValueError("No hay una mañana completa de 06 a 08 h locales")
    day = datetime.strptime(fecha, "%Y-%m-%d").date()
    ids = sorted((i for i, d in enumerate(dates) if d.date() == day and d.hour in (6, 7, 8)),
                 key=lambda i: dates[i])
    if len(ids) != 3:
        raise ValueError("Faltan datos: se requieren las 06, 07 y 08 h de la fecha elegida")
    morning = Y[ids]
    if not np.isfinite(morning).all():
        raise ValueError("Los mapas de la mañana contienen NaN o infinitos")
    if ((morning[..., 0] < 0) | (morning[..., 0] > 100)).any():
        raise ValueError("La humedad debe expresarse en porcentaje, entre 0 y 100")
    if ((morning[..., 1] < 150) | (morning[..., 1] > 350)).any():
        raise ValueError("La temperatura debe expresarse en kelvin")
    row = int(np.abs(lats - lat).argmin())
    col = int(np.abs(lons - lon).argmin())
    # Distancia geográfica local suficiente para seleccionar centros de celdas vecinos.
    yy, xx = np.meshgrid(lats, lons, indexing="ij")
    distance = np.hypot((yy - lat) * 111.195,
                        (xx - lon) * 111.195 * np.cos(np.radians(lat)))
    nearby = distance <= radio_km
    nearby[row, col] = True
    correction = 0.0 if altura is None else -0.0042 * (altura - float(dem[row, col]))
    hours = []
    for i in ids:
        grid = Y[i]
        hours.append({
            "hora_local": dates[i].isoformat(),
            "temperatura_celda_c": round(float(grid[row, col, 1] - 273.15), 2),
            "temperatura_escuela_estimada_c": round(float(grid[row, col, 1] - 273.15 + correction), 2),
            "humedad_pct": round(float(grid[row, col, 0]), 1),
            "viento_m_s": round(float(np.hypot(grid[row, col, 2], grid[row, col, 3])), 2),
            "temperatura_min_entorno_c": round(float(grid[..., 1][nearby].min() - 273.15), 2),
            "viento_max_entorno_m_s": round(float(np.hypot(grid[..., 2], grid[..., 3])[nearby].max()), 2),
        })
    result = {
        "version": 1, "fuente": fuente, "modelo_id": modelo_id,
        "modo": "referencia_historica" if fuente == "wrf-referencia" else "mapas_del_modelo",
        "fecha_local": fecha,
        "escuela": {"nombre": nombre, "lat": lat, "lon": lon, "altura_m": altura},
        "celda": {"fila": row, "columna": col, "lat": float(lats[row]),
                  "lon": float(lons[col]), "altura_m": float(dem[row, col]),
                  "distancia_al_punto_km": round(float(distance[row, col]), 2)},
        "ajuste_altura_c": round(correction, 2),
        "radio_entorno_km": radio_km, "celdas_entorno": int(nearby.sum()),
        "horas": hours,
        "decision_horario": {"estado": "pendiente_calibracion", "retraso_minutos": None},
        "confianza": "sin_calibrar",
        "limitaciones": [
            "WRF es una referencia simulada, no una observación de la escuela.",
            "El entorno resume centros de celdas; no identifica el trayecto de los alumnos.",
            "El ajuste de altura de 4.2 K/km es una hipótesis del plan pendiente de validación local.",
            "No se ha calibrado una recomendación de horario ni una probabilidad de helada.",
        ],
    }
    result["mensaje"] = mensaje(result)
    return result


def mensaje(result):
    hours = result["horas"]
    cold = min(hours, key=lambda h: h["temperatura_escuela_estimada_c"])
    label = ("REFERENCIA HISTÓRICA WRF · no es pronóstico actual" if result["fuente"] == "wrf-referencia"
             else f"MAPAS DEL MODELO {result['modelo_id']} · revisar fecha de validez")
    location = "de la celda de la escuela" if result["escuela"]["altura_m"] is None else "estimada en el punto"
    return (f"{label}\n{result['escuela']['nombre']} · {result['fecha_local']} · hora de Perú\n"
            f"Entre las 06:00 y las 08:00, la temperatura mínima {location} es "
            f"{cold['temperatura_escuela_estimada_c']:.1f} °C, a las {cold['hora_local'][11:16]}. "
            f"En las celdas del entorno: mínima de "
            f"{min(h['temperatura_min_entorno_c'] for h in hours):.1f} °C y viento máximo de "
            f"{max(h['viento_max_entorno_m_s'] for h in hours):.1f} m/s.\n"
            "Recomendación de horario pendiente de calibración. Confianza sin calibrar.")


def main():
    parser = argparse.ArgumentParser(description="Qasa: consulta de frío para una escuela o punto")
    parser.add_argument("--mapas", type=Path, required=True, help="NPZ con Y y times; orden RH,T,U,V")
    parser.add_argument("--static", type=Path, default=ROOT / "data/static.npz")
    parser.add_argument("--fuente", required=True, choices=["wrf-referencia", "modelo"])
    parser.add_argument("--modelo-id")
    parser.add_argument("--nombre", required=True)
    parser.add_argument("--lat", required=True, type=float)
    parser.add_argument("--lon", required=True, type=float)
    parser.add_argument("--altura", type=float)
    parser.add_argument("--fecha", help="Fecha local YYYY-MM-DD; por defecto primera mañana completa")
    parser.add_argument("--radio-km", type=float, default=5.0)
    parser.add_argument("--salida", type=Path, default=ROOT / "app/salidas/consulta_escolar.json")
    args = parser.parse_args()
    try:
        with np.load(args.mapas, allow_pickle=False) as maps, np.load(args.static, allow_pickle=False) as static:
            result = consultar(maps["Y"], maps["times"], static, nombre=args.nombre,
                               lat=args.lat, lon=args.lon, altura=args.altura, fecha=args.fecha,
                               radio_km=args.radio_km, fuente=args.fuente, modelo_id=args.modelo_id)
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(result["mensaje"])
        print(f"\nDetalle guardado en {args.salida}")
    except (ValueError, KeyError, OSError) as error:
        parser.exit(2, f"No se pudo generar la consulta: {error}\n")


if __name__ == "__main__":
    main()
