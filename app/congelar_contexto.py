"""
Congela las constantes que el núcleo t3c necesita del train, para correr SIN la carpeta data/.

Se ejecuta una sola vez, con data/ presente (train.npz, static.npz oficiales):
    python app/congelar_contexto.py          # escribe models/t3c_contexto.npz (~pocos MB)

Guarda solo agregados (medias, desviaciones, límites) y la geometría (DEM y coordenadas).
No guarda filas de entrenamiento. El DEM es un dato oficial de static.npz, no de entrenamiento;
queda aquí porque el producto lo necesita (ver README, sección de datos).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "experiments"))

import datos as D  # noqa: E402
import m7_unet_residual as M  # noqa: E402

FEATS = ("gfs_ventana", "dem", "hora", "dem_desc", "viento_relieve", "dem_abrigo")
LAGS = D.LAGS
SALIDA = RAIZ / "models" / "t3c_contexto.npz"
NORMALIZADAS = [f for f in FEATS if f != "hora"]  # 'hora' ya está en [-1, 1]; datos.py no la normaliza


def _media_desv(A: np.ndarray, por_bloques: int = 200) -> tuple[np.ndarray, np.ndarray]:
    """Media y desviación por canal, calculadas por bloques para no duplicar el arreglo en float64."""
    c = A.shape[-1]
    n = 0
    suma = np.zeros(c, np.float64)
    suma2 = np.zeros(c, np.float64)
    if A.ndim == 3:  # estática (70, 35, c): una sola muestra por píxel
        flat = A.reshape(-1, c).astype(np.float64)
        return flat.mean(0).astype(np.float32), (flat.std(0) + 1e-6).astype(np.float32)
    for i in range(0, A.shape[0], por_bloques):
        flat = A[i:i + por_bloques].reshape(-1, c).astype(np.float64)
        suma += flat.sum(0)
        suma2 += (flat ** 2).sum(0)
        n += flat.shape[0]
    mu = suma / n
    sd = np.sqrt(np.maximum(suma2 / n - mu ** 2, 0)) + 1e-6
    return mu.astype(np.float32), sd.astype(np.float32)


def main() -> None:
    d = D.cargar()
    ctx: dict[str, np.ndarray] = {
        "dem": d["dem"].astype(np.float32),
        "wrf_lats": d["wrf_lats"], "wrf_lons": d["wrf_lons"],
        "gfs_lats": d["gfs_lats"], "gfs_lons": d["gfs_lons"],
        "n_train": np.array(len(d["ttr"])),
    }
    for nm in NORMALIZADAS:
        A, _, est = D._feature(nm, "train", LAGS)
        mu, sd = _media_desv(A)
        ctx[f"mu_{nm}"], ctx[f"sd_{nm}"] = mu, sd
        print(f"{nm}: {mu.shape[0]} canales")

    # Residual que aprendió la red: sdr = desviación de (WRF − GFS interpolado) en todo el train.
    G = D._feature("gfs", "train")[0]
    ctx["sdr"] = (d["Ytr"] - G).reshape(-1, 4).astype(np.float64).std(0).astype(np.float32)

    # GFS 17×13 crudo del encoder (20 canales = 5 lags × 4 variables), normalizado por canal.
    Ga = M.gfs_crudo("train", np.arange(len(d["ttr"])), LAGS)
    ctx["mu_gfs17"] = Ga.astype(np.float64).mean((0, 2, 3)).astype(np.float32)
    ctx["sd_gfs17"] = (Ga.astype(np.float64).std((0, 2, 3)) + 1e-6).astype(np.float32)

    # Límites de recorte físico: los mismos que D.recorte_fisico calcula con el train.
    lo, hi = d["Ytr"].min((0, 1, 2)), d["Ytr"].max((0, 1, 2))
    ctx["lo"], ctx["hi"] = lo.astype(np.float32), hi.astype(np.float32)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SALIDA, **ctx)
    print(f"Guardado {SALIDA} ({SALIDA.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
