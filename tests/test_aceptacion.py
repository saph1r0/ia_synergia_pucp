"""
Pruebas automatizables de docs/producto/acceptance.md. Se corren con:
    python -m pytest tests/ -v            # rápidas: texto, reglas y salida ya guardada
    python -m pytest tests/ -v -m lenta   # incluye la puerta de equivalencia y una corrida del núcleo

Las pruebas que requieren juicio humano (E1, E12, E13, Q4 en dispositivo) no están aquí: siguen Pendientes.
"""
import json
import re
import sys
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


# --------------------------------------------------------------------- núcleo (A7, lenta)
@pytest.mark.lenta
def test_A7_la_puerta_de_equivalencia_pasa():
    import nucleo
    faltan = [s for s in range(5) if not (RAIZ / "experiments" / "oof" / f"f_t3c_s{s}.npz").exists()]
    if faltan:
        pytest.skip(f"Faltan las referencias experiments/oof/f_t3c_s{faltan}.npz en esta máquina (ver experiments/logs/nucleo_a7_local.txt)")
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


# --------------------------------------------------------------------- API: reglas en el servidor (A2, A3, E9)
@pytest.fixture(scope="module")
def cliente(tmp_path_factory):
    if not SALIDA.exists():
        pytest.skip("Falta el aviso de 2024-07-15")
    from fastapi.testclient import TestClient
    import app.almacen as almacen
    import app.api as api
    # Las pruebas escriben en una base temporal: el historial de la demo (app/salidas/nina.sqlite) no se toca.
    viejo, almacen.BD = almacen.BD, tmp_path_factory.mktemp("bd") / "nina.sqlite"
    yield TestClient(api.app)
    almacen.BD = viejo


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
