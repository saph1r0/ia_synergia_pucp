"""
Nina Willay · API (FastAPI) y servidor de la interfaz. Traduce HTTP a la lógica de app/avisos.py.

    python -m uvicorn app.api:app --port 8000     (desde la raíz del repositorio)
    abrir http://127.0.0.1:8000/          (front/dist/: front del pitch en React: Ficha, /mi-zona, /parte y /mapa;
                                           compilar antes con `npm ci && npm run build` en front/)
          http://127.0.0.1:8000/v1/       (prototipo/: la versión en HTML de las mismas cuatro vistas)
          http://127.0.0.1:8000/diseno/exploracion-ihc.html   (output/diseno/v2/: maqueta IHC de Sophia)
    Decisión del 8-dic (docs/producto/plan_integracion_react.md): React pasa de /v2/ a /, y prototipo/ de / a /v1/.
    Si front/dist no está compilado, / sirve prototipo/ para que la app siga funcionando.

Las reglas de docs/producto/acceptance.md (A2, A3) viven en app/reglas.py y se aplican en el servidor, no solo en la interfaz.

Cálculo automático (8-dic): al arrancar, si no hay un pronóstico en vivo de menos de 6 h, el servidor lo calcula solo,
y luego cada día a las 17:00 de Lima (NINA_AUTO_HORA), una hora antes de que la oficina firme el parte de las 18:00.
Así el producto abre con el pronóstico de mañana sin que nadie apriete un botón. NINA_AUTO=0 lo apaga.
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as ErrorHTTP

import httpx

from app import almacen, avisos, canal_telegram, reglas, runasimi

RAIZ = Path(__file__).resolve().parent.parent
INTERFAZ = RAIZ / "prototipo"   # versión en HTML de las cuatro vistas, servida en /v1/ (en / hasta el 7-dic)
MAQUETA = RAIZ / "output" / "diseno" / "v2"   # maqueta IHC de Sophia (6-dic), servida en /diseno/ con la misma API
FRONT = RAIZ / "front" / "dist"   # front del pitch en React (decisión del 8-dic), servido en / con la misma API

_CANDADO_GENERAR = threading.Lock()
_CANDADO_ENVIO = threading.Lock()   # dos clics seguidos no mandan dos mensajes de Telegram (E10)
canal_telegram.cargar_env(solo=canal_telegram.VARIABLES + ("NINA_AUTO", "NINA_AUTO_HORA"))   # .env o secretos del Space

# ---------- Cálculo automático: al arrancar y cada tarde ----------
REFRESCO_S = 6 * 3600   # CLAUDE.md §4: refrescar el GFS cada 1 a 6 h
LIMA = timezone(timedelta(hours=-5))   # hora de Lima = UTC − 5, sin horario de verano
_AUTO = {"activo": False, "calculando": False, "hora_lima": None, "ultimo_utc": None, "ultima_fecha": None,
         "proximo_utc": None, "error": None}


def _iso(t: datetime | None) -> str | None:
    return t.astimezone(timezone.utc).isoformat(timespec="seconds") if t else None


def proxima_tarde(ahora: datetime, hora: int) -> datetime:
    """La próxima vez que en Lima sean las `hora`:00 (hoy si aún no pasó, si no mañana)."""
    local = ahora.astimezone(LIMA)
    objetivo = local.replace(hour=hora, minute=0, second=0, microsecond=0)
    return objetivo if objetivo > local else objetivo + timedelta(days=1)


def calcular_vivo(motivo: str) -> bool:
    """Calcula el pronóstico en vivo (GFS de Open-Meteo → núcleo t3c → aviso). Si ya hay un cálculo en curso
    (un clic en «Pedir el pronóstico en vivo»), no se repite. Un error queda en _AUTO y en el log, sin romper el servidor."""
    if not _CANDADO_GENERAR.acquire(blocking=False):
        return False
    _AUTO["calculando"] = True
    try:
        from app import producto  # carga lenta del núcleo
        r = producto.ejecutar(None)
        _AUTO.update(ultimo_utc=_iso(datetime.now(timezone.utc)), ultima_fecha=r["fecha_lima"], error=None)
        print(f"[auto] {motivo}: aviso del {r['fecha_lima']} (GFS {r['latencia_s']['gfs']} s, "
              f"modelo {r['latencia_s']['nucleo']} s)", flush=True)
        return True
    except Exception as e:  # sin red, Open-Meteo caído…: se reintenta en la próxima tarde
        _AUTO["error"] = type(e).__name__
        print(f"[auto] {motivo}: no se pudo calcular ({type(e).__name__}: {e})", flush=True)
        return False
    finally:
        _AUTO["calculando"] = False
        _CANDADO_GENERAR.release()


def _bucle_automatico(hora: int) -> None:
    if _reciente(None, REFRESCO_S) is None:
        calcular_vivo("al arrancar")
    else:
        print("[auto] al arrancar: ya hay un pronóstico en vivo de menos de 6 h; no se descarga otro", flush=True)
    while True:
        objetivo = proxima_tarde(datetime.now(timezone.utc), hora)
        _AUTO["proximo_utc"] = _iso(objetivo)
        while datetime.now(timezone.utc) < objetivo:   # en tramos cortos: sigue bien si la laptop se suspende
            time.sleep(min(60.0, max(1.0, (objetivo - datetime.now(timezone.utc)).total_seconds())))
        calcular_vivo(f"tarde de las {hora}:00")


@asynccontextmanager
async def _ciclo_de_vida(_app):
    if os.environ.get("NINA_AUTO", "1") != "0":
        hora = int(os.environ.get("NINA_AUTO_HORA", "17"))
        _AUTO.update(activo=True, hora_lima=hora)
        threading.Thread(target=_bucle_automatico, args=(hora,), daemon=True, name="nina-auto").start()
    yield


app = FastAPI(title="Nina Willay", version="0.4", lifespan=_ciclo_de_vida)


@app.get("/api/salud")
def salud():
    return {"ok": True, "avisos_disponibles": avisos.fechas_disponibles(), "telegram": canal_telegram.configurado(),
            "auto": dict(_AUTO)}


@app.get("/api/aviso")
def aviso(fecha: str):
    try:
        return avisos.resumen_aviso(avisos.cargar_aviso(fecha))
    except avisos.FechaInvalida as e:
        raise HTTPException(400, str(e))
    except avisos.SinAviso as e:
        raise HTTPException(404, str(e))


REUTILIZAR_S = 3600   # CLAUDE.md §4: refrescar el GFS cada 1 a 6 h; un aviso de menos de 1 h se reutiliza


def _reciente(fecha: str | None, max_s: float = REUTILIZAR_S) -> dict | None:
    """El aviso de esa fecha (sin fecha: el último pronóstico en vivo) si se generó hace menos de max_s.
    Así un sitio público no gasta ~221 llamadas a Open-Meteo en cada clic."""
    ahora = time.time()
    if fecha:
        rutas = [avisos.SALIDAS / f"aviso_{fecha}.json"]
    else:
        rutas = sorted(avisos.SALIDAS.glob("aviso_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in rutas:
        if not p.exists() or ahora - p.stat().st_mtime >= max_s:
            return None   # ordenadas de la más nueva a la más vieja: las que siguen tampoco sirven
        a = json.loads(p.read_text(encoding="utf-8"))
        if fecha or a["fuente"].startswith("GFS en vivo"):
            return {**a, "_hace_s": round(ahora - p.stat().st_mtime)}
    return None


@app.post("/api/generar")
def generar(fecha: str | None = None):
    """Genera el aviso con GFS real (Open-Meteo). Sin fecha = pronóstico vivo; con fecha = día pasado.
    Un solo proceso a la vez: cada descarga cuesta ~221 llamadas al plan gratuito de Open-Meteo.
    Si ya hay uno de menos de 1 h, lo devuelve con reutilizado = true y hace_s = su antigüedad en segundos."""
    if fecha is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        raise HTTPException(400, "fecha debe ser YYYY-MM-DD")
    previo = _reciente(fecha)
    if previo:
        return {"fecha_lima": previo["fecha_lima"], "fuente": previo["fuente"],
                "fuera_de_temporada": previo["fuera_de_temporada"], "latencia_s": previo["latencia_s"],
                "reutilizado": True, "hace_s": previo["_hace_s"]}
    if not _CANDADO_GENERAR.acquire(blocking=False):
        raise HTTPException(429, "Ya hay un aviso generándose. Espera un minuto.")
    try:
        from app import producto  # carga lenta del núcleo: solo al generar
        r = producto.ejecutar(fecha)
        return {"fecha_lima": r["fecha_lima"], "fuente": r["fuente"],
                "fuera_de_temporada": r["fuera_de_temporada"], "latencia_s": r["latencia_s"],
                "reutilizado": False, "hace_s": 0}
    except Exception as e:  # no mostrar trazas al público; el error queda en el servidor
        raise HTTPException(502, f"No se pudo generar el aviso: {type(e).__name__}")
    finally:
        _CANDADO_GENERAR.release()


class Sesion(BaseModel):
    correo: str
    contrasena: str = Field(min_length=1)


@app.post("/api/sesion")
def sesion(body: Sesion):
    """Inicio de sesión del operador (Supabase Auth). Sin Supabase configurado, no hay login."""
    if not almacen.supabase_activo():
        raise HTTPException(404, "El inicio de sesión solo existe con Supabase configurado")
    token = almacen.login_operador(body.correo, body.contrasena)
    if not token:
        raise HTTPException(401, "Correo o contraseña incorrectos")
    return {"access_token": token, "token_type": "bearer"}


def _operador(authorization: str | None) -> str | None:
    """Con Supabase, solo un operador autenticado puede aprobar. Sin Supabase (desarrollo local) no aplica."""
    if not almacen.supabase_activo():
        return None
    token = authorization[len("Bearer "):].strip() if authorization and authorization.startswith("Bearer ") else None
    op = almacen.validate_operador(token)
    if not op:
        raise HTTPException(401, "Se requiere sesión de operador")
    return op["id"]


class Aprobacion(BaseModel):
    fecha: str
    distritos: list[str] = Field(min_length=1)
    texto: str = Field(min_length=10, max_length=600)
    # Firma completa del Parte del día (8-dic). Opcionales: prototipo/ solo manda fecha, distritos y texto.
    canales: list[Annotated[str, Field(max_length=60)]] = Field(default_factory=list, max_length=8)
    sms: str | None = Field(default=None, min_length=10, max_length=320)          # 2 SMS de 160 como máximo
    perifoneo: str | None = Field(default=None, min_length=10, max_length=1500)


@app.post("/api/avisos", status_code=201)
def aprobar(body: Aprobacion, authorization: str | None = Header(default=None)):
    operador_id = _operador(authorization)
    try:
        reg = avisos.aprobar(body.fecha, body.distritos, body.texto, operador_id,
                             canales=body.canales, sms=body.sms, perifoneo=body.perifoneo)
    except avisos.FechaInvalida as e:
        raise HTTPException(400, str(e))
    except avisos.SinAviso as e:
        raise HTTPException(404, str(e))
    except avisos.RechazoAprobacion as e:
        raise HTTPException(422, str(e))
    except PermissionError as e:
        raise HTTPException(401, str(e))
    return {"id": reg["id"], "estado": "aprobado_simulado", "canal": "simulado", "almacen": reg["almacen"],
            "canales": reg.get("canales", []), "aviso": "Registrado. No se envió ningún mensaje."}


@app.post("/api/avisos/{aviso_id}/enviar")
def enviar_telegram(aviso_id: str, request: Request):
    """Manda por Telegram un aviso ya firmado (F4, canal real de la demo). Revalida A2 y A3 y no duplica (E10).
    estado: enviado | ya_enviado | sin_configurar (falta el token: no sale nada) | fallo (se puede reintentar)."""
    aprobado = next((h for h in avisos.historial() if str(h["id"]) == aviso_id), None)
    if not aprobado:
        raise HTTPException(404, "No hay un aviso firmado con ese número")
    enlace = os.environ.get("NINA_ENLACE") or str(request.base_url)   # los enlaces a Mi zona apuntan a este sitio
    with _CANDADO_ENVIO:
        try:
            r = canal_telegram.enviar(aprobado["fecha_lima"], enlace, aviso_id=aprobado["id"])
        except avisos.RechazoAprobacion as e:
            raise HTTPException(422, str(e))
        except avisos.SinAviso as e:
            raise HTTPException(404, str(e))
        except httpx.HTTPError:
            r = {"estado": "fallo", "detalle": "No hubo conexión con Telegram. Se puede reintentar."}
    return {"canal": "telegram", "estado": r["estado"], "detalle": r.get("detalle", "")}


# ---------- WhatsApp y SMS: la app redacta, la oficina envía (plan_integracion_react.md §5, opciones A y B) ----------
# El envío automático por WhatsApp o SMS cuesta por mensaje. Aquí el servidor arma el texto ya firmado y la persona lo
# manda desde su teléfono con un toque (enlace wa.me o sms:). Como el servidor no ve ese envío, solo anota lo que la
# persona confirma («Ya lo envié»): nunca dice «enviado» por su cuenta.
REGISTRO_MANUAL = avisos.SALIDAS / "envios_manuales.jsonl"


def _firmado(aviso_id: str) -> dict:
    aprobado = next((h for h in avisos.historial() if str(h["id"]) == aviso_id), None)
    if not aprobado:
        raise HTTPException(404, "No hay un aviso firmado con ese número")
    return aprobado


def _manuales() -> dict[str, set]:
    if not REGISTRO_MANUAL.exists():
        return {}
    out: dict[str, set] = {}
    for r in map(json.loads, REGISTRO_MANUAL.read_text(encoding="utf-8").splitlines()):
        out.setdefault(str(r["aviso_id"]), set()).add(r["canal"])
    return out


@app.get("/api/avisos/{aviso_id}/mensaje")
def mensaje_manual(aviso_id: str, request: Request):
    """Los textos listos para enviar a mano: WhatsApp (el aviso firmado y el enlace a Mi zona por distrito, igual que
    Telegram) y SMS (el texto corto firmado). Revalida A2 y A3 con el aviso del modelo, como el canal de Telegram."""
    aprobado = _firmado(aviso_id)
    try:
        reglas.validar_aprobacion(avisos.cargar_aviso(aprobado["fecha_lima"])["aviso"], aprobado["distritos"],
                                  aprobado["texto"])
    except avisos.SinAviso as e:
        raise HTTPException(404, str(e))
    except reglas.RechazoAprobacion as e:
        raise HTTPException(422, str(e))
    enlace = os.environ.get("NINA_ENLACE") or str(request.base_url)
    return {"whatsapp": canal_telegram.mensaje(aprobado, enlace), "sms": aprobado.get("sms") or "",
            "manuales": sorted(_manuales().get(aviso_id, set()))}


class EnvioManual(BaseModel):
    canal: Literal["whatsapp", "sms"]


@app.post("/api/avisos/{aviso_id}/manual")
def marcar_manual(aviso_id: str, body: EnvioManual):
    """La persona confirma que mandó el aviso desde su teléfono. Se anota una vez por canal."""
    aprobado = _firmado(aviso_id)
    if body.canal in _manuales().get(aviso_id, set()):
        return {"canal": body.canal, "estado": "ya_anotado"}
    REGISTRO_MANUAL.parent.mkdir(parents=True, exist_ok=True)
    with REGISTRO_MANUAL.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"marcado_utc": _iso(datetime.now(timezone.utc)), "fecha_lima": aprobado["fecha_lima"],
                             "aviso_id": aprobado["id"], "canal": body.canal}, ensure_ascii=False) + "\n")
    return {"canal": body.canal, "estado": "anotado"}


# ---------- Quechua: plantillas traducidas y validadas por un hablante (app/runasimi.py) ----------
@app.get("/api/runasimi")
def leer_runasimi():
    return runasimi.estado()


class Traduccion(BaseModel):
    frases: dict[str, Annotated[str, Field(max_length=400)] | None]
    validado_por: str | None = Field(default=None, max_length=120)


LOCALES = {"127.0.0.1", "::1", "localhost", "testclient"}


@app.put("/api/runasimi")
def guardar_runasimi(body: Traduccion, request: Request):
    """Solo desde la computadora del servidor (o con NINA_EDITAR_QUECHUA=1): en un sitio público nadie cambia el quechua."""
    if request.client and request.client.host not in LOCALES and os.environ.get("NINA_EDITAR_QUECHUA") != "1":
        raise HTTPException(403, "El quechua solo se edita desde la computadora donde corre el servidor.")
    try:
        return runasimi.guardar(body.frases, body.validado_por)
    except runasimi.TraduccionInvalida as e:
        raise HTTPException(422, str(e))


@app.get("/api/historial")
def historial():
    enviados, manuales = canal_telegram.enviados(), _manuales()
    return [{**h, "telegram": "enviado" if (h["fecha_lima"], str(h["id"])) in enviados else None,
             "manuales": sorted(manuales.get(str(h["id"]), set()))}
            for h in avisos.historial()]


class _Aplicacion(StaticFiles):
    """Archivos estáticos de una app de una sola página: una ruta que no es archivo (/mi-zona) devuelve index.html."""

    async def get_response(self, path, scope):
        try:
            return await super().get_response(path, scope)
        except ErrorHTTP as e:
            ruta = path.replace("\\", "/")   # en Windows, Starlette entrega la ruta con «\»
            ultimo = ruta.rsplit("/", 1)[-1]
            # Un recurso o una ruta de la API que falta sigue siendo 404; las páginas viejas (agricultor.html…) las redirige la app
            if e.status_code != 404 or ruta.startswith("api/") or ("." in ultimo and not ultimo.endswith(".html")):
                raise
            return await super().get_response("index.html", scope)


def _con_consulta(ruta: str, request: Request) -> str:
    return ruta + (f"?{request.url.query}" if request.url.query else "")


# Las direcciones del 7-dic (/v2/…) siguen sirviendo: llevan a la misma vista en /.
@app.get("/v2", include_in_schema=False)
@app.get("/v2/{resto:path}", include_in_schema=False)
def _v2_a_raiz(request: Request, resto: str = ""):
    # lstrip: /v2//otro-sitio.com no debe volverse «//otro-sitio.com», que el navegador abre como sitio externo
    return RedirectResponse(_con_consulta("/" + resto.lstrip("/\\"), request), status_code=307)


# Sin la barra final, el montaje de / se quedaría con estas rutas (y React las mandaría a la Ficha).
@app.get("/v1", include_in_schema=False)
@app.get("/diseno", include_in_schema=False)
def _con_barra(request: Request):
    return RedirectResponse(_con_consulta(request.url.path + "/", request), status_code=307)


# Las interfaces van al final para que las rutas /api tengan prioridad; / va al último porque atrapa todo.
if MAQUETA.exists():
    app.mount("/diseno", StaticFiles(directory=MAQUETA, html=True), name="maqueta")
if INTERFAZ.exists():
    app.mount("/v1", StaticFiles(directory=INTERFAZ, html=True), name="prototipo")
if FRONT.exists():
    app.mount("/", _Aplicacion(directory=FRONT, html=True), name="front")
elif INTERFAZ.exists():
    app.mount("/", StaticFiles(directory=INTERFAZ, html=True), name="interfaz")   # sin compilar: prototipo/ también en /
