"""Miembro compuesto de un especialista (zona, hora o régimen): usa al especialista solo donde se especializó y al modelo
general en el resto. Las zonas, horas y regímenes se fijan a priori (docs/modelo/registor.md), no se ajustan.

Uso:
  python experiments/a6_compuesto.py oeste  oof/w_vesp_oeste.npz  oof/c_w_oeste.npz
  python experiments/a6_compuesto.py noche  oof/x_t3c_noche.npz   oof/c_x_noche.npz
  python experiments/a6_compuesto.py fuerte oof/x_vesp_fuerte.npz oof/c_x_fuerte.npz
  (--f1: con los archivos de F1 de la cola S como base: t3c → s_t3c_f1, vesp → s_vesp_f1)
Luego: python experiments/a4_miembro_nuevo.py nuevo=oof/c_w_oeste.npz --iw 0
"""
import argparse
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

HORAS_NOCHE = (6, 9, 12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["oeste", "noche", "fuerte"])
    ap.add_argument("especialista")
    ap.add_argument("salida")
    ap.add_argument("--f1", action="store_true", help="bases de F1 (cola S) en vez de las de F2/F3")
    a = ap.parse_args()
    ab = lambda r: np.load(os.path.join(AQUI, r))
    o = ab(a.especialista)
    idx = o["oof_idx"]
    base_t3c = "oof/s_t3c_f1.npz" if a.f1 else "oof/t3c_5s.npz"
    base_vesp = "oof/s_vesp_f1.npz" if a.f1 else "oof/f_vesp_uv5.npz"

    def leer(r):
        b = ab(r); pos = {k: i for i, k in enumerate(b["oof_idx"].tolist())}
        return b["oof_P"][[pos[i] for i in idx]].copy()

    E, T = o["oof_P"].copy(), leer(base_t3c)
    P = T.copy()                                              # por defecto: t3c en todo
    if a.modo in ("oeste", "fuerte"):
        Vb = leer(base_vesp)
        P[..., 2:4] = Vb[..., 2:4]                            # viento del especialista general de viento (vesp)
    if a.modo == "oeste":
        cp = D.catalogo_pixeles().sort_values("pixel")
        m = (cp.vertiente.to_numpy() == "oeste").reshape(70, 35)
        P[:, m, 2:4] = E[:, m, 2:4]
    elif a.modo == "noche":
        h = D.hora(D.cargar()["ttr"][idx])
        sel = np.isin(h, HORAS_NOCHE)
        P[sel] = E[sel]
    else:
        cat = D.catalogo_horas()
        r = cat[cat.conjunto == "train"].set_index("idx").loc[idx, "regimen_viento"].to_numpy()
        sel = r == "fuerte"
        P[sel, ..., 2:4] = E[sel, ..., 2:4]
    np.savez_compressed(os.path.join(AQUI, a.salida), oof_idx=idx, oof_P=P)
    print(f"Guardado {a.salida} ({a.modo}, {len(idx)} horas)")


if __name__ == "__main__":
    main()
