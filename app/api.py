"""
Nina Willay · API (FastAPI) y servidor de la interfaz. Traduce HTTP a la lógica de app/avisos.py.

    python -m uvicorn app.api:app --port 8000     (desde la raíz del repositorio)
    abrir http://127.0.0.1:8000/          (prototipo/: Ficha, Mi zona, Parte del día y Mapa vivo)
          http://127.0.0.1:8000/diseno/   (output/diseno/v2/: maqueta IHC de Sophia, exploracion-ihc.html)
          http://127.0.0.1:8000/v2/       (front/dist/: las mismas cuatro vistas en React; compilar con `npm run build` en front/)

Las reglas de docs/producto/acceptance.md (A2, A3) viven en app/reglas.py y se aplican en el servidor, no solo en la interfaz.
"""
from __future__ import annotations

import re
import threading
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as ErrorHTTP

from app import almacen, avisos

RAIZ = Path(__file__).resolve().parent.parent
INTERFAZ = RAIZ / "prototipo"   # front del pitch (decisión del 7-dic): Ficha, Mi zona, Parte del día y Mapa vivo
MAQUETA = RAIZ / "output" / "diseno" / "v2"   # maqueta IHC de Sophia (6-dic), servida en /diseno/ con la misma API
FRONT = RAIZ / "front" / "dist"   # front en React (rama feat/reestructuracion-react), servido en /v2/ con la misma API

app = FastAPI(title="Nina Willay", version="0.3")
_CANDADO_GENERAR = threading.Lock()


@app.get("/api/salud")
def salud():
    return {"ok": True, "avisos_disponibles": avisos.fechas_disponibles()}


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
    Un solo proceso a la vez: cada descarga cuesta ~221 llamadas al plan gratuito de Open-Meteo."""
    if fecha is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        raise HTTPException(400, "fecha debe ser YYYY-MM-DD")
    if not _CANDADO_GENERAR.acquire(blocking=False):
        raise HTTPException(429, "Ya hay un aviso generándose. Espera un minuto.")
    try:
        from app import producto  # carga lenta del núcleo: solo al generar
        r = producto.ejecutar(fecha)
        return {"fecha_lima": r["fecha_lima"], "fuente": r["fuente"],
                "fuera_de_temporada": r["fuera_de_temporada"], "latencia_s": r["latencia_s"]}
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


@app.post("/api/avisos", status_code=201)
def aprobar(body: Aprobacion, authorization: str | None = Header(default=None)):
    operador_id = _operador(authorization)
    try:
        reg = avisos.aprobar(body.fecha, body.distritos, body.texto, operador_id)
    except avisos.FechaInvalida as e:
        raise HTTPException(400, str(e))
    except avisos.SinAviso as e:
        raise HTTPException(404, str(e))
    except avisos.RechazoAprobacion as e:
        raise HTTPException(422, str(e))
    except PermissionError as e:
        raise HTTPException(401, str(e))
    return {"id": reg["id"], "estado": "aprobado_simulado", "canal": "simulado", "almacen": reg["almacen"],
            "aviso": "Registrado. No se envió ningún mensaje."}


@app.get("/api/historial")
def historial():
    return avisos.historial()


class _Aplicacion(StaticFiles):
    """Archivos estáticos de una app de una sola página: una ruta que no es archivo (/v2/mi-zona) devuelve index.html."""

    async def get_response(self, path, scope):
        try:
            return await super().get_response(path, scope)
        except ErrorHTTP as e:
            ultimo = path.rsplit("/", 1)[-1]
            # Un recurso que falta sigue siendo 404; las páginas viejas (agricultor.html…) las redirige la app
            if e.status_code != 404 or ("." in ultimo and not ultimo.endswith(".html")):
                raise
            return await super().get_response("index.html", scope)


# Las interfaces van al final para que las rutas /api tengan prioridad.
if FRONT.exists():
    app.mount("/v2", _Aplicacion(directory=FRONT, html=True), name="front")
if MAQUETA.exists():
    app.mount("/diseno", StaticFiles(directory=MAQUETA, html=True), name="maqueta")
if INTERFAZ.exists():
    app.mount("/", StaticFiles(directory=INTERFAZ, html=True), name="interfaz")
