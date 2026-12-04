import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import numpy as np

from app.servidor import Producto, handler


class ProductoWebTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        Y = np.zeros((3, 2, 2, 4))
        Y[..., 0], Y[..., 1], Y[..., 2] = 60, 271.15, 3
        np.savez(root / "maps.npz", Y=Y, times=["2024062411", "2024062412", "2024062413"])
        np.savez(root / "static.npz", wrf_lats=[-10., -9.], wrf_lons=[-78., -77.], dem=np.full((2, 2), 3500.))
        catalog = {"fuente": "https://escale.minedu.gob.pe/listadosrie/", "fecha_padron": "2026-11-25",
                   "advertencia": "Prueba", "escuelas": [{"id": "001-0", "nombre": "Escuela de prueba",
                   "lat": -9., "lon": -77., "altura_m": None}]}
        (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
        self.records = root / "feedback.jsonl"
        self.product = Producto(root / "maps.npz", root / "static.npz", root / "catalog.json", registros_path=self.records)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler(self.product))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def get(self, path):
        with urlopen(self.base + path, timeout=5) as response:
            return json.load(response)

    def post(self, origin):
        body = {"escuela_id": "001-0", "fecha": "2024-06-24", "escarcha": "si", "horario": "sin_registro"}
        return urlopen(Request(self.base + "/api/observacion", data=json.dumps(body).encode(),
                               headers={"Origin": origin, "Content-Type": "application/json"}), timeout=5)

    def test_fuente_historica_y_horario_no_calibrado(self):
        result = self.get("/api/consulta?escuela=001-0&fecha=2024-06-24")
        self.assertEqual(result["modo"], "referencia_historica")
        self.assertTrue(result["aviso_simulado"])
        self.assertIsNone(result["decision_horario"]["retraso_minutos"])
        self.assertEqual(result["ajuste_altura_c"], 0)
        self.assertEqual(result["horas"][0]["temperatura_escuela_estimada_c"], -2)

    def test_mapas_del_modelo_pasados_se_marcan_para_simulacion(self):
        self.product.fuente = "modelo"
        self.product.modelo_id = "#17"
        result = self.get("/api/consulta?escuela=001-0&fecha=2024-06-24")
        self.assertTrue(result["aviso_simulado"])

    def test_resumen_consistente(self):
        summary = self.get("/api/resumen?fecha=2024-06-24")
        self.assertEqual(summary["escuelas"][0]["minima_c"], -2)
        self.assertEqual(summary["estado_recomendacion"], "pendiente_calibracion")

    def test_fecha_incompleta_rechazada(self):
        with self.assertRaises(HTTPError) as raised:
            self.get("/api/consulta?escuela=001-0&fecha=2024-06-25")
        self.assertEqual(raised.exception.code, 400)

    def test_no_sirve_archivos_del_repositorio(self):
        with self.assertRaises(HTTPError) as raised:
            self.get("/../data/train.npz")
        self.assertEqual(raised.exception.code, 404)

    def test_registro_local_separado_del_entrenamiento(self):
        with self.post(self.base) as response:
            self.assertTrue(json.load(response)["guardado"])
        record = json.loads(self.records.read_text(encoding="utf-8"))
        self.assertEqual(record["uso"], "verificacion_no_entrenamiento")
        self.assertEqual(record["fuente_consulta"], "wrf-referencia")

    def test_rechaza_escritura_desde_otro_origen(self):
        with self.assertRaises(HTTPError) as raised:
            self.post("https://otro-sitio.example")
        self.assertEqual(raised.exception.code, 403)
        self.assertFalse(self.records.exists())


if __name__ == "__main__":
    unittest.main()
