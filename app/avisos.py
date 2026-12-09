"""
Servicio de avisos: lo que el producto hace con un aviso del día, sin saber nada de HTTP.
La API (app/api.py) solo traduce estas excepciones a códigos HTTP.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from app import almacen, reglas
from app.reglas import RechazoAprobacion  # noqa: F401  (re-exportada para quien capture errores de aprobación)

RAIZ = Path(__file__).resolve().parent.parent
SALIDAS = RAIZ / "app" / "salidas"
LECTURAS_LIMA = (7, 10, 13, 16, 19)  # horas UTC múltiplo de 3 = horas evaluadas del modelo


class FechaInvalida(ValueError):
    pass


class SinAviso(LookupError):
    pass


def _fecha_valida(fecha: str) -> str:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        raise FechaInvalida("fecha debe ser YYYY-MM-DD")
    return fecha


def cargar_aviso(fecha: str) -> dict:
    ruta = SALIDAS / f"aviso_{_fecha_valida(fecha)}.json"
    if not ruta.exists():
        raise SinAviso(f"No hay aviso generado para {fecha}. Ejecutar: python app/producto.py --fecha {fecha}")
    return json.loads(ruta.read_text(encoding="utf-8"))


def fechas_disponibles() -> list[str]:
    return sorted(p.stem[6:] for p in SALIDAS.glob("aviso_*.json"))


def _lecturas(a: dict, zona: str) -> list[dict]:
    """Lecturas de la zona en 7, 10, 13, 16 y 19 h de Lima, tal como salen del modelo."""
    filas = []
    for f in a["zonas"][zona]:
        if not f["hora_lima"].startswith(a["fecha_lima"]):
            continue
        if int(f["hora_lima"][11:13]) in LECTURAS_LIMA:
            filas.append({"hora": f["hora_lima"][11:16], "nivel": f["nivel"], "rh": f["rh_mediana"],
                          "t_c": f["t_c_mediana"], "viento_kmh": f["viento_kmh_mediana"],
                          "confianza": f.get("confianza")})
    return filas


def resumen_aviso(a: dict) -> dict:
    """Lo que la interfaz necesita de un aviso del día. La confianza (A8) va con su acierto histórico, rotulado como
    histórico (E7); los avisos generados antes de A8 no la traen y salen con None."""
    return {
        "fecha_lima": a["fecha_lima"], "fuente": a["fuente"], "modelo": a["modelo"],
        "fuera_de_temporada": a["fuera_de_temporada"], "latencia_s": a["latencia_s"],
        "distritos": {z: {"texto": v["texto"], "horas_señal": v["horas_señal"], "confianza": v.get("confianza"),
                          "lecturas": _lecturas(a, z)}
                      for z, v in a["aviso"].items()},
        "confianza_historica": a.get("confianza"),
        "pendientes": a["avisos_pendientes"],
    }


def aprobar(fecha: str, distritos: list[str], texto: str, operador_id: str | None,
            canales: list[str] | None = None, sms: str | None = None, perifoneo: str | None = None) -> dict:
    """Aprueba (en modo simulado) un aviso del día. Lanza SinAviso o RechazoAprobacion.
    canales, sms y perifoneo son opcionales: prototipo/ solo manda el texto; el front en React manda la firma completa."""
    a = cargar_aviso(fecha)
    reglas.validar_aprobacion(a["aviso"], distritos, texto, {"SMS": sms or "", "guion de perifoneo": perifoneo or ""})
    return almacen.guardar_aprobacion(fecha, distritos, texto, f"app/salidas/aviso_{fecha}.json", operador_id,
                                      canales=canales or [], sms=sms or None, perifoneo=perifoneo or None)


def historial() -> list[dict]:
    return almacen.historial()
