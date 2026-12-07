"""
Semáforo de peligro de quema: índice FFWI (Fosberg), cortes de nivel y lectura por zona piloto.

Es la única fuente de estas reglas. Los scripts de experimentos (experiments/p1_decision_quema.py,
experiments/p2_zonas_piloto.py) y el producto (app/producto.py) las importan de aquí, para que
calibrar los umbrales (D2) toque un solo módulo.
"""
from __future__ import annotations

import numpy as np

# Cortes de FFWI para verde / ámbar / rojo. Ilustrativos: D2, sin calibrar (ver REPORTE_PRODUCTO.md).
UMBRALES_FFWI = (20.0, 40.0)

# Coordenadas aproximadas (lat, lon) de cada pueblo [POR VERIFICAR]
ZONAS = {
    "Marcará": (-9.32, -77.60),
    "Carhuaz": (-9.28, -77.65),
    "Yungay": (-9.14, -77.75),
    "Huaraz": (-9.53, -77.53),
}
RADIO = 0.06  # grados (~6–7 km): caja alrededor de cada pueblo


def ffwi(rh, t_k, u, v):
    """Fosberg FFWI con T en K, RH en %, viento en m/s (sostenido, sin ráfagas)."""
    h = np.clip(rh, 0, 100)
    tf = (t_k - 273.15) * 9 / 5 + 32
    m = np.where(h < 10, 0.03229 + 0.281073 * h - 0.000578 * h * tf,
                 np.where(h < 50, 2.22749 + 0.160107 * h - 0.01478 * tf,
                          21.0606 + 0.005565 * h ** 2 - 0.00035 * h * tf - 0.483199 * h))
    x = np.clip(m / 30.0, 0, None)
    eta = np.clip(1 - 2 * x + 1.5 * x ** 2 - 0.5 * x ** 3, 0, None)
    w_mph = np.hypot(u, v) * 2.23694
    return eta * np.sqrt(1 + w_mph ** 2) / 0.3002


def clase(f):
    """0 verde, 1 ámbar, 2 rojo."""
    return np.digitize(f, list(UMBRALES_FFWI))


def caja(lats, lons, lat, lon):
    return np.where(abs(lats - lat) <= RADIO)[0], np.where(abs(lons - lon) <= RADIO)[0]


def nivel_zona(C, r, c):
    """Nivel de la zona por hora = percentil 75 de sus celdas (representativo sin que una celda domine)."""
    sub = C[:, r][:, :, c].reshape(C.shape[0], -1)
    return np.percentile(sub, 75, axis=1, method="lower").astype(int).tolist()
