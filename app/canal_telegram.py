"""
Nina Willay · F4 «Mensaje diario» por Telegram (plan.md §4: «Demo: bot de Telegram. Siguiente paso: WhatsApp Cloud API»).

Qué hace: toma el aviso que la municipalidad ya aprobó para una fecha (historial de /api/avisos) y lo manda al chat
de Telegram de la demo, con un enlace a «Mi zona» por distrito. Si nadie aprobó un aviso para esa fecha, no manda nada
(F4: «solo si mañana hay peligro»; A2 ya lo garantiza el servidor al aprobar y aquí se vuelve a comprobar).

    python -m app.canal_telegram --fecha 2024-07-29             # prueba: muestra el mensaje, no envía nada
    python -m app.canal_telegram --fecha 2024-07-29 --enviar    # envía (requiere TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID)

A las 18:00 de Lima (cron con TZ=America/Lima; la fecha es la de mañana):
    0 18 * * *  cd <repo> && .venv/bin/python -m app.canal_telegram --fecha $(date -d tomorrow +%F) --enviar

El token va en .env (ver .env.example), que nunca se sube. Cada aviso aprobado se envía una sola vez: los envíos quedan
en app/salidas/envios_telegram.jsonl y un segundo intento con el mismo aviso no duplica el mensaje (como E10).
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import httpx

from app import almacen, avisos, reglas

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = avisos.SALIDAS / "envios_telegram.jsonl"
ENLACE_DEFECTO = "http://127.0.0.1:8000"
API_TELEGRAM = "https://api.telegram.org"


VARIABLES = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "NINA_ENLACE", "TELEGRAM_INVITACION")   # 12-dic: invitación al grupo (QR de Mi zona)


def cargar_env(ruta: Path = RAIZ / ".env", solo: tuple[str, ...] | None = None) -> None:
    """Lee .env (CLAVE=valor) sin pisar variables ya definidas. Sin dependencias nuevas.
    solo: las claves que se cargan (la API carga solo las de Telegram: así un SUPABASE_URL del .env no cambia el almacén)."""
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            k, v = linea.split("=", 1)
            if solo is None or k.strip() in solo:
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def configurado() -> bool:
    return bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))


def aprobado_de(fecha: str, aviso_id=None) -> dict | None:
    """El último aviso aprobado para la fecha, o None. El historial viene ordenado del más nuevo al más viejo.
    Con aviso_id, esa aprobación en particular (la que se acaba de firmar en el Parte del día)."""
    return next((h for h in almacen.historial() if h["fecha_lima"] == fecha
                 and (aviso_id is None or str(h["id"]) == str(aviso_id))), None)


def mensaje(aprobado: dict, enlace_base: str = ENLACE_DEFECTO) -> str:
    """Texto aprobado por la municipalidad, tal cual (la IA no lo cambia), más un enlace a Mi zona por distrito.
    El enlace va a /mi-zona del front en React (en / desde el 8-dic); /agricultor.html sigue llevando a la misma vista."""
    f = aprobado["fecha_lima"]
    enlaces = "\n".join(f"• {d}: {enlace_base.rstrip('/')}/mi-zona?zona={quote(d)}&fecha={f}"
                        for d in aprobado["distritos"])
    return f"{aprobado['texto']}\n\nAviso del {f}. Mira tu zona:\n{enlaces}"


def enviados() -> set:
    """(fecha_lima, aviso_id) de los avisos que ya salieron por Telegram."""
    return _enviados()


def _enviados() -> set:
    if not REGISTRO.exists():
        return set()
    return {(r["fecha_lima"], str(r["aviso_id"])) for r in map(json.loads, REGISTRO.read_text(encoding="utf-8").splitlines())
            if r.get("ok")}


def _anotar(fila: dict) -> None:
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    with REGISTRO.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(fila, ensure_ascii=False) + "\n")


def preparar(fecha: str, enlace_base: str = ENLACE_DEFECTO, aviso_id=None) -> dict:
    """Decide qué se enviaría, sin enviar. estado: sin_aprobacion | ya_enviado | listo."""
    aprobado = aprobado_de(fecha, aviso_id)
    if not aprobado:
        return {"estado": "sin_aprobacion", "fecha_lima": fecha,
                "detalle": "Nadie aprobó un aviso para esta fecha: no se envía nada."}
    # Se vuelve a aplicar A2/A3 con el aviso del modelo: el canal no confía solo en lo que guardó el almacén.
    reglas.validar_aprobacion(avisos.cargar_aviso(fecha)["aviso"], aprobado["distritos"], aprobado["texto"])
    if (fecha, str(aprobado["id"])) in _enviados():
        return {"estado": "ya_enviado", "fecha_lima": fecha, "aviso_id": aprobado["id"],
                "detalle": "Este aviso ya se envió. No se duplica."}
    return {"estado": "listo", "fecha_lima": fecha, "aviso_id": aprobado["id"], "distritos": aprobado["distritos"],
            "texto": mensaje(aprobado, enlace_base)}


def enviar(fecha: str, enlace_base: str = ENLACE_DEFECTO, aviso_id=None) -> dict:
    """Envía el aviso aprobado de la fecha al chat configurado. Solo envía si preparar() dice «listo»."""
    p = preparar(fecha, enlace_base, aviso_id)
    if p["estado"] != "listo":
        return p
    if not configurado():
        return {**p, "estado": "sin_configurar",
                "detalle": "Faltan TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID en .env: no se envió nada."}
    r = httpx.post(f"{API_TELEGRAM}/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage",
                   json={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": p["texto"],
                         "disable_web_page_preview": True}, timeout=15)
    ok = r.status_code == 200 and r.json().get("ok", False)
    # El registro nunca guarda el token ni la respuesta completa: solo lo necesario para no duplicar.
    _anotar({"enviado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "fecha_lima": fecha,
             "aviso_id": p["aviso_id"], "distritos": p["distritos"], "canal": "telegram", "ok": ok,
             "http": r.status_code})
    return {**p, "estado": "enviado" if ok else "fallo",
            "detalle": "Enviado por Telegram." if ok else f"Telegram respondió {r.status_code}. Se puede reintentar."}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--fecha", required=True, help="YYYY-MM-DD del aviso (la de mañana a las 18:00)")
    ap.add_argument("--enviar", action="store_true", help="enviar de verdad; sin esto solo se muestra")
    ap.add_argument("--enlace", default=os.environ.get("NINA_ENLACE", ENLACE_DEFECTO), help="dirección pública de la app")
    a = ap.parse_args()
    cargar_env()
    r = enviar(a.fecha, a.enlace) if a.enviar else preparar(a.fecha, a.enlace)
    print(f"[{r['estado']}] {r.get('detalle', 'Modo prueba: no se envió nada. Usar --enviar para mandarlo.')}")
    if "texto" in r:
        print("-" * 60 + "\n" + r["texto"] + "\n" + "-" * 60)
    return 0 if r["estado"] in {"listo", "enviado", "sin_aprobacion", "ya_enviado"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
