"""
Reglas del producto que el servidor aplica (docs/producto/acceptance.md A2 y A3). Única fuente: la API, el producto
y las pruebas importan de aquí, para que una regla no quede copiada en tres sitios.

  A2  solo se puede avisar un distrito del piloto que tenga señal elevada ese día
  A3  el texto no puede pedir ni permitir quemar
"""
from __future__ import annotations

import re

PILOTO = ("Marcará", "Carhuaz", "Yungay")  # Huaraz es contexto del problema, no piloto (docs/producto/plan.md §3)
PROHIBIDO = re.compile(r"puedes?\s+quemar|puede\s+quemar|quema\s+permitida", re.IGNORECASE)


class RechazoAprobacion(ValueError):
    """Una aprobación incumple A2 o A3. El mensaje va al operador tal cual."""


def texto_prohibido(texto: str) -> bool:
    return bool(PROHIBIDO.search(texto))


def validar_aprobacion(aviso_por_distrito: dict, distritos: list[str], texto: str,
                       otros_textos: dict[str, str] | None = None) -> None:
    """aviso_por_distrito = aviso['aviso'] de un día (distrito -> {'horas_señal': [...]}). Lanza RechazoAprobacion.
    otros_textos: los demás textos que salen con el aviso ({'SMS': ..., 'guion de perifoneo': ...}); A3 vale para todos."""
    if texto_prohibido(texto):
        raise RechazoAprobacion("El texto no puede pedir ni permitir quemar; usar lenguaje de riesgo")
    for nombre, otro in (otros_textos or {}).items():
        if otro and texto_prohibido(otro):
            raise RechazoAprobacion(f"El {nombre} no puede pedir ni permitir quemar; usar lenguaje de riesgo")
    fuera = [d for d in distritos if d not in PILOTO]
    if fuera:
        raise RechazoAprobacion(f"Distritos fuera del piloto: {fuera}")
    sin_senal = [d for d in distritos if not aviso_por_distrito[d]["horas_señal"]]
    if sin_senal:
        raise RechazoAprobacion(f"Sin señal elevada ese día, no se avisa: {sin_senal}")
