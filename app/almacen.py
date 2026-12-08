"""
Almacén de avisos aprobados. Dos implementaciones con la misma interfaz:
  - SQLite local (por defecto): app/salidas/nina.sqlite, esquema en app/esquema_sqlite.sql
  - Supabase (si hay SUPABASE_URL y SUPABASE_SERVICE_KEY): REST de PostgREST con la clave de servicio,
    que solo vive en el servidor. Las filas las protege RLS (supabase/migrations/20261206180500_init.sql).
Autenticación del operador: validate_operador(token) consulta /auth/v1/user. Sin Supabase no hay login
(modo local de desarrollo) y la aprobación queda marcada como local.
"""
from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parent.parent
SALIDAS = RAIZ / "app" / "salidas"
BD = SALIDAS / "nina.sqlite"
ESQUEMA = RAIZ / "app" / "esquema_sqlite.sql"
COLUMNAS_8_DIC = (("canales", "text not null default '[]'"), ("sms", "text"), ("perifoneo", "text"))


def _url() -> str | None:
    return os.environ.get("SUPABASE_URL", "").rstrip("/") or None


def _clave() -> str | None:
    return os.environ.get("SUPABASE_SERVICE_KEY") or None


def supabase_activo() -> bool:
    return bool(_url() and _clave())


def _cabeceras_servicio() -> dict:
    return {"apikey": _clave(), "Authorization": f"Bearer {_clave()}"}


def validate_operador(token: str | None) -> dict | None:
    """Devuelve {'id', 'email'} si el token es de un usuario de Supabase Auth; None si no."""
    if not supabase_activo() or not token:
        return None
    r = httpx.get(f"{_url()}/auth/v1/user", headers={"apikey": _clave(), "Authorization": f"Bearer {token}"}, timeout=10)
    if r.status_code != 200:
        return None
    u = r.json()
    return {"id": u["id"], "email": u.get("email")}


def login_operador(correo: str, contrasena: str) -> str | None:
    """Inicio de sesión con correo y contraseña en Supabase Auth. Devuelve el access_token."""
    if not supabase_activo():
        return None
    r = httpx.post(f"{_url()}/auth/v1/token?grant_type=password", headers={"apikey": _clave()},
                   json={"email": correo, "password": contrasena}, timeout=10)
    return r.json().get("access_token") if r.status_code == 200 else None


# ------------------------------------------------------------------ SQLite
def _sqlite() -> sqlite3.Connection:
    SALIDAS.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(BD)
    con.row_factory = sqlite3.Row
    con.executescript(ESQUEMA.read_text(encoding="utf-8"))
    # «create table if not exists» no agrega columnas a una base que ya existe: se agregan las que falten (8-dic)
    hay = {f["name"] for f in con.execute("pragma table_info(avisos)")}
    for col, tipo in COLUMNAS_8_DIC:
        if col not in hay:
            con.execute(f"alter table avisos add column {col} {tipo}")
    return con


def _guardar_sqlite(fila: dict) -> int:
    with _sqlite() as con:
        cur = con.execute(
            "insert into avisos (creado_utc, fecha_lima, distritos, texto, estado, canal, fuente_aviso, canales, sms, perifoneo) "
            "values (?,?,?,?,?,?,?,?,?,?)",
            (fila["creado_utc"], fila["fecha_lima"], json.dumps(fila["distritos"], ensure_ascii=False),
             fila["texto"], fila["estado"], fila["canal"], fila["fuente_aviso"],
             json.dumps(fila["canales"], ensure_ascii=False), fila["sms"], fila["perifoneo"]))
        con.commit()
        return cur.lastrowid


def _historial_sqlite() -> list[dict]:
    with _sqlite() as con:
        filas = con.execute("select * from avisos order by id desc").fetchall()
    return [{**dict(f), "distritos": json.loads(f["distritos"]), "canales": json.loads(f["canales"] or "[]")} for f in filas]


# ------------------------------------------------------------------ Supabase
def _guardar_supabase(fila: dict, operador_id: str) -> int:
    # La migración de Supabase (6-dic) no tiene canales, sms ni perifoneo: el 8-dic se decidió desplegar sin Supabase.
    # Si se retoma, hace falta una migración con esas columnas; mientras tanto no se mandan (PostgREST las rechazaría).
    cuerpo = {**{k: v for k, v in fila.items() if k not in ("canales", "sms", "perifoneo")}, "operador": operador_id}
    r = httpx.post(f"{_url()}/rest/v1/avisos", headers={**_cabeceras_servicio(), "Prefer": "return=representation"},
                   json=cuerpo, timeout=15)
    r.raise_for_status()
    return r.json()[0]["id"]


def _historial_supabase() -> list[dict]:
    r = httpx.get(f"{_url()}/rest/v1/avisos?select=*&order=id.desc", headers=_cabeceras_servicio(), timeout=15)
    r.raise_for_status()
    return r.json()


# ------------------------------------------------------------------ interfaz pública del módulo
def guardar_aprobacion(fecha_lima: str, distritos: list[str], texto: str, fuente_aviso: str,
                       operador_id: str | None, canales: list[str] | None = None, sms: str | None = None,
                       perifoneo: str | None = None) -> dict:
    fila = {"creado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "fecha_lima": fecha_lima,
            "distritos": distritos, "texto": texto, "estado": "aprobado_simulado",
            "canal": "simulado", "fuente_aviso": fuente_aviso,
            "canales": list(canales or []), "sms": sms, "perifoneo": perifoneo}
    if supabase_activo():
        if not operador_id:
            raise PermissionError("Falta el token del operador")
        return {"id": _guardar_supabase(fila, operador_id), "almacen": "supabase", **fila}
    return {"id": _guardar_sqlite(fila), "almacen": "sqlite", **fila}


def historial() -> list[dict]:
    return _historial_supabase() if supabase_activo() else _historial_sqlite()
