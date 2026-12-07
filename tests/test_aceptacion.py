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
    for carpeta in ("app", "output/diseno/v2", "prototipo"):
        for ruta in (RAIZ / carpeta).rglob("*"):
            if ruta.suffix in {".py", ".html", ".js", ".md", ".json"} and "salidas" not in ruta.parts:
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


def test_fecha_sin_aviso_responde_404(cliente):
    assert cliente.get("/api/aviso?fecha=2024-07-01").status_code == 404
