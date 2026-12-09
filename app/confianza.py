"""
Confianza del aviso (docs/producto/acceptance.md A8): cuánto coinciden las 5 semillas del núcleo (rht + vesp) sobre el índice FFWI.
Única fuente de la regla: el producto, la API, las pruebas y experiments/p7_confianza_cortes.py la importan de aquí.

Idea, medida fuera de muestra: si las 5 copias del modelo no coinciden, el promedio se equivoca más
(experiments/logs/a12_aporte_r2_viento.txt, secciones D y F). Usa los mismos pesos de Kaggle y ningún dato externo.

  dispersión de la zona en una lectura = mediana, sobre las celdas de la zona, de la desviación estándar del FFWI
                                         entre las semillas
  lectura  «alta» si la dispersión < corte; si no, «media»     (corte en app/confianza_cortes.json)
  día      «alta» si la mayoría de las lecturas de quema del día (2 de 3) son «alta»; si no, «media».
           (La primera versión pedía las 3: en junio no ocurrió ni una vez, n = 0; ver p7_confianza_cortes.txt.)

El acierto que acompaña a cada clase es histórico (junio de 2024, contra el WRF) y se rotula así; no es una
probabilidad del pronóstico de mañana (criterio E7). Los cortes los escribe experiments/p7_confianza_cortes.py.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

try:
    from semaforo import ffwi
except ImportError:  # importado como paquete (app.confianza)
    from app.semaforo import ffwi

CORTES = Path(__file__).resolve().parent / "confianza_cortes.json"
ALTA, MEDIA = "alta", "media"


def dispersion_ffwi(Ps: np.ndarray) -> np.ndarray:
    """Ps (S, n, 70, 35, 4) en unidades físicas -> (n, 70, 35): desviación estándar del FFWI entre semillas."""
    F = ffwi(Ps[..., 0], Ps[..., 1], Ps[..., 2], Ps[..., 3])
    return F.std(axis=0)


def dispersion_zona(Dsp: np.ndarray, filas, columnas) -> np.ndarray:
    """Dsp (n, 70, 35) -> (n,): mediana de la dispersión en las celdas de la zona."""
    sub = Dsp[:, filas][:, :, columnas]
    return np.median(sub.reshape(sub.shape[0], -1), axis=1)


def clase_lectura(dispersion, corte: float):
    """«alta» si la dispersión es menor que el corte; si no, «media». Acepta un número o un arreglo."""
    d = np.asarray(dispersion, dtype=float)
    out = np.where(d < corte, ALTA, MEDIA)
    return str(out) if out.ndim == 0 else out


def clase_dia(clases_lecturas) -> str:
    """«alta» si hay lecturas y más de la mitad son «alta» (2 de 3 en la ventana de quema)."""
    clases_lecturas = list(clases_lecturas)
    n_alta = sum(c == ALTA for c in clases_lecturas)
    return ALTA if clases_lecturas and 2 * n_alta > len(clases_lecturas) else MEDIA


def cargar_cortes(ruta: Path = CORTES) -> dict:
    if not ruta.exists():
        raise FileNotFoundError(f"Falta {ruta}: correr python experiments/p7_confianza_cortes.py")
    return json.loads(ruta.read_text(encoding="utf-8"))
