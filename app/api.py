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

from app import almacen, avisos, canal_manual, canal_telegram, reglas, runasimi

RAIZ = Path(__file__).resolve().parent.parent
INTERFAZ = RAIZ / "prototipo"   # versión en HTML de las cuatro vistas, servida en /v1/ (en / hasta el 7-dic)
MAQUETA = RAIZ / "output" / "diseno" / "v2"   # maqueta IHC de Sophia (6-dic), servida en /diseno/ con la misma API
FRONT = RAIZ / "front" / "dist"   # front del pitch en React (decisión del 8-dic), servido en / con la misma API

_CANDADO_GENERAR = threading.Lock()
_CANDADO_ENVIO = threading.Lock()   # dos clics seguidos no mandan dos mensajes de Telegram (E10)
canal_telegram.cargar_env(solo=canal_telegram.VARIABLES + ("NINA_AUTO", "NINA_AUTO_HORA"))   # .env o secretos del Space

# ---------- Cálculo automático: al arrancar y cada tarde ----------
REFRESCO_S = 6 * 3600   # CLAUDE.md §4: refrescar el GFS cada 1 a 6 h
REINTENTO_S = 600       # si Open-Meteo falla (8-dic: ReadTimeout en una instalación limpia), se reintenta a los 10 min,
                        # luego a los 20 y a los 40… sin pasar de la próxima tarde: no se agota el plan gratuito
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


class Ocupado(Exception):
    """Ya hay un cálculo en curso (un clic o el cálculo automático): no se lanza otro."""


def _calcular(fecha: str | None, max_s: float) -> tuple[dict, bool]:
    """El único camino que descarga el GFS y corre el modelo, para /api/generar y para el cálculo automático.
    Si ya hay un aviso de menos de max_s, lo devuelve sin descargar. Devuelve (aviso, reutilizado).
    Un solo cálculo a la vez: cada descarga cuesta ~221 llamadas al plan gratuito de Open-Meteo."""
    previo = _reciente(fecha, max_s)
    if previo:
        return previo, True
    if not _CANDADO_GENERAR.acquire(blocking=False):
        raise Ocupado
    _AUTO["calculando"] = fecha is None
    try:
        from app import producto  # carga lenta del núcleo: solo al calcular
        r = producto.ejecutar(fecha)
        if fecha is None:
            _AUTO.update(ultimo_utc=_iso(datetime.now(timezone.utc)), ultima_fecha=r["fecha_lima"], error=None)
        return r, False
    finally:
        _AUTO["calculando"] = False
        _CANDADO_GENERAR.release()


def calcular_vivo(motivo: str, max_s: float = REUTILIZAR_S) -> bool:
    """El cálculo automático. Un error (sin red, Open-Meteo caído…) queda en _AUTO y en el log, sin romper el servidor."""
    try:
        r, reutilizado = _calcular(None, max_s)
    except Ocupado:
        return False
    except Exception as e:
        _AUTO["error"] = type(e).__name__
        print(f"[auto] {motivo}: no se pudo calcular ({type(e).__name__}: {e})", flush=True)
        return False
    if reutilizado:
        print(f"[auto] {motivo}: ya hay un pronóstico en vivo reciente ({r['fecha_lima']}); no se descarga otro", flush=True)
    else:
        print(f"[auto] {motivo}: aviso del {r['fecha_lima']} (GFS {r['latencia_s']['gfs']} s, "
              f"modelo {r['latencia_s']['nucleo']} s)", flush=True)
    return True


def _bucle_automatico(hora: int) -> None:
    motivo, max_s, fallos = "al arrancar", REFRESCO_S, 0   # al arrancar no descarga si hay uno de menos de 6 h
    while True:
        try:
            fallos = 0 if calcular_vivo(motivo, max_s) else fallos + 1
            ahora = datetime.now(timezone.utc)
            objetivo = proxima_tarde(ahora, hora)
            if fallos:   # se reintenta antes de la próxima tarde, cada vez más espaciado
                objetivo = min(objetivo, ahora + timedelta(seconds=REINTENTO_S * 2 ** min(fallos - 1, 4)))
            _AUTO["proximo_utc"] = _iso(objetivo)
            while datetime.now(timezone.utc) < objetivo:   # en tramos cortos: sigue bien si la laptop se suspende
                time.sleep(min(60.0, max(1.0, (objetivo - datetime.now(timezone.utc)).total_seconds())))
            motivo, max_s = ("reintento" if fallos else f"tarde de las {hora}:00"), REUTILIZAR_S
        except Exception as e:   # el hilo no muere en silencio: sigue vivo y /api/salud lo dice
            _AUTO["error"], fallos, motivo = type(e).__name__, fallos + 1, "reintento"
            print(f"[auto] error en el ciclo ({type(e).__name__}: {e}); se reintenta", flush=True)
            time.sleep(REINTENTO_S)


@asynccontextmanager
async def _ciclo_de_vida(_app):
    if os.environ.get("NINA_AUTO", "1") != "0":
        crudo = os.environ.get("NINA_AUTO_HORA", "17").strip()
        hora = int(crudo) if crudo.isdigit() and int(crudo) <= 23 else None
        if hora is None:   # «17:00» o «24» no deben impedir que la app arranque
            print(f"[auto] NINA_AUTO_HORA={crudo!r} no es una hora de 0 a 23; se usa 17", flush=True)
            hora = 17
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





@app.post("/api/generar")
def generar(fecha: str | None = None):
    """Genera el aviso con GFS real (Open-Meteo). Sin fecha = pronóstico vivo; con fecha = día pasado.
    Un solo proceso a la vez: cada descarga cuesta ~221 llamadas al plan gratuito de Open-Meteo.
    Si ya hay uno de menos de 1 h, lo devuelve con reutilizado = true y hace_s = su antigüedad en segundos."""
    if fecha is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        raise HTTPException(400, "fecha debe ser YYYY-MM-DD")
    try:
        r, reutilizado = _calcular(fecha, REUTILIZAR_S)
    except Ocupado:
        raise HTTPException(429, "Ya hay un aviso generándose. Espera un minuto.")
    except Exception as e:  # no mostrar trazas al público; el error queda en el servidor
        raise HTTPException(502, f"No se pudo generar el aviso: {type(e).__name__}")
    return {"fecha_lima": r["fecha_lima"], "fuente": r["fuente"], "fuera_de_temporada": r["fuera_de_temporada"],
            "latencia_s": r["latencia_s"], "reutilizado": reutilizado, "hace_s": r.get("_hace_s", 0)}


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
    texto: str = Field(min_length=10, max_length=1500)   # 12-dic: puede llevar debajo la versión en quechua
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
def enviar_telegram(aviso_id: str, request: Request, fecha: str | None = None,
                    authorization: str | None = Header(default=None)):
    """Manda por Telegram un aviso ya firmado (F4, canal real de la demo). Revalida A2 y A3 y no duplica (E10).
    estado: enviado | ya_enviado | sin_configurar (falta el token: no sale nada) | fallo (se puede reintentar)."""
    _operador(authorization)
    aprobado = _firmado(aviso_id, fecha)
    enlace = _enlace(request)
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


def _enlace(request: Request) -> str:
    """Los enlaces a Mi zona apuntan a este sitio, o a NINA_ENLACE si está detrás de otra dirección pública."""
    return os.environ.get("NINA_ENLACE") or str(request.base_url)


def _firmado(aviso_id: str, fecha: str | None = None) -> dict:
    """El aviso firmado con ese número. Con fecha, además debe ser de ese día: si la base se borró (el disco de un
    Space se limpia al reiniciar), los números vuelven a empezar y un navegador con una firma vieja no debe recibir
    el texto de otro aviso (409)."""
    aprobado = next((h for h in avisos.historial() if str(h["id"]) == aviso_id), None)
    if not aprobado:
        raise HTTPException(404, "No hay un aviso firmado con ese número")
    if fecha and aprobado["fecha_lima"] != fecha:
        raise HTTPException(409, "Ese número de aviso ahora es de otro día: el registro del servidor se reinició. Firma de nuevo.")
    return aprobado


# ---------- WhatsApp y SMS: la app redacta, la oficina envía (app/canal_manual.py) ----------
@app.get("/api/avisos/{aviso_id}/mensaje")
def mensaje_manual(aviso_id: str, request: Request, fecha: str | None = None):
    """Los textos de WhatsApp y SMS del aviso firmado, revalidados con A2 y A3."""
    try:
        return canal_manual.textos(_firmado(aviso_id, fecha), _enlace(request))
    except avisos.SinAviso as e:
        raise HTTPException(404, str(e))
    except reglas.RechazoAprobacion as e:
        raise HTTPException(422, str(e))


class EnvioManual(BaseModel):
    canal: Literal["whatsapp", "sms"]


@app.post("/api/avisos/{aviso_id}/manual")
def marcar_manual(aviso_id: str, body: EnvioManual, fecha: str | None = None,
                  authorization: str | None = Header(default=None)):
    """La persona confirma que mandó el aviso desde su teléfono. Se anota una vez por canal.
    Con Supabase, solo un operador autenticado (igual que al firmar)."""
    _operador(authorization)
    return {"canal": body.canal, "estado": canal_manual.anotar(_firmado(aviso_id, fecha), body.canal)}


# ---------- Quechua: plantillas traducidas y validadas por un hablante (app/runasimi.py) ----------
@app.get("/api/runasimi")
def leer_runasimi():
    return runasimi.estado()


class Traduccion(BaseModel):
    frases: dict[str, Annotated[str, Field(max_length=runasimi.MAX)] | None]
    validado_por: str | None = Field(default=None, max_length=120)


LOCALES = {"127.0.0.1", "::1", "localhost", "testclient"}


@app.put("/api/runasimi")
def guardar_runasimi(body: Traduccion, request: Request):
    """Solo desde la computadora del servidor (o con NINA_EDITAR_QUECHUA=1): en un sitio público nadie cambia el quechua."""
    local = request.client is not None and request.client.host in LOCALES
    if not local and os.environ.get("NINA_EDITAR_QUECHUA") != "1":
        raise HTTPException(403, "El quechua solo se edita desde la computadora donde corre el servidor.")
    try:
        quien = body.validado_por if "validado_por" in body.model_fields_set else runasimi.SIN_CAMBIO
        return runasimi.guardar(body.frases, quien)
    except runasimi.TraduccionInvalida as e:
        raise HTTPException(422, str(e))
    except OSError:   # p. ej. la imagen del Space: app/plantillas es de solo lectura
        raise HTTPException(503, "Este servidor no puede guardar el quechua. Llénalo en la computadora del equipo y haz commit de app/plantillas/runasimi.json.")


# ---------- 12-dic: invitación al grupo de Telegram (tarjeta con QR en Mi zona) ----------
# El enlace va en .env (TELEGRAM_INVITACION), no en el repo público: el grupo es el de la demo.
def _invitacion() -> str:
    enlace = (os.environ.get("TELEGRAM_INVITACION") or "").strip()
    if not re.fullmatch(r"https://t\.me/[A-Za-z0-9_+\-/]+", enlace):
        raise HTTPException(404, "No hay grupo de Telegram configurado (TELEGRAM_INVITACION en .env)")
    return enlace


@app.get("/api/telegram/grupo")
def grupo_telegram():
    return {"enlace": _invitacion()}


@app.get("/api/telegram/qr.svg", include_in_schema=False)
def qr_telegram():
    import io
    import segno
    from fastapi.responses import Response
    buf = io.BytesIO()   # SVG completo (con xmlns): el navegador lo abre como imagen
    # error «h»: el QR aguanta el logo de Telegram encima, al centro
    segno.make(_invitacion(), error="h").save(buf, kind="svg", scale=6, border=2, dark="#1C1A17", light="#FFFFFF")
    return Response(buf.getvalue(), media_type="image/svg+xml", headers={"Cache-Control": "no-store"})


class PedidoTraduccion(BaseModel):
    texto: str = Field(min_length=1, max_length=runasimi.MAX_TRADUCIR)


@app.post("/api/traducir")
def traducir_quechua(body: PedidoTraduccion):
    """El mensaje que escribió la municipalidad, pasado a quechua con Google Translate (12-dic). Va rotulado:
    es traducción automática, no validada por un hablante."""
    try:
        return {"qu": runasimi.traducir(body.texto), "fuente": runasimi.FUENTE_AUTOMATICA}
    except runasimi.TraduccionFallida as e:
        raise HTTPException(502, str(e))


@app.get("/api/historial")
def historial():
    enviados, manuales = canal_telegram.enviados(), canal_manual.confirmados()
    return [{**h, "telegram": "enviado" if (h["fecha_lima"], str(h["id"])) in enviados else None,
             "manuales": canal_manual.confirmados_de(h, manuales)}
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
