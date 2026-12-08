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
"""
from __future__ import annotations

import re
import threading
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as ErrorHTTP

from app import almacen, avisos

RAIZ = Path(__file__).resolve().parent.parent
INTERFAZ = RAIZ / "prototipo"   # versión en HTML de las cuatro vistas, servida en /v1/ (en / hasta el 7-dic)
MAQUETA = RAIZ / "output" / "diseno" / "v2"   # maqueta IHC de Sophia (6-dic), servida en /diseno/ con la misma API
FRONT = RAIZ / "front" / "dist"   # front del pitch en React (decisión del 8-dic), servido en / con la misma API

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
