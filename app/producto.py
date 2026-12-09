"""
Nina Willay · producto de punta a punta (núcleo, sin interfaz).

    GFS (Open-Meteo)  ->  núcleo rht + vesp (app/nucleo.py)  ->  semáforo FFWI por zona  ->  aviso por horas

Solo entrada: el GFS de Open-Meteo nunca se usa para entrenar. Las zonas y los umbrales vienen del
análisis del equipo; las zonas y los cortes de FFWI viven en app/semaforo.py y las reglas en app/reglas.py. Dos decisiones siguen
abiertas y se marcan en el código y en la salida:
  D1  texto del nivel bajo (predeterminado «Sin señal elevada en estas lecturas»; el plan decía «SIN PELIGRO»)
  D2  umbrales de FFWI 20/40 (ilustrativos; con ellos el modelo marca peligro en casi todas las tardes de jul–ago)

Uso:
    python app/producto.py --fecha 2024-07-15            # día histórico (GFS pasado de Open-Meteo)
    python app/producto.py                               # pronóstico vivo (próximas 48 h)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
APP = RAIZ / "app"
SALIDAS = APP / "salidas"
sys.path.insert(0, str(APP))

import confianza  # noqa: E402
import gfs_forecast as G  # noqa: E402
import nucleo  # noqa: E402
import reglas  # noqa: E402
from semaforo import ZONAS, caja, clase, ffwi, nivel_zona  # noqa: E402

LIMA = timezone(timedelta(hours=-5))
NOMBRES_NIVEL = ["verde", "ambar", "rojo"]
HORAS_QUEMA_LIMA = (10, 13, 16)          # lecturas de Lima de la ventana de quema (p2_zonas_piloto.py)
PILOTO = reglas.PILOTO
D1_TEXTO_BAJO = "Sin señal elevada en estas lecturas"  # D1 (predeterminado del equipo, cambiable): no promete ausencia de peligro (acceptance E4)
MESES_FUERA_TEMPORADA = (12, 1, 2, 3, 4) # dic–abr: el modelo se entrenó con feb–jun (docs/producto/plan.md §4)


def _lima(tutc: str) -> datetime:
    return datetime.strptime(tutc, "%Y%m%d%H").replace(tzinfo=timezone.utc).astimezone(LIMA)


def semaforo_zonas(Y: np.ndarray, tiempos, Dsp: np.ndarray | None = None, corte: float | None = None) -> dict:
    """Y (n,70,35,4) en unidades físicas, fila 0 = sur. Devuelve nivel por zona y hora de Lima.
    Con Dsp (n,70,35), la dispersión del FFWI entre semillas (app/confianza.py), y su corte, agrega la confianza."""
    geo = nucleo.geometria()  # sin data/
    lats, lons = geo["wrf_lats"], geo["wrf_lons"]
    F = ffwi(Y[..., 0], Y[..., 1], Y[..., 2], Y[..., 3])
    C = clase(F)                                                  # (n,70,35) 0/1/2
    horas_lima = [_lima(t) for t in tiempos]
    zonas = {}
    for nombre, (lat, lon) in ((z, ZONAS[z]) for z in PILOTO):
        r, c = caja(lats, lons, lat, lon)
        niveles = nivel_zona(C, r, c)
        dz = None if Dsp is None else confianza.dispersion_zona(Dsp, r, c)
        filas = []
        for i, h in enumerate(horas_lima):
            fila = {
                "hora_utc": tiempos[i],
                "hora_lima": h.strftime("%Y-%m-%d %H:%M"),
                "nivel": NOMBRES_NIVEL[niveles[i]],
                "ffwi_mediana": round(float(np.median(F[i][r][:, c])), 2),
                "rh_mediana": round(float(np.median(Y[i][r][:, c, 0])), 1),
                "t_c_mediana": round(float(np.median(Y[i][r][:, c, 1]) - 273.15), 1),
                "viento_kmh_mediana": round(float(np.median(np.hypot(Y[i][r][:, c, 2], Y[i][r][:, c, 3])) * 3.6), 1),
            }
            if dz is not None:
                fila["dispersion_ffwi"] = round(float(dz[i]), 3)
                fila["confianza"] = confianza.clase_lectura(dz[i], corte)
            filas.append(fila)
        zonas[nombre] = filas
    return zonas


def aviso_del_dia(zonas: dict, fecha_lima: str) -> dict:
    """Por zona de piloto: ¿hay señal elevada (ámbar o rojo) en las lecturas de quema (10, 13, 16 h de Lima)?
    Las lecturas son cada 3 h: el texto nombra las lecturas, no inventa un intervalo continuo (criterio E12)."""
    resultado = {}
    for zona in PILOTO:
        ventana = [f for f in zonas[zona] if f["hora_lima"].startswith(fecha_lima)
                   and _lima(f["hora_utc"]).hour in HORAS_QUEMA_LIMA]
        alertas = [f for f in ventana if f["nivel"] != "verde"]
        horas = [_lima(f["hora_utc"]).hour for f in alertas]
        resultado[zona] = {
            "texto": ("Señal elevada en la lectura de {} h".format(" y ".join(f"{h}" for h in horas))
                      if alertas else D1_TEXTO_BAJO),
            "horas_señal": [f["hora_lima"] for f in alertas],
            "lecturas_evaluadas": [f["hora_lima"] for f in ventana],
        }
        if ventana and all("confianza" in f for f in ventana):   # A8: confianza del día = mayoría de lecturas de quema
            resultado[zona]["confianza"] = confianza.clase_dia(f["confianza"] for f in ventana)
    return resultado


def ejecutar(fecha: str | None, horas_vivo: int = 48) -> dict:
    t0 = time.time()
    if fecha:
        d0 = datetime.strptime(fecha, "%Y-%m-%d")
        ini = (d0 - timedelta(days=1)).strftime("%Y-%m-%d")       # un día antes para tener t-2
        fin = (d0 + timedelta(days=1)).strftime("%Y-%m-%d")
        X, tiempos = G.get_gfs_forecast(start_date=ini, end_date=fin)
        fuente = f"GFS histórico de Open-Meteo, {ini} a {fin}"
    else:
        X, tiempos = G.get_gfs_forecast(forecast_hours=horas_vivo)
        fuente = "GFS en vivo de Open-Meteo (pronóstico)"
    t_gfs = time.time() - t0
    tiempos = np.asarray(tiempos, dtype=str)

    t1 = time.time()
    tiempos_out, Y, Ps = nucleo.predecir(X, tiempos, por_semilla=True)  # sin data/: contexto congelado
    t_nucleo = time.time() - t1

    cortes = confianza.cargar_cortes()
    zonas = semaforo_zonas(Y, tiempos_out, confianza.dispersion_ffwi(Ps), cortes["corte_dispersion_ffwi"])
    dia = fecha or _lima(tiempos[len(tiempos) // 2]).strftime("%Y-%m-%d")
    mes = int(dia[5:7])
    aviso = {
        "fuente": fuente,
        "modelo": "U-Net rht (RH, T) y vesp (U, V), miembros de las submissions finales #44 y #45, 5 semillas",
        "fecha_lima": dia,
        "fuera_de_temporada": mes in MESES_FUERA_TEMPORADA,
        "latencia_s": {"gfs": round(t_gfs, 2), "nucleo": round(t_nucleo, 2), "horas": int(len(tiempos_out))},
        "zonas": zonas,
        "aviso": aviso_del_dia(zonas, dia),
        "confianza": {"regla": "Coincidencia de las 5 semillas sobre el FFWI (app/confianza.py)",
                      "corte_dispersion_ffwi": cortes["corte_dispersion_ffwi"],
                      "acierto_historico_lectura": cortes["acierto_lectura"],
                      "acierto_historico_dia": cortes["acierto_dia"],
                      "medido_en": cortes["medido_en"], "fuente": cortes["fuente"]},
        "avisos_pendientes": ["D1 texto del nivel bajo", "D2 umbrales 20/40 sin calibrar"],
    }
    SALIDAS.mkdir(parents=True, exist_ok=True)
    ruta = SALIDAS / f"aviso_{dia}.json"
    ruta.write_text(json.dumps(aviso, ensure_ascii=False, indent=2), encoding="utf-8")
    aviso["ruta"] = str(ruta)
    return aviso


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fecha", help="YYYY-MM-DD histórico (GFS pasado); sin fecha = pronóstico vivo")
    a = ap.parse_args()
    r = ejecutar(a.fecha)
    print(json.dumps({k: r[k] for k in ("fuente", "fecha_lima", "fuera_de_temporada", "latencia_s", "aviso", "ruta")},
                     ensure_ascii=False, indent=2))
