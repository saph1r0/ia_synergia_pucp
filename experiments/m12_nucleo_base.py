"""
M12b · Base "núcleo" para la U-Net (objetivo 0.53, iteración 55).

El núcleo lineal del WPS (`m12_nucleo00.py`: ridge por píxel y variable sobre las 4×4 celdas GFS vecinas, RH como presión
de vapor) se ajusta con las 00 UTC, donde el WRF ES el GFS interpolado, y se aplica al GFS de TODAS las horas: es el
"GFS interpolado como lo haría el WPS". La U-Net corrige esa base en vez de la bilineal (`m7 --sobre nucleo`).

Por contexto (F1, F2, F3, final) el núcleo se ajusta solo con las 00 UTC del train de ese contexto, y se aplica a sus
horas de train y de val (final: test). Mismo formato que `oof/ridge_M1_24h.npz` (claves {ctx}_{trn,val}_{idx,P}), así
que m7 lo lee con `--sobre nucleo --ridge oof/nucleo_24h.npz`.

Uso: python experiments/m12_nucleo_base.py [--k 4 --lam 0.01] [--salida oof/nucleo_24h.npz]
"""
import argparse
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from m12_nucleo00 import a_vapor, de_vapor, vecinos  # noqa: E402

C = np.array([25.36, 2.0652, 2.6776, 2.0876])


def nucleo(Xf, Yf, entrena, aplicar, ia, ib, lam):
    """Ajusta el núcleo con las horas `entrena` de (Xf, Yf) y lo aplica a cada arreglo GFS de `aplicar`."""
    sal = [np.zeros((len(Z), 70, 35, 4)) for Z in aplicar]
    for v in range(4):
        for a in range(70):
            Xa = Xf[entrena][:, ia[a]][..., v]
            Za = [Z[:, ia[a]][..., v] for Z in aplicar]
            for b in range(35):
                A = Xa[:, :, ib[b]].reshape(len(entrena), -1).astype(np.float64)
                y = Yf[entrena, a, b, v].astype(np.float64)
                mA, sA, my = A.mean(0), A.std(0) + 1e-6, y.mean()
                Az = (A - mA) / sA
                w = np.linalg.solve(Az.T @ Az + lam * len(y) * np.eye(Az.shape[1]), Az.T @ (y - my))
                for P, Z in zip(sal, Za):
                    P[:, a, b, v] = my + ((Z[:, :, ib[b]].reshape(len(Z), -1) - mA) / sA) @ w
    return [de_vapor(P) for P in sal]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--lam", type=float, default=0.01)
    ap.add_argument("--salida", default="oof/nucleo_24h.npz")
    a = ap.parse_args()
    d = D.cargar()
    t = d["ttr"]; h = D.hora(t)
    X, Y, Xte = a_vapor(d["Xtr"]), a_vapor(d["Ytr"]), a_vapor(d["Xte"])
    ia, ib = vecinos(d, a.k)
    ref = np.load(os.path.join(AQUI, "oof", "ridge_M1_24h.npz"))      # mismas horas que la base ridge de m7
    out = {}
    for ctx in ("F1", "F2", "F3", "final"):
        itr, iva = ref[f"{ctx}_trn_idx"], ref[f"{ctx}_val_idx"]
        ent = itr[h[itr] == 0]
        Pa, Pv = nucleo(X, Y, ent, [X[itr], (Xte if ctx == "final" else X)[iva]], ia, ib, a.lam)
        out.update({f"{ctx}_trn_idx": itr, f"{ctx}_trn_P": Pa.astype(np.float32),
                    f"{ctx}_val_idx": iva, f"{ctx}_val_P": Pv.astype(np.float32)})
        if ctx != "final":
            G = D.gfs_interp(d["Xtr"])[iva].astype(np.float64); Yv = d["Ytr"][iva]
            ev = np.isin(h[iva], (0, 3, 6, 9, 12, 15, 18, 21))
            for nom, P in (("núcleo", Pv), ("bilineal", G)):
                r = np.sqrt(((P[ev] - Yv[ev]) ** 2).reshape(-1, 4).mean(0))
                r0 = np.sqrt(((P[ev & (h[iva] == 0)] - Yv[ev & (h[iva] == 0)]) ** 2).reshape(-1, 4).mean(0))
                print(f"{ctx} {nom:8s} (00 UTC de {len(ent)} días): score {1 - (r / C).mean():.4f} RMSE {np.round(r, 3).tolist()}"
                      f" | 00 UTC {1 - (r0 / C).mean():.4f}", flush=True)
    np.savez_compressed(os.path.join(AQUI, a.salida), **out)
    print("Guardado", a.salida)


if __name__ == "__main__":
    main()
