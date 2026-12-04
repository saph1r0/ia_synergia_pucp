"""Interfaz local de Qasa. Arranca con python -m app.servidor."""
import argparse
import hashlib
import json
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np

from app.qasa import ROOT, consultar, hora_local

WEB = Path(__file__).resolve().parent / "web"
HORA_PERU = timezone(timedelta(hours=-5))


class Producto:
    def __init__(self, mapas, static, catalogo, fuente="wrf-referencia", modelo_id=None,
                 registros_path=None):
        if fuente == "modelo" and not modelo_id:
            raise ValueError("--modelo-id es obligatorio para mapas de modelo")
        with np.load(mapas, allow_pickle=False) as archive:
            self.Y, self.times = archive["Y"], archive["times"]
        with np.load(static, allow_pickle=False) as archive:
            self.static = {k: archive[k] for k in ("wrf_lats", "wrf_lons", "dem")}
        self.catalogo = json.loads(Path(catalogo).read_text(encoding="utf-8"))
        self.escuelas = {s["id"]: s for s in self.catalogo["escuelas"]}
        if not self.escuelas or len(self.escuelas) != len(self.catalogo["escuelas"]):
            raise ValueError("El catálogo debe tener escuelas con identificadores únicos")
        self.fuente, self.modelo_id = fuente, modelo_id
        days = {}
        for time in self.times:
            d = hora_local(time)
            days.setdefault(d.date().isoformat(), set()).add(d.hour)
        self.fechas = sorted(day for day, hours in days.items() if hours >= {6, 7, 8})
        if not self.fechas:
            raise ValueError("Los mapas no tienen mañanas completas de 06 a 08 h locales")
        self.registros_path = registros_path or ROOT / "app/salidas/retroalimentacion.jsonl"
        self.lock = threading.Lock()

    def inicio(self):
        now = datetime.now(HORA_PERU)
        tomorrow = (now.date() + timedelta(days=1)).isoformat()
        if self.fuente == "modelo":
            default_date = next((date for date in self.fechas if date >= tomorrow), self.fechas[-1])
        else:
            default_date = "2024-06-24" if "2024-06-24" in self.fechas else self.fechas[-1]
        return {"escuelas": list(self.escuelas.values()), "fechas": self.fechas,
                "fecha_inicial": default_date,
                "fuente": self.fuente, "modelo_id": self.modelo_id,
                "fuente_escuelas": self.catalogo["fuente"],
                "fecha_padron": self.catalogo["fecha_padron"],
                "advertencia_catalogo": self.catalogo["advertencia"],
                "dominio": {"sur": float(self.static["wrf_lats"].min()),
                            "norte": float(self.static["wrf_lats"].max()),
                            "oeste": float(self.static["wrf_lons"].min()),
                            "este": float(self.static["wrf_lons"].max())}}

    def consulta(self, escuela_id, fecha):
        if escuela_id not in self.escuelas:
            raise ValueError("Escuela no encontrada")
        if fecha not in self.fechas:
            raise ValueError("La fecha no tiene las tres horas requeridas")
        school = self.escuelas[escuela_id]
        result = consultar(self.Y, self.times, self.static, nombre=school["nombre"],
                           lat=school["lat"], lon=school["lon"], altura=school["altura_m"],
                           fecha=fecha, fuente=self.fuente, modelo_id=self.modelo_id)
        result["escuela"].update(school)
        start = datetime.fromisoformat(f"{fecha}T06:00:00-05:00")
        result["aviso_simulado"] = self.fuente != "modelo" or start <= datetime.now(HORA_PERU)
        result["consulta_id"] = hashlib.sha256(
            f"{escuela_id}|{fecha}|{self.fuente}|{self.modelo_id}".encode()).hexdigest()[:16]
        return result

    def resumen(self, fecha):
        rows = []
        for school in self.escuelas.values():
            result = self.consulta(school["id"], fecha)
            rows.append({**school,
                         "minima_c": min(h["temperatura_escuela_estimada_c"] for h in result["horas"]),
                         "viento_max_m_s": max(h["viento_m_s"] for h in result["horas"])})
        return {"fecha_local": fecha, "fuente": self.fuente,
                "estado_recomendacion": "pendiente_calibracion",
                "escuelas": sorted(rows, key=lambda s: s["minima_c"])}

    def registrar(self, body):
        school, fecha = body.get("escuela_id"), body.get("fecha")
        result = self.consulta(school, fecha)
        frost = body.get("escarcha")
        schedule = body.get("horario")
        if frost not in ("si", "no", "sin_registro") or schedule not in ("habitual", "retrasado", "sin_registro"):
            raise ValueError("Respuesta de observación no válida")
        if frost == schedule == "sin_registro":
            raise ValueError("Selecciona al menos una observación")
        record = {"consulta_id": result["consulta_id"], "escuela_id": school,
                  "fecha_local": fecha, "fuente_consulta": self.fuente,
                  "escarcha": frost, "horario": schedule,
                  "tipo": "declaracion_usuario_no_verificada", "uso": "verificacion_no_entrenamiento",
                  "registrado_utc": datetime.now(timezone.utc).isoformat()}
        with self.lock:
            self.registros_path.parent.mkdir(parents=True, exist_ok=True)
            with self.registros_path.open("a", encoding="utf-8") as file:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")
        return {"guardado": True, "consulta_id": record["consulta_id"]}


def handler(producto):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def respond(self, status, body, kind="application/json; charset=utf-8"):
            raw = json.dumps(body, ensure_ascii=False).encode() if isinstance(body, (dict, list)) else body
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; "
                             "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            parsed = urlparse(self.path)
            query = parse_qs(parsed.query)
            try:
                if parsed.path == "/api/inicio":
                    return self.respond(200, producto.inicio())
                if parsed.path == "/api/consulta":
                    return self.respond(200, producto.consulta(query.get("escuela", [""])[0], query.get("fecha", [""])[0]))
                if parsed.path == "/api/resumen":
                    return self.respond(200, producto.resumen(query.get("fecha", [""])[0]))
                pages = {"/": ("index.html", "text/html; charset=utf-8"),
                         "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                         "/styles.css": ("styles.css", "text/css; charset=utf-8")}
                if parsed.path not in pages:
                    return self.respond(404, {"error": "Recurso no encontrado"})
                name, kind = pages[parsed.path]
                return self.respond(200, (WEB / name).read_bytes(), kind)
            except (ValueError, KeyError) as error:
                return self.respond(400, {"error": str(error)})

        def do_POST(self):
            if urlparse(self.path).path != "/api/observacion":
                return self.respond(404, {"error": "Recurso no encontrado"})
            # Solo formularios del propio origen local pueden escribir observaciones.
            expected = {f"http://127.0.0.1:{self.server.server_port}", f"http://localhost:{self.server.server_port}"}
            if self.headers.get("Origin") not in expected:
                return self.respond(403, {"error": "Origen no permitido"})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 2048:
                    raise ValueError("Tamaño de solicitud no válido")
                body = json.loads(self.rfile.read(size))
                if not isinstance(body, dict):
                    raise ValueError("Se espera un objeto JSON")
                return self.respond(200, producto.registrar(body))
            except (ValueError, KeyError, TypeError) as error:
                return self.respond(400, {"error": str(error)})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mapas", type=Path, default=ROOT / "data/train.npz")
    parser.add_argument("--static", type=Path, default=ROOT / "data/static.npz")
    parser.add_argument("--catalogo", type=Path, default=ROOT / "app/catalogo_escuelas.json")
    parser.add_argument("--fuente", choices=["wrf-referencia", "modelo"], default="wrf-referencia")
    parser.add_argument("--modelo-id")
    parser.add_argument("--puerto", type=int, default=8765)
    args = parser.parse_args()
    try:
        producto = Producto(args.mapas, args.static, args.catalogo, args.fuente, args.modelo_id)
        server = ThreadingHTTPServer(("127.0.0.1", args.puerto), handler(producto))
    except (ValueError, KeyError, OSError) as error:
        parser.exit(2, f"No se pudo iniciar Qasa: {error}\n")
    print(f"Qasa disponible en http://127.0.0.1:{server.server_port} · fuente {args.fuente}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
