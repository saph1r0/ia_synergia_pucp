"""Verifica horas locales, geografía y bloqueo de recomendaciones sin calibrar."""
import unittest

import numpy as np

from app.qasa import consultar


class ConsultaEscolarTests(unittest.TestCase):
    def setUp(self):
        self.static = {"wrf_lats": np.array([-10., -9.]), "wrf_lons": np.array([-78., -77.]),
                       "dem": np.full((2, 2), 3500.)}
        self.Y = np.zeros((3, 2, 2, 4))
        self.Y[..., 0] = 65
        self.Y[..., 1] = 273.15
        self.Y[..., 2] = 3
        self.Y[..., 3] = 4
        self.times = ["2024062411", "2024062412", "2024062413"]

    def query(self, **kw):
        opts = dict(nombre="Punto de prueba", lat=-9., lon=-77., altura=3800, fecha="2024-06-24")
        opts.update(kw)
        return consultar(self.Y, self.times, self.static, **opts)

    def test_utc_geografia_altura_y_viento(self):
        self.Y[1, 1, 1, 1] -= 2
        q = self.query()
        self.assertEqual(q["celda"]["fila"], 1)
        self.assertEqual(q["horas"][0]["hora_local"], "2024-06-24T06:00:00-05:00")
        self.assertEqual(q["horas"][1]["temperatura_escuela_estimada_c"], -3.26)
        self.assertEqual(q["horas"][0]["viento_m_s"], 5)
        self.assertEqual(q["horas"][1]["temperatura_min_entorno_c"], -2)
        self.assertIsNone(q["decision_horario"]["retraso_minutos"])
        self.assertIn("REFERENCIA HISTÓRICA", q["mensaje"])

    def test_primera_manana_completa(self):
        self.assertEqual(self.query(fecha=None)["fecha_local"], "2024-06-24")

    def test_no_extrapola_fuera_del_dominio(self):
        with self.assertRaisesRegex(ValueError, "fuera del dominio"):
            self.query(lat=-8.)

    def test_falta_una_hora(self):
        self.times[-1] = "2024062414"
        with self.assertRaisesRegex(ValueError, "Faltan datos"):
            self.query()

    def test_no_confunde_celsius_con_kelvin(self):
        self.Y[..., 1] = -3
        with self.assertRaisesRegex(ValueError, "kelvin"):
            self.query()

    def test_modelo_requiere_identidad(self):
        with self.assertRaisesRegex(ValueError, "modelo-id"):
            self.query(fuente="modelo")

    def test_nan_se_rechaza(self):
        self.Y[0, 0, 0, 1] = np.nan
        with self.assertRaisesRegex(ValueError, "NaN"):
            self.query()


if __name__ == "__main__":
    unittest.main()
