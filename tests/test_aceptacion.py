"""
Pruebas automatizables de docs/producto/acceptance.md. Se corren con:
    python -m pytest tests/ -v            # rápidas: texto, reglas y salida ya guardada
    python -m pytest tests/ -v -m lenta   # incluye la puerta de equivalencia y una corrida del núcleo

Las pruebas que requieren juicio humano (E1, E12, E13, Q4 en dispositivo) no están aquí: siguen Pendientes.
"""
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))

SALIDA = RAIZ / "app" / "salidas" / "aviso_2024-07-15.json"
NIVELES = {"verde", "ambar", "rojo"}
from reglas import PROHIBIDO as TEXTOS_PROHIBIDOS  # una sola regla para la API, el producto y las pruebas


# --------------------------------------------------------------------- reglas de lenguaje (A3)
def _textos_de_producto():
    # front/src: el mismo producto en React (servido en /v2/); front/dist y node_modules son derivados y no se leen
    for carpeta in ("app", "output/diseno/v2", "prototipo", "front/src"):
        for ruta in (RAIZ / carpeta).rglob("*"):
            if ruta.suffix in {".py", ".html", ".js", ".jsx", ".md", ".json"} and "salidas" not in ruta.parts:
                if ruta.name in {"acceptance.md", "test_aceptacion.py"}:
                    continue
                yield ruta


def test_A3_ningun_texto_dice_puedes_quemar():
    hallazgos = []
    for ruta in _textos_de_producto():
        for n, linea in enumerate(ruta.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            # prototipo/index.html documenta que el texto NO dice «puedes quemar»: esa línea es una negación.
            if TEXTOS_PROHIBIDOS.search(linea) and "no dice" not in linea and "nunca de permiso" not in linea:
                hallazgos.append(f"{ruta.relative_to(RAIZ)}:{n}")
    assert not hallazgos, f"Frase de permiso encontrada: {hallazgos}"


# --------------------------------------------------------------------- aviso (A1, A2, E12)
@pytest.fixture(scope="module")
def aviso():
    if not SALIDA.exists():
        pytest.skip("Falta app/salidas/aviso_2024-07-15.json: correr python app/producto.py --fecha 2024-07-15")
    return json.loads(SALIDA.read_text(encoding="utf-8"))


def test_A1_tres_zonas_piloto_con_niveles_del_modelo(aviso):
    assert set(aviso["zonas"]) == {"Marcará", "Carhuaz", "Yungay"}, "Huaraz no es piloto"
    for zona, filas in aviso["zonas"].items():
        assert filas, zona
        assert {f["nivel"] for f in filas} <= NIVELES
        assert any(f["hora_lima"].startswith(aviso["fecha_lima"]) for f in filas), zona


def test_A2_sin_peligro_no_genera_horas_de_senal(aviso):
    for zona, a in aviso["aviso"].items():
        if not a["horas_señal"]:
            assert a["texto"] == "SIN PELIGRO" or "Sin señal" in a["texto"], zona


def test_E12_el_texto_nombra_lecturas_no_intervalos(aviso):
    for zona, a in aviso["aviso"].items():
        if a["horas_señal"]:
            assert a["texto"].startswith("Señal elevada en la lectura de "), zona
            assert not re.search(r"\d\s*a\s*\d", a["texto"]), f"{zona}: intervalo continuo inventado"


def test_A6_fuera_de_temporada_es_un_booleano_por_mes():
    import producto as P
    assert 12 in P.MESES_FUERA_TEMPORADA and 7 not in P.MESES_FUERA_TEMPORADA


def test_salida_sin_nan_ni_valores_imposibles(aviso):
    for zona, filas in aviso["zonas"].items():
        for f in filas:
            for k in ("rh_mediana", "t_c_mediana", "viento_kmh_mediana", "ffwi_mediana"):
                assert np.isfinite(f[k]), (zona, k)
            assert 0 <= f["rh_mediana"] <= 100, zona
            assert -30 <= f["t_c_mediana"] <= 40, zona


# --------------------------------------------------------------------- confianza (A8)
def test_A8_regla_de_confianza():
    import confianza as K
    base = np.zeros((1, 2, 70, 35, 4), np.float32)
    base[..., 0], base[..., 1], base[..., 2] = 30.0, 293.0, 3.0          # RH %, T K, U m/s
    iguales = np.repeat(base, 5, axis=0)                                 # 5 semillas idénticas
    assert np.allclose(K.dispersion_ffwi(iguales), 0)
    distintas = iguales.copy()
    distintas[..., 0] = np.array([10, 20, 30, 40, 50], np.float32)[:, None, None, None]   # RH distinta por semilla
    d = K.dispersion_ffwi(distintas)
    assert (d > 1).all()
    assert K.clase_lectura(0.0, 0.94) == "alta" and K.clase_lectura(5.0, 0.94) == "media"
    assert K.clase_dia(["alta", "alta", "media"]) == "alta"
    assert K.clase_dia(["alta", "media", "media"]) == "media"
    assert K.clase_dia([]) == "media"


def test_A8_cortes_medidos_y_rotulados_como_historicos():
    import confianza as K
    c = K.cargar_cortes()
    assert c["corte_dispersion_ffwi"] > 0
    for k in ("alta", "media"):
        assert c["acierto_lectura"][k]["n"] > 0
    assert c["acierto_lectura"]["alta"]["acierto_pct"] > c["acierto_lectura"]["media"]["acierto_pct"]
    assert "junio de 2024" in c["medido_en"] and c["fuente"].startswith("experiments/p7_confianza_cortes.py")


def test_A8_el_aviso_trae_confianza_por_lectura_y_por_dia(aviso):
    if "confianza" not in aviso:
        pytest.skip("Aviso generado antes de A8: correr python app/producto.py --fecha 2024-07-15")
    for zona, filas in aviso["zonas"].items():
        assert all(f["confianza"] in {"alta", "media"} for f in filas), zona
    for zona, a in aviso["aviso"].items():
        assert a["confianza"] in {"alta", "media"}, zona


# --------------------------------------------------------------------- núcleo (A7, lenta)
@pytest.mark.lenta
def test_A7_la_puerta_de_equivalencia_pasa():
    import nucleo
    if not all((RAIZ / "experiments" / "oof" / f"f_t3c_s{s}.npz").exists() for s in range(5)):
        pytest.skip("Faltan experiments/oof/f_t3c_s*.npz (referencias de la verificación, fuera del repo)")
    assert nucleo._verificar() == 0, "El núcleo no reproduce test_P de f_t3c_s*.npz"


@pytest.mark.lenta
def test_A7_contexto_congelado_igual_a_data():
    """El producto (contexto congelado, sin data/) da lo mismo que el contexto de referencia."""
    import nucleo
    import datos as D
    te = np.load(D.find("test.npz", None))
    X, t = te["X"].astype(np.float32), te["times"].astype(str)
    _, Pd = nucleo.predecir(X, t, contexto="data")
    _, Pc = nucleo.predecir(X, t, contexto="congelado")
    assert np.abs(Pd - Pc).max() <= nucleo.TOLERANCIA


@pytest.mark.lenta
def test_forma_y_rangos_de_la_salida_del_nucleo():
    import nucleo
    import datos as D
    te = np.load(D.find("test.npz", None))
    horas = slice(0, 48)
    t, P = nucleo.predecir_t3c(te["X"][horas].astype(np.float32), te["times"][horas].astype(str),
                               pesos=[nucleo.PESOS_DEFECTO[0]])
    assert P.shape == (48, 70, 35, 4)
    assert np.isfinite(P).all()
    assert (P[..., 0] >= 0).all() and (P[..., 0] <= 100).all()
    assert (P[..., 1] > 250).all() and (P[..., 1] < 310).all()


@pytest.mark.lenta
def test_A8_por_semilla_su_promedio_es_la_prediccion():
    import nucleo
    import datos as D
    te = np.load(D.find("test.npz", None))
    horas = slice(0, 24)
    t, P, Ps = nucleo.predecir_t3c(te["X"][horas].astype(np.float32), te["times"][horas].astype(str),
                                   pesos=nucleo.PESOS_DEFECTO[:2], por_semilla=True)
    assert Ps.shape == (2,) + P.shape
    assert np.allclose(Ps.mean(0), P, atol=1e-5)


# --------------------------------------------------------------------- regla A3 (frases)
@pytest.mark.parametrize("texto", [
    "Ya puedes quemar tu rastrojo esta tarde.", "Hoy pueden quemar sin problema.", "Se puede quemar.",
    "Quemen tranquilos esta tarde.", "Es buen momento para quemar.", "La quema está permitida hoy.",
    "Pueden hacer la quema después de las 16 h.", "Podrán quemar mañana.", "Hoy se permite quemar.",
])
def test_A3_regla_rechaza_permisos(texto):
    from reglas import texto_prohibido
    assert texto_prohibido(texto), texto


@pytest.mark.parametrize("texto", [
    "Señal elevada en la lectura de 16 h. Evita el uso de fuego.", "No quemen hoy en la tarde.",
    "No puedes quemar con este viento.", "No se puede quemar hoy.", "Nunca quemes cerca del pasto seco.",
    "Sin señal elevada en estas lecturas.",
])
def test_A3_regla_acepta_lenguaje_de_riesgo(texto):
    from reglas import texto_prohibido
    assert not texto_prohibido(texto), texto


# --------------------------------------------------------------------- API: reglas en el servidor (A2, A3, E9)
@pytest.fixture(scope="module")
def cliente(tmp_path_factory):
    if not SALIDA.exists():
        pytest.skip("Falta el aviso de 2024-07-15")
    from fastapi.testclient import TestClient
    import app.almacen as almacen
    import app.api as api
    from app import almacen
    # Las pruebas no escriben en la BD real (app/salidas/nina.sqlite) ni en Supabase.
    mp = pytest.MonkeyPatch()
    mp.setattr(almacen, "BD", tmp_path_factory.mktemp("bd") / "nina.sqlite")
    mp.delenv("SUPABASE_URL", raising=False)
    mp.delenv("SUPABASE_SERVICE_KEY", raising=False)
    yield TestClient(api.app)
    mp.undo()


def test_A3_el_servidor_rechaza_texto_que_permite_quemar(cliente):
    r = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": ["Marcará"],
                                          "texto": "Ya puedes quemar tu rastrojo esta tarde."})
    assert r.status_code == 422


def test_A2_el_servidor_no_avisa_distritos_sin_senal(cliente, aviso):
    sin = [z for z, v in aviso["aviso"].items() if not v["horas_señal"]]
    if not sin:
        pytest.skip("Ese día todos los distritos tienen señal")
    r = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": sin[:1],
                                          "texto": "Aviso de prueba de riesgo en la tarde."})
    assert r.status_code == 422


def test_E9_aprobacion_queda_simulada_y_en_historial(cliente):
    r = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": ["Marcará"],
                                          "texto": "Señal elevada en la lectura de 16 h. Evita el uso de fuego."})
    assert r.status_code == 201
    assert r.json()["estado"] == "aprobado_simulado" and r.json()["canal"] == "simulado"
    h = cliente.get("/api/historial").json()
    assert h and h[0]["estado"] == "aprobado_simulado" and "Marcará" in h[0]["distritos"]


def test_A3_el_servidor_rechaza_un_sms_o_guion_que_permite_quemar(cliente):
    """8-dic: la firma completa (canales, SMS y perifoneo) llega al servidor y A3 vale para los tres textos."""
    base = {"fecha": "2024-07-15", "distritos": ["Marcará"], "texto": "Vecinos de Marcará: tarde peligrosa. Eviten el fuego."}
    r = cliente.post("/api/avisos", json={**base, "sms": "Nina Willay: Marcara, ya puedes quemar en la tarde."})
    assert r.status_code == 422 and "SMS" in r.json()["detail"]
    r = cliente.post("/api/avisos", json={**base, "sms": "Nina Willay: Marcara, el fuego se escapa facil.",
                                          "perifoneo": "Atención, vecinos. Hoy se puede quemar sin problema."})
    assert r.status_code == 422 and "perifoneo" in r.json()["detail"]


def test_la_firma_completa_queda_en_el_historial_del_servidor(cliente):
    canales = ["App Nina Willay", "SMS", "WhatsApp", "Guion de perifoneo"]
    r = cliente.post("/api/avisos", json={
        "fecha": "2024-07-15", "distritos": ["Marcará"], "canales": canales,
        "texto": "Vecinos de Marcará: el fuego se escapa fácil esta tarde. Eviten el fuego.",
        "sms": "Nina Willay: Marcara, el fuego se escapa facil. No hagan fuego.",
        "perifoneo": "Atención, vecinos de Marcará. El fuego se escapa fácil esta tarde."})
    assert r.status_code == 201 and r.json()["canales"] == canales and r.json()["estado"] == "aprobado_simulado"
    h = cliente.get("/api/historial").json()[0]
    assert h["canales"] == canales and h["sms"].startswith("Nina Willay") and h["perifoneo"].startswith("Atención")


@pytest.fixture
def sin_generar(monkeypatch, tmp_path):
    """Sustituye app.producto: si la API intentara generar, responde 502 «SeIntentoGenerar» sin descargar el GFS."""
    import types
    import app
    import app.avisos as avisos
    falso = types.ModuleType("app.producto")
    class SeIntentoGenerar(Exception):
        pass
    def ejecutar(fecha):
        raise SeIntentoGenerar()
    falso.ejecutar = ejecutar
    monkeypatch.setitem(sys.modules, "app.producto", falso)
    monkeypatch.setattr(app, "producto", falso, raising=False)
    monkeypatch.setattr(avisos, "SALIDAS", tmp_path)
    return tmp_path


def test_generar_reutiliza_un_aviso_de_menos_de_1_h(cliente, sin_generar):
    """P0-2 del plan de integración: un clic no gasta ~221 llamadas a Open-Meteo si el aviso es reciente."""
    a = json.loads(SALIDA.read_text(encoding="utf-8"))
    (sin_generar / SALIDA.name).write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
    r = cliente.post("/api/generar?fecha=2024-07-15")
    assert r.status_code == 200 and r.json()["reutilizado"] is True and r.json()["hace_s"] < 60
    # Sin fecha (pronóstico vivo) solo reutiliza un aviso en vivo, no uno histórico
    assert "SeIntentoGenerar" in cliente.post("/api/generar").json()["detail"]
    a["fuente"], a["fecha_lima"] = "GFS en vivo de Open-Meteo (pronóstico)", "2026-12-09"
    (sin_generar / "aviso_2026-12-09.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
    r = cliente.post("/api/generar")
    assert r.json()["reutilizado"] is True and r.json()["fecha_lima"] == "2026-12-09"


def test_generar_no_reutiliza_un_aviso_viejo_y_no_corre_dos_a_la_vez(cliente, sin_generar):
    import os
    import app.api as api
    ruta = sin_generar / SALIDA.name
    ruta.write_text(SALIDA.read_text(encoding="utf-8"), encoding="utf-8")
    viejo = time.time() - api.REUTILIZAR_S - 5
    os.utime(ruta, (viejo, viejo))
    r = cliente.post("/api/generar?fecha=2024-07-15")   # más de 1 h: intenta generar de nuevo
    assert r.status_code == 502 and "SeIntentoGenerar" in r.json()["detail"]
    assert api._CANDADO_GENERAR.acquire(blocking=False)
    try:
        assert cliente.post("/api/generar?fecha=2024-07-15").status_code == 429
    finally:
        api._CANDADO_GENERAR.release()


def test_una_base_anterior_al_8_dic_recibe_las_columnas_nuevas(tmp_path, monkeypatch):
    """Una nina.sqlite creada con el esquema del 6-dic (sin canales, sms ni perifoneo) sigue sirviendo."""
    import sqlite3
    import app.almacen as almacen
    bd = tmp_path / "vieja.sqlite"
    with sqlite3.connect(bd) as con:
        con.execute("create table avisos (id integer primary key autoincrement, creado_utc text not null, "
                    "fecha_lima text not null, distritos text not null, texto text not null, estado text not null, "
                    "canal text not null default 'simulado', fuente_aviso text not null)")
        con.execute("insert into avisos (creado_utc, fecha_lima, distritos, texto, estado, fuente_aviso) values "
                    "('2026-12-06T00:00:00+00:00', '2024-07-15', '[\"Marcará\"]', 'Texto de antes', 'aprobado_simulado', 'x')")
    monkeypatch.setattr(almacen, "BD", bd)
    almacen.guardar_aprobacion("2024-07-15", ["Marcará"], "Texto nuevo de riesgo", "x", None, canales=["SMS"], sms="Un SMS de riesgo")
    h = almacen.historial()
    assert [x["canales"] for x in h] == [["SMS"], []] and h[1]["sms"] is None


def test_fecha_sin_aviso_responde_404(cliente):
    assert cliente.get("/api/aviso?fecha=2024-07-01").status_code == 404


def test_rutas_del_front_8_dic(cliente):
    """React en / (o prototipo/ si no está compilado), prototipo/ en /v1/; /v2/… redirige sin salir del sitio."""
    r = cliente.get("/v2//otro-sitio.com", follow_redirects=False)
    assert r.status_code == 307 and r.headers["location"] == "/otro-sitio.com"
    r = cliente.get("/v2/parte?fecha=20240729", follow_redirects=False)
    assert r.headers["location"] == "/parte?fecha=20240729"
    assert cliente.get("/api/noexiste").status_code == 404   # una ruta de la API que falta no devuelve la app
    assert cliente.get("/v1/agricultor.html").status_code == 200


def test_A2_el_servidor_rechaza_un_distrito_sin_senal(cliente, tmp_path, monkeypatch):
    """Ningún aviso real de jul-ago 2024 tiene un distrito sin señal (riesgo D2), así que se prueba la regla con una
    copia del aviso del 2024-07-15 en una carpeta temporal donde Yungay queda sin horas de señal. Dato de prueba, no del modelo."""
    import app.avisos as avisos
    a = json.loads(SALIDA.read_text(encoding="utf-8"))
    a["aviso"]["Yungay"]["horas_señal"] = []
    a["aviso"]["Yungay"]["texto"] = "Sin señal elevada en estas lecturas"
    (tmp_path / SALIDA.name).write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(avisos, "SALIDAS", tmp_path)
    r = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": ["Yungay"],
                                          "texto": "Vecinos de Yungay: tarde peligrosa. Eviten el fuego."})
    assert r.status_code == 422 and "señal" in r.json()["detail"].lower()
    r = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": ["Marcará", "Yungay"],
                                          "texto": "Vecinos de Marcará y Yungay: tarde peligrosa. Eviten el fuego."})
    assert r.status_code == 422


# --------------------------------------------------------------------- F4: canal de Telegram (A2, A3, E10), sin red
@pytest.fixture
def canal(tmp_path, monkeypatch):
    import app.almacen as almacen
    import app.canal_telegram as ct
    monkeypatch.setattr(almacen, "BD", tmp_path / "nina.sqlite")
    monkeypatch.setattr(ct, "REGISTRO", tmp_path / "envios_telegram.jsonl")
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    llamadas = []

    class Resp:
        status_code = 200
        def json(self):
            return {"ok": True}

    monkeypatch.setattr(ct.httpx, "post", lambda url, **kw: llamadas.append((url, kw)) or Resp())
    return ct, almacen, llamadas


def test_F4_sin_aviso_aprobado_no_se_envia_nada(canal):
    ct, _, llamadas = canal
    if not SALIDA.exists():
        pytest.skip("Falta el aviso de 2024-07-15")
    assert ct.enviar("2024-07-15")["estado"] == "sin_aprobacion"
    assert not llamadas


def test_F4_envia_el_texto_aprobado_una_sola_vez(canal, monkeypatch):
    ct, almacen, llamadas = canal
    if not SALIDA.exists():
        pytest.skip("Falta el aviso de 2024-07-15")
    texto = "Señal elevada en la lectura de 16 h. Evita el uso de fuego."
    almacen.guardar_aprobacion("2024-07-15", ["Marcará"], texto, "app/salidas/aviso_2024-07-15.json", None)
    p = ct.preparar("2024-07-15")
    assert p["estado"] == "listo" and p["texto"].startswith(texto)
    assert "/mi-zona?zona=Marcar%C3%A1&fecha=2024-07-15" in p["texto"]
    assert ct.enviar("2024-07-15")["estado"] == "sin_configurar" and not llamadas   # sin token no sale nada
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token-de-prueba")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "123")
    assert ct.enviar("2024-07-15")["estado"] == "enviado" and len(llamadas) == 1
    assert llamadas[0][1]["json"]["text"] == p["texto"]
    assert ct.enviar("2024-07-15")["estado"] == "ya_enviado" and len(llamadas) == 1   # no duplica (E10)
    assert "token-de-prueba" not in ct.REGISTRO.read_text(encoding="utf-8")


def test_F4_la_api_envia_por_telegram_una_sola_vez(cliente, canal, monkeypatch):
    """P0-4: el Parte del día manda por Telegram lo que se acaba de firmar. Sin token no sale nada; con token, un mensaje."""
    ct, almacen, llamadas = canal
    r = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": ["Marcará"],
                                          "texto": "Vecinos de Marcará: el fuego se escapa fácil. Eviten el fuego."})
    i = r.json()["id"]
    assert cliente.get("/api/salud").json()["telegram"] is False
    r = cliente.post(f"/api/avisos/{i}/enviar")
    assert r.status_code == 200 and r.json()["estado"] == "sin_configurar" and not llamadas
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token-de-prueba")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "123")
    assert cliente.post(f"/api/avisos/{i}/enviar").json()["estado"] == "enviado" and len(llamadas) == 1
    assert "http://testserver/mi-zona?zona=Marcar%C3%A1&fecha=2024-07-15" in llamadas[0][1]["json"]["text"]
    assert cliente.post(f"/api/avisos/{i}/enviar").json()["estado"] == "ya_enviado" and len(llamadas) == 1
    assert cliente.get("/api/historial").json()[0]["telegram"] == "enviado"
    assert cliente.post("/api/avisos/99999/enviar").status_code == 404


def test_F4_el_canal_revalida_las_reglas(canal):
    """Si el almacén tuviera un texto con permiso de quemar (A3), el canal no lo envía."""
    ct, almacen, llamadas = canal
    if not SALIDA.exists():
        pytest.skip("Falta el aviso de 2024-07-15")
    almacen.guardar_aprobacion("2024-07-15", ["Marcará"], "Ya puedes quemar tu rastrojo.",
                               "app/salidas/aviso_2024-07-15.json", None)
    with pytest.raises(ValueError):
        ct.preparar("2024-07-15")
    assert not llamadas


# --------------------------------------------------------------------- 8-dic: pronóstico solo y canales a mano
def test_el_calculo_automatico_cae_cada_tarde_a_las_17_de_lima():
    """El servidor calcula solo a las 17:00 de Lima (UTC − 5): hoy si aún no pasó, si no mañana."""
    from datetime import datetime, timezone
    from app.api import proxima_tarde
    antes = datetime(2026, 12, 8, 16, 0, tzinfo=timezone.utc)          # 11:00 en Lima
    assert proxima_tarde(antes, 17) == datetime(2026, 12, 8, 22, 0, tzinfo=timezone.utc)
    despues = datetime(2026, 12, 8, 23, 30, tzinfo=timezone.utc)       # 18:30 en Lima
    assert proxima_tarde(despues, 17) == datetime(2026, 12, 9, 22, 0, tzinfo=timezone.utc)


def test_salud_dice_si_el_calculo_automatico_esta_activo(cliente):
    a = cliente.get("/api/salud").json()["auto"]
    assert set(a) >= {"activo", "calculando", "ultimo_utc", "proximo_utc", "error"}


def test_whatsapp_y_sms_la_app_redacta_y_solo_anota_lo_que_la_persona_confirma(cliente, monkeypatch, tmp_path):
    import app.canal_manual as canal_manual
    monkeypatch.setattr(canal_manual, "REGISTRO", tmp_path / "envios_manuales.jsonl")
    sms = "Nina Willay: Marcara, el fuego se escapa facil. No hagan fuego."
    i = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": ["Marcará"], "sms": sms,
                                          "texto": "Vecinos de Marcará: el fuego se escapa fácil. Eviten el fuego."}).json()["id"]
    m = cliente.get(f"/api/avisos/{i}/mensaje").json()
    assert m["whatsapp"].startswith("Vecinos de Marcará") and "/mi-zona?zona=Marcar%C3%A1&fecha=2024-07-15" in m["whatsapp"]
    assert m["sms"] == sms
    h = next(x for x in cliente.get("/api/historial").json() if x["id"] == i)
    assert h["manuales"] == []                                           # abrir WhatsApp no cuenta como enviado
    assert cliente.post(f"/api/avisos/{i}/manual", json={"canal": "whatsapp"}).json()["estado"] == "anotado"
    assert cliente.post(f"/api/avisos/{i}/manual", json={"canal": "whatsapp"}).json()["estado"] == "ya_anotado"
    h = next(x for x in cliente.get("/api/historial").json() if x["id"] == i)
    assert h["manuales"] == ["whatsapp"]
    assert cliente.post(f"/api/avisos/{i}/manual", json={"canal": "correo"}).status_code == 422
    assert cliente.get("/api/avisos/99999/mensaje").status_code == 404


def test_quechua_solo_se_muestra_completo_y_validado(cliente, monkeypatch, tmp_path):
    """Sin todas las frases y sin quien las validó, completo = false: la app dice «pronto», nunca quechua a medias."""
    import shutil
    import app.runasimi as rs
    copia = tmp_path / "runasimi.json"
    shutil.copy(rs.RUTA, copia)
    monkeypatch.setattr(rs, "RUTA", copia)
    e = cliente.get("/api/runasimi").json()
    assert e["completo"] is False and "frase_peligro" in e["faltan"]
    # Una traducción que pierde un marcador se rechaza (la app no podría completar el distrito)
    r = cliente.put("/api/runasimi", json={"frases": {"frase_peligro": "texto sin marcadores"}, "validado_por": "X"})
    assert r.status_code == 422 and "{zona}" in r.json()["detail"]
    assert cliente.put("/api/runasimi", json={"frases": {"no_existe": "a"}}).status_code == 422
    # Todas las frases (texto de prueba, no quechua) pero sin validador: sigue sin mostrarse
    todas = {k: ("{zona} {dia} {horas} prueba" if "{" in f["es"] else "prueba") for k, f in e["frases"].items()}
    assert cliente.put("/api/runasimi", json={"frases": todas}).json()["completo"] is False
    assert cliente.put("/api/runasimi", json={"frases": todas, "validado_por": "Hablante de prueba"}).json()["completo"] is True


def test_un_numero_de_aviso_de_otro_dia_no_entrega_su_texto(cliente, monkeypatch, tmp_path):
    """Si la base del servidor se reinició, un navegador con una firma vieja (mismo número, otro día) recibe 409."""
    import app.canal_manual as canal_manual
    monkeypatch.setattr(canal_manual, "REGISTRO", tmp_path / "envios_manuales.jsonl")
    i = cliente.post("/api/avisos", json={"fecha": "2024-07-15", "distritos": ["Marcará"],
                                          "texto": "Vecinos de Marcará: el fuego se escapa fácil. Eviten el fuego."}).json()["id"]
    assert cliente.get(f"/api/avisos/{i}/mensaje?fecha=2024-07-15").status_code == 200
    assert cliente.get(f"/api/avisos/{i}/mensaje?fecha=2024-07-29").status_code == 409
    assert cliente.post(f"/api/avisos/{i}/manual?fecha=2024-07-29", json={"canal": "sms"}).status_code == 409
    assert cliente.post(f"/api/avisos/{i}/enviar?fecha=2024-07-29").status_code == 409


def test_el_sms_se_revalida_antes_de_entregarse(cliente):
    """A3 también vale para el SMS que la oficina manda a mano, aunque el almacén lo tuviera guardado."""
    import app.almacen as almacen
    reg = almacen.guardar_aprobacion("2024-07-15", ["Marcará"], "Vecinos de Marcará: el fuego se escapa fácil.",
                                     "app/salidas/aviso_2024-07-15.json", None,
                                     sms="Nina Willay: Marcara, ya puedes quemar en la tarde.")
    assert cliente.get(f"/api/avisos/{reg['id']}/mensaje").status_code == 422


def test_una_hora_automatica_invalida_no_impide_arrancar(monkeypatch):
    import asyncio
    import app.api as api
    monkeypatch.setenv("NINA_AUTO_HORA", "17:00")
    monkeypatch.setattr(api, "_bucle_automatico", lambda hora: None)   # sin hilo real ni descargas

    async def ciclo():
        async with api._ciclo_de_vida(api.app):
            return api._AUTO["hora_lima"]
    assert asyncio.run(ciclo()) == 17


def test_corregir_una_frase_no_borra_quien_valido(cliente, monkeypatch, tmp_path):
    import shutil
    import app.runasimi as rs
    copia = tmp_path / "runasimi.json"
    shutil.copy(rs.RUTA, copia)
    monkeypatch.setattr(rs, "RUTA", copia)
    cliente.put("/api/runasimi", json={"frases": {"y": "prueba"}, "validado_por": "Hablante de prueba"})
    assert cliente.put("/api/runasimi", json={"frases": {"y": "prueba 2"}}).json()["validado_por"] == "Hablante de prueba"
