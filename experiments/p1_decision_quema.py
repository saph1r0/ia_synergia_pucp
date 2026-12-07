"""
P1 · ¿Cambia la decisión de quema si se usa el modelo a 3 km en vez del GFS de 27 km?
=====================================================================================
Producto · Equipo SynergIA. Mide, a nivel de DECISIÓN (no de RMSE), cuánto se equivoca el GFS
interpolado frente al WRF y cuánto el modelo (U-Net T3c, predicciones fuera de fold), en junio de 2024
(inicio de la temporada seca; folds F2 y F3, horas evaluadas).

Índice: Fosberg Fire Weather Index (FFWI, usa T, RH y viento; el mismo que usa el repo incendios-peru).
Semáforo: verde FFWI < 20 · ámbar 20–40 · rojo >= 40 (umbrales ilustrativos, por calibrar).
Hora crítica (regla simple): RH < 30 %.

Solo usa la data oficial de la competencia (train.npz) y las OOF ya guardadas. Uso:
    python experiments/p1_decision_quema.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
import datos as D  # noqa: E402
from semaforo import clase, ffwi  # noqa: E402  (fuente única de los umbrales: app/semaforo.py)

OOF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oof", "c_t3c.npz")


def main():
    d = D.cargar()
    z = np.load(OOF)
    idx = z["oof_idx"]
    Y = d["Ytr"][idx]
    G = D.gfs_interp(d["Xtr"])[idx]
    P = z["oof_P"]
    # Referencia más fuerte: GFS interpolado + sesgo medio por píxel y hora (ajustado con feb–may, antes de junio)
    from fase2_validacion import fit_bias
    hh = D.hora(d["ttr"])
    pre = d["ttr"] < "2024053100"
    Gall = D.gfs_interp(d["Xtr"])
    B = fit_bias(d["Ytr"][pre], Gall[pre], hh[pre])
    GB = G + np.stack([B[k] for k in hh[idx]])
    h_lima = (D.hora(d["ttr"][idx]) - 5) % 24

    F = {k: ffwi(A[..., 0], A[..., 1], A[..., 2], A[..., 3]) for k, A in (("WRF", Y), ("GFS", G), ("GFS+sesgo", GB), ("Modelo", P))}
    C = {k: clase(v) for k, v in F.items()}
    n = Y.shape[0] * Y.shape[1] * Y.shape[2]
    print(f"Junio 2024 · {Y.shape[0]} horas × {Y.shape[1] * Y.shape[2]} píxeles = {n:,} casos")
    print("Distribución WRF (verde/ámbar/rojo):", [f"{(C['WRF'] == c).mean():.1%}" for c in range(3)])
    for k in ("GFS", "GFS+sesgo", "Modelo"):
        nv = (C[k][C["WRF"] > 0] > 0).mean()
        print(f"{k:9s} horas no verdes del WRF detectadas: {nv:.1%}")
        acc = (C[k] == C["WRF"]).mean()
        rmse = np.sqrt(((F[k] - F["WRF"]) ** 2).mean())
        rojo = C["WRF"] == 2
        rec = (C[k][rojo] == 2).mean() if rojo.any() else np.nan
        fa = ((C[k] == 2) & ~rojo).sum() / max((C[k] == 2).sum(), 1)
        print(f"{k:7s} semáforo igual al WRF: {acc:.1%} · RMSE FFWI {rmse:.1f} · "
              f"rojos del WRF detectados {rec:.1%} · rojos falsos {fa:.1%}")
    rh = {k: A[..., 0] < 30 for k, A in (("WRF", Y), ("GFS", G), ("GFS+sesgo", GB), ("Modelo", P))}
    for k in ("GFS", "GFS+sesgo", "Modelo"):
        print(f"{k:7s} RH<30 %: igual al WRF {(rh[k] == rh['WRF']).mean():.1%} · "
              f"horas críticas WRF detectadas {(rh[k][rh['WRF']]).mean():.1%} (WRF: {rh['WRF'].mean():.1%} de los casos)")
    cambia = (C["Modelo"] != C["GFS"]).mean()
    mejora = ((C["Modelo"] == C["WRF"]) & (C["GFS"] != C["WRF"])).mean()
    empeora = ((C["Modelo"] != C["WRF"]) & (C["GFS"] == C["WRF"])).mean()
    print(f"El semáforo del modelo difiere del GFS en {cambia:.1%} de los casos; "
          f"corrige al GFS en {mejora:.1%} y lo empeora en {empeora:.1%}")
    tarde = np.isin(h_lima, [10, 13, 16])
    for k in ("GFS", "GFS+sesgo", "Modelo"):
        print(f"{k:7s} semáforo igual al WRF, horas de quema 10–16 h Lima: {(C[k][tarde] == C['WRF'][tarde]).mean():.1%}")


if __name__ == "__main__":
    main()
