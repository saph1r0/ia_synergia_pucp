"""
M12c · Base "núcleo por hora" de 24 h para la U-Net (objetivo 0.53, iteración 80).

El núcleo por hora de la iteración 75 (`nh24`: por píxel, variable y hora h, ridge sobre las 4×4 celdas GFS vecinas ×
lags t−2..t+2, entrenado con las horas h−1..h+1, RH como presión de vapor) como base de la U-Net, en el formato de
`oof/ridge_M1_24h.npz` ({ctx}_{trn,val}_{idx,P}; mismas horas), para `m7 --sobre ridge --ridge-in --ridge oof/nh_24h.npz`.

Por contexto (F1, F2, F3, final) y hora del día (las 24):
  · val: núcleo ajustado con todo `trn` de ese contexto;
  · trn: validación cruzada por bloques de días contiguos dentro de `trn` (5 bloques), para que la U-Net vea un residuo
    honesto y no el del ajuste dentro de la muestra (con el ridge M1: 0.54 dentro vs 0.47 cruzado).
Paralelo por hora del día (procesos). Uso: python experiments/m12_nucleo_horas24.py [--lam 0.5] [--procesos 12]
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
from m12_nucleo00 import a_vapor, ajustar_predecir, de_vapor, vecinos  # noqa: E402

CTX = ("F1", "F2", "F3", "final")


def una_hora(hv, lam, nbloques, vm=0.0, entradas="", k=4, local=False):
    d = D.cargar()
    t, tte = np.asarray(d["ttr"]), np.asarray(d["tte"])
    h, hte = D.hora(t), D.hora(tte)
    X, Y, Xte = a_vapor(d["Xtr"]), a_vapor(d["Ytr"]), a_vapor(d["Xte"])
    ia, ib = vecinos(d, k)
    ent_v = {v: [v] for v in range(4)}
    for par in filter(None, entradas.split(";")):           # it. 108: p. ej. "U:U,V;V:U,V" (como m12_nucleo00)
        v, xs = par.split(":"); ent_v[D.VARS.index(v)] = [D.VARS.index(x) for x in xs.split(",")]
    args = argparse.Namespace(lags=[-2, -1, 0, 1, 2], lam=lam, vida_media=vm, ent=ent_v)
    vec = [(hv + j) % 24 for j in (-1, 0, 1)]
    ref = np.load(os.path.join(AQUI, "oof", "ridge_M1_24h.npz"))
    dia = np.array([x[:8] for x in t])
    out = {}
    for ctx in CTX:
        itr, iva = ref[f"{ctx}_trn_idx"], ref[f"{ctx}_val_idx"]
        ent = itr[np.isin(h[itr], vec)]
        # val: ajuste con todo trn
        hval = (hte if ctx == "final" else h)[iva]
        tb = iva[hval == hv]
        Pv = ajustar_predecir(X, Y, ent, Xte if ctx == "final" else X, tb, t, tte if ctx == "final" else t, args, ia, ib)
        # trn: cruzado por bloques de días contiguos
        objetivo = itr[h[itr] == hv]
        dias = np.unique(dia[itr]); bl = np.array_split(dias, nbloques)
        Pt = np.zeros((len(objetivo), 70, 35, 4))
        for b in bl:
            fuera = np.isin(dia[ent], b); dentro = np.isin(dia[objetivo], b)
            if local:                                       # it. 138: recencia centrada en el bloque (como el val)
                f8 = lambda x: np.datetime64(f"{x[:4]}-{x[4:6]}-{x[6:8]}")
                args.ancla = (f8(min(b)), f8(max(b)))
            Pt[dentro] = ajustar_predecir(X, Y, ent[~fuera], X, objetivo[dentro], t, t, args, ia, ib)
            args.ancla = None
        out[ctx] = (tb, de_vapor(Pv).astype(np.float32), objetivo, de_vapor(Pt).astype(np.float32))
        print(f"hora {hv:02d} {ctx}: trn {len(objetivo)} (cruzado), val {len(tb)}", flush=True)
    return hv, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lam", type=float, default=0.5)
    ap.add_argument("--bloques", type=int, default=5)
    ap.add_argument("--procesos", type=int, default=12)
    ap.add_argument("--vida-media", type=float, default=0.0, help="días; recencia del ajuste (it. 82: 25)")
    ap.add_argument("--salida", default="oof/nh_24h.npz")
    ap.add_argument("--entradas", default="", help="it. 108: entradas cruzadas, p. ej. U:U,V;V:U,V")
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--recencia-local", action="store_true", help="it. 138: en el trn cruzado, recencia centrada en cada bloque")
    a = ap.parse_args()
    ref = np.load(os.path.join(AQUI, "oof", "ridge_M1_24h.npz"))
    res = {}
    with ProcessPoolExecutor(a.procesos) as ex:
        for hv, out in ex.map(una_hora, range(24), [a.lam] * 24, [a.bloques] * 24, [a.vida_media] * 24,
                              [a.entradas] * 24, [a.k] * 24, [a.recencia_local] * 24):
            res[hv] = out
    d = D.cargar()
    h, hte = D.hora(np.asarray(d["ttr"])), D.hora(np.asarray(d["tte"]))
    final = {}
    for ctx in CTX:
        for parte, k_idx, k_P in (("val", 0, 1), ("trn", 2, 3)):
            idx = ref[f"{ctx}_{parte}_idx"]
            P = np.zeros((len(idx), 70, 35, 4), np.float32)
            pos = {k: i for i, k in enumerate(idx.tolist())}
            for hv in range(24):
                ii, PP = res[hv][ctx][k_idx], res[hv][ctx][k_P]
                P[[pos[k] for k in ii.tolist()]] = PP
            n_ok = sum(len(res[hv][ctx][k_idx]) for hv in range(24))
            assert n_ok == len(idx), (ctx, parte, n_ok, len(idx))
            final[f"{ctx}_{parte}_idx"] = idx; final[f"{ctx}_{parte}_P"] = P
        if ctx != "final":
            iv = ref[f"{ctx}_val_idx"]; Yv = d["Ytr"][iv]; ev = np.isin(h[iv], range(0, 24, 3))
            for nom, P in (("núcleo", final[f"{ctx}_val_P"]), ("ridge M1", ref[f"{ctx}_val_P"])):
                r = np.sqrt(((P[ev] - Yv[ev]) ** 2).reshape(-1, 4).mean(0))
                print(f"{ctx} val {nom}: score {D.score(P[ev], Yv[ev])['score_oficial']:.4f} RMSE {np.round(r, 3).tolist()}")
            it = ref[f"{ctx}_trn_idx"]; et = np.isin(h[it], range(0, 24, 3))
            print(f"{ctx} trn cruzado núcleo: score {D.score(final[f'{ctx}_trn_P'][et], d['Ytr'][it][et])['score_oficial']:.4f}")
    np.savez_compressed(os.path.join(AQUI, a.salida), **final)
    print("Guardado", a.salida)


if __name__ == "__main__":
    main()
