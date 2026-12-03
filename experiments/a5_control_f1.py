"""Control en F1 (revisión de Sophia): ¿lo que se decidió con junio (F2+F3) se sostiene en mayo (F1), que nunca se usó?
Los pesos de la mezcla se ajustan en F2+F3, como en la submission, y se evalúan en F1 (17–30 may).

Uso:
  python experiments/a5_control_f1.py                                   # #9 sin y con I4 (--iw 1)
  python experiments/a5_control_f1.py --nuevo gru=oof/q_gru_l1.npz,oof/q_gru_l1_f1.npz   # + un miembro candidato
Predicciones de F1 de cada miembro: cola S (`s_<miembro>_f1.npz`); u2 ya tiene F1 en `unet_ema_5s_full.npz`. En los
especialistas, los canales que no aprenden se toman de t3c (como en la mezcla).
"""
import argparse
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a4_miembro_nuevo import leer  # noqa: E402

F1_MIEMBROS = {"t3c": "oof/s_t3c_f1.npz", "b3": "oof/s_b3_f1.npz", "u3": "oof/s_u3_f1.npz",
               "u2": "oof/unet_ema_5s_full.npz", "vesp": "oof/s_vesp_f1.npz", "rht": "oof/s_rht_f1.npz"}
CANALES = {"vesp": [2, 3], "rht": [0, 1]}          # variables que aprende cada especialista; el resto = t3c


def pesos(M, Y, mask, idx, iw):
    wh = None
    if iw:
        wh = np.zeros(len(idx)); wh[mask] = D.pesos_iw(idx[mask], lam=iw)
    return [E.mejores_pesos(M, Y, mask, k, w_h=wh) for k in range(4)]


def mezclar(M, W):
    P = np.zeros_like(M[0])
    for k in range(4):
        P[..., k] = sum(w * m[..., k] for w, m in zip(W[k], M))
    return D.recorte_fisico(P)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", default="submissions/sub_09_8_con_10_semillas.json")
    ap.add_argument("--nuevo", action="append", default=[], help="nombre=oof_F2F3.npz,oof_F1.npz (candidato)")
    ap.add_argument("--iw", type=float, default=1.0)
    a = ap.parse_args()
    d = D.cargar()
    f = {x["nombre"]: x["val_eval"] for x in D.folds()}
    j_idx = np.concatenate([f["F2"], f["F3"]]); i1 = f["F1"]
    Yj, Y1 = d["Ytr"][j_idx], d["Ytr"][i1]
    j = json.load(open(os.path.join(AQUI, "..", a.sub)))
    rutas = {m.split("=", 1)[0]: m.split("=", 1)[1].split(":")[0] for m in j["modelos"]}
    Mj = {n: leer(r, j_idx) for n, r in rutas.items()}
    M1 = {n: leer(F1_MIEMBROS[n], i1) for n in rutas}
    for n, ch in CANALES.items():                    # especialistas: canales no aprendidos = t3c
        if n in M1:
            otros = [k for k in range(4) if k not in ch]
            M1[n][..., otros] = M1["t3c"][..., otros]
    sc1 = lambda P: D.score(P, Y1)["score_oficial"]
    print("F1 por miembro:", {n: round(sc1(m), 4) for n, m in M1.items()})
    todo = np.ones(len(j_idx), bool)
    res = {}
    for iw in (0.0, a.iw):
        W = pesos(list(Mj.values()), Yj, todo, j_idx, iw)
        res[f"#9{' + I4' if iw else ''}"] = sc1(mezclar(list(M1.values()), W))
    for nv in a.nuevo:
        n, r = nv.split("=", 1); rj, r1 = r.split(",")
        Mj2 = dict(Mj, **{n: leer(rj, j_idx)}); M12 = dict(M1, **{n: leer(r1, i1)})
        for iw in (0.0, a.iw):
            W = pesos(list(Mj2.values()), Yj, todo, j_idx, iw)
            res[f"#9 + {n}{' + I4' if iw else ''}"] = sc1(mezclar(list(M12.values()), W))
    ref = res["#9"]
    print("\nMezcla con pesos de F2+F3, evaluada en F1 (control nunca visto):")
    for k, v in res.items():
        print(f"  {k:24s} F1 {v:.4f}  Δ vs #9 {v - ref:+.4f}")


if __name__ == "__main__":
    main()
