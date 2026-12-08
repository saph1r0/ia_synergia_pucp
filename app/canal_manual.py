"""WhatsApp y SMS: la app redacta, la oficina envía (plan_integracion_react.md §5, opciones A y B).

El envío automático por WhatsApp o SMS cuesta por mensaje. El servidor arma el texto ya firmado y la persona lo manda
desde su teléfono con un toque (enlace wa.me o sms:). Como el servidor no ve ese envío, solo anota lo que la persona
confirma («Ya lo envié»): nunca dice «enviado» por su cuenta.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

from app import avisos, canal_telegram, reglas

REGISTRO = avisos.SALIDAS / "envios_manuales.jsonl"


def _clave(aprobado: dict) -> tuple:
    """La misma clave que usa Telegram para no duplicar: (fecha_lima, aviso_id)."""
    return aprobado["fecha_lima"], str(aprobado["id"])


def confirmados() -> dict[tuple, set]:
    """(fecha_lima, aviso_id) -> canales que la persona confirmó."""
    if not REGISTRO.exists():
        return {}
    out: dict[tuple, set] = {}
    for r in map(json.loads, REGISTRO.read_text(encoding="utf-8").splitlines()):
        out.setdefault((r["fecha_lima"], str(r["aviso_id"])), set()).add(r["canal"])
    return out


def confirmados_de(aprobado: dict, registro: dict[tuple, set] | None = None) -> list[str]:
    return sorted((confirmados() if registro is None else registro).get(_clave(aprobado), set()))


def textos(aprobado: dict, enlace_base: str) -> dict:
    """Los textos listos para enviar a mano: WhatsApp (el aviso firmado y el enlace a Mi zona por distrito, igual que
    Telegram) y SMS (el texto corto firmado). Antes revalida A2 y A3 con el aviso del modelo, para los dos textos.
    Lanza avisos.SinAviso o reglas.RechazoAprobacion."""
    reglas.validar_aprobacion(avisos.cargar_aviso(aprobado["fecha_lima"])["aviso"], aprobado["distritos"],
                              aprobado["texto"], {"SMS": aprobado.get("sms") or ""})
    return {"whatsapp": canal_telegram.mensaje(aprobado, enlace_base), "sms": aprobado.get("sms") or "",
            "manuales": confirmados_de(aprobado)}


def anotar(aprobado: dict, canal: str) -> str:
    """Anota una vez por canal que la persona mandó el aviso. Devuelve «anotado» o «ya_anotado»."""
    if canal in confirmados_de(aprobado):
        return "ya_anotado"
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    with REGISTRO.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"marcado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                             "fecha_lima": aprobado["fecha_lima"], "aviso_id": aprobado["id"], "canal": canal},
                            ensure_ascii=False) + "\n")
    return "anotado"
