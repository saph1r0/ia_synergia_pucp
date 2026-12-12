"""
Plantillas del aviso en quechua de Áncash (8-dic). El aviso siempre dice lo mismo y solo cambian el distrito, el día y
las horas: basta con traducir unas pocas frases fijas una sola vez, y la app las completa.

Reglas (docs/producto/reglas-diseno y la decisión del equipo del 8-dic):
- Nada de traducción automática: cada frase la traduce y la valida un hablante de quechua de Áncash.
- El quechua se muestra solo cuando TODAS las frases están traducidas y hay un nombre de quien las validó.
  Mientras tanto la app dice «pronto»: nunca muestra quechua a medias.
- Los marcadores {zona}, {dia} y {horas} deben quedar en la traducción: la app los completa.
- El castellano es la prioridad: el quechua va debajo y solo si la persona lo pide.

Decisión del 12-dic (Angelo, para la final): mientras no haya hablante, se muestran **palabras clave** traducidas con
Google Translate («claves» en la plantilla) y la municipalidad puede pasar su mensaje a quechua con un botón
(traducir()). Las dos cosas van rotuladas «traducción automática, por validar»: no reemplazan a las frases validadas.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import httpx

RUTA = Path(__file__).resolve().parent / "plantillas" / "runasimi.json"
MARCADOR = re.compile(r"\{(zona|dia|horas)\}")


class TraduccionInvalida(ValueError):
    pass


SIN_CAMBIO = object()   # guardar() sin tocar quién validó
MAX = 400               # caracteres por frase (también lo exige el PUT de app/api.py)


def cargar() -> dict:
    return json.loads(RUTA.read_text(encoding="utf-8"))


def estado(p: dict | None = None) -> dict:
    """La plantilla y si está completa (todas las frases + quien validó)."""
    p = p or cargar()
    faltan = [k for k, f in p["frases"].items() if not (f.get("qu") or "").strip()]
    return {**p, "faltan": faltan, "completo": not faltan and bool((p.get("validado_por") or "").strip())}


def guardar(traducciones: dict[str, str | None], validado_por=SIN_CAMBIO) -> dict:
    """Guarda las frases en quechua. Rechaza claves desconocidas y traducciones que pierden un marcador."""
    p = cargar()
    for k, v in traducciones.items():
        if k not in p["frases"]:
            raise TraduccionInvalida(f"No existe la frase «{k}»")
        v = (v or "").strip() or None
        if v and len(v) > MAX:
            raise TraduccionInvalida(f"La frase «{k}» es demasiado larga ({MAX} caracteres como máximo)")
        if v:
            pedidos = set(MARCADOR.findall(p["frases"][k]["es"]))
            if set(MARCADOR.findall(v)) != pedidos:
                raise TraduccionInvalida(f"La frase «{k}» debe llevar " + ", ".join("{" + m + "}" for m in sorted(pedidos))
                                         + " tal cual: la app los completa")
        p["frases"][k]["qu"] = v
    if validado_por is not SIN_CAMBIO:
        quien = (validado_por or "").strip()
        p["validado_por"] = quien or None
        p["fecha_validacion"] = datetime.now(timezone.utc).date().isoformat() if quien else None
    RUTA.write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return estado(p)


# ---------- Traducción automática (Google Translate), rotulada «por validar» ----------
GOOGLE = "https://translate.googleapis.com/translate_a/single"
MAX_TRADUCIR = 1200
FUENTE_AUTOMATICA = "Google Translate (traducción automática), por validar con hablantes de quechua de Áncash"


class TraduccionFallida(RuntimeError):
    pass


def traducir(texto: str) -> str:
    """Castellano → quechua con el servicio público de Google Translate (sin clave). Conserva los saltos de línea.
    Lanza TraduccionFallida si no hay red o la respuesta no se entiende."""
    texto = (texto or "").strip()
    if not texto:
        return ""
    # «1 y 4 p. m.» confunde a Google («p.m. m.»): se dice con palabras antes de traducir
    texto = re.sub(r"[\u00a0\u202f]", " ", texto)
    texto = re.sub(r"\bp\.\s?m\.", "de la tarde", re.sub(r"\ba\.\s?m\.", "de la mañana", texto))
    try:
        r = httpx.get(GOOGLE, params={"client": "gtx", "sl": "es", "tl": "qu", "dt": "t", "q": texto[:MAX_TRADUCIR]},
                      timeout=15)
        r.raise_for_status()
        return "".join(s[0] for s in r.json()[0] if s and s[0]).strip()
    except (httpx.HTTPError, ValueError, TypeError, IndexError) as e:
        raise TraduccionFallida("No se pudo traducir: sin conexión con Google Translate") from e
