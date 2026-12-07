"""
M12 · Núcleo lineal del arranque del WRF (objetivo 0.53, iteración 54).

A las 00 UTC el WRF es su estado inicial: el GFS interpolado por el WPS a 3 km. Ese interpolador no es nuestra bilineal
(`datos.gfs_interp`: a las 00 UTC U tiene RMSE 0.36 m/s), pero sí es fijo y lineal: por cada píxel WRF y variable, una
regresión ridge sobre las k×k celdas GFS más cercanas (lag 0) lo aprende con ~120 días (U 0.13 m/s, T 0.17 K).

Validación como el resto del juez: por fold, entrenado SOLO con las 00 UTC de `trn` (ventana expansiva con embargo de
24 h) y evaluado en las 00 UTC del bloque. Las horas que no son 00 UTC se llenan con el GFS interpolado (no se usan:
el candidato entra solo en la mezcla propia de las 00 UTC).

Uso: python experiments/m12_nucleo00.py --nombre n00 [--k 4] [--lam 0.01] [--entradas RH:RH,T] [--lags 0] [--explorar]
Salida: oof/<nombre>.npz (F2+F3), oof/<nombre>_f1.npz (F1), oof/<nombre>_test.npz (test)
"""
import argparse
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

C = np.array([25.36, 2.0652, 2.6776, 2.0876])


def vecinos(d, k):
    """Índices (fila, columna) de las k×k celdas GFS más cercanas a cada píxel WRF."""
    gl, go, wl, wo = d["gfs_lats"], d["gfs_lons"], d["wrf_lats"], d["wrf_lons"]
    ia = [np.sort(np.argsort(np.abs(gl - x))[:k]) for x in wl]
    ib = [np.sort(np.argsort(np.abs(go - x))[:k]) for x in wo]
    return ia, ib


def indice_inicio(todos_t):
    """Índice del GFS de las 00 UTC del mismo día (estado inicial del WRF) para cada hora (it. 79)."""
    hv = D.hora(todos_t); idx = np.arange(len(todos_t))
    for x in np.unique(hv):
        if x:
            idx[hv == x] = D.indice_lag(todos_t, -int(x))[0][hv == x]
    return idx


def con_lags(X, t, todos_t, lags):
    """{lag: GFS de las horas t desplazado ese lag} (n, 17, 13, 4); lag "d0" = las 00 UTC del mismo día."""
    return {L: X[(indice_inicio(todos_t) if L == "d0" else D.indice_lag(todos_t, L)[0] if L else np.arange(len(todos_t)))[t]]
            for L in lags}


def diseno(XL, a, b, ia, ib, ent):
    """Matriz (n, k·k·|ent|·|lags|) con las celdas vecinas del píxel (a, b)."""
    cols = [Z[:, ia[a]][:, :, ib[b], v].reshape(len(Z), -1) for Z in XL.values() for v in ent]
    return np.concatenate(cols, 1).astype(np.float64)


def ajustar_predecir(Xa, Ya, ta, Xb, tb, ta_all, tb_all, args, ia, ib):
    """Ridge por píxel y variable: entrena con las horas ta de (Xa, Ya) y predice las horas tb de Xb."""
    P = np.zeros((len(tb), 70, 35, 4))
    XLa, XLb = con_lags(Xa, ta, ta_all, args.lags), con_lags(Xb, tb, tb_all, args.lags)
    dh = getattr(args, "dummies_hora", False) and getattr(args, "hora_obj", None) is not None
    if dh:                                                 # it. 105: desplazamiento propio de h−1 y h+1 al agrupar horas
        ha, hb = D.hora(np.asarray(ta_all)[ta]), D.hora(np.asarray(tb_all)[tb])
        Ha = np.stack([ha == (args.hora_obj - 1) % 24, ha == (args.hora_obj + 1) % 24], 1).astype(np.float64)
        Hb = np.stack([hb == (args.hora_obj - 1) % 24, hb == (args.hora_obj + 1) % 24], 1).astype(np.float64)
    npc = getattr(args, "pca_global", 0)
    if npc:                                                # it. 102: componentes principales del campo GFS entero (lag 0)
        Za, Zb = Xa[ta].reshape(len(ta), -1).astype(np.float64), Xb[tb].reshape(len(tb), -1).astype(np.float64)
        mu, sd = Za.mean(0), Za.std(0) + 1e-6
        Vt = np.linalg.svd((Za - mu) / sd, full_matrices=False)[2][:npc]
        Ga, Gb = ((Za - mu) / sd) @ Vt.T, ((Zb - mu) / sd) @ Vt.T
    wr = np.ones(len(ta))
    if args.vida_media:                                    # recencia: peso 0.5 ** (días antes del último día de ajuste / vida media)
        dd = np.array([np.datetime64(f"{x[:4]}-{x[4:6]}-{x[6:8]}") for x in np.asarray(ta_all)[ta]])
        ancla = getattr(args, "ancla", None)
        if ancla is None:
            wr = 0.5 ** ((dd.max() - dd).astype(float) / args.vida_media)
        else:                                              # it. 138: recencia centrada en el bloque [b0, b1] que se predice
            b0, b1 = ancla
            dist = np.maximum(np.maximum((b0 - dd).astype(float), (dd - b1).astype(float)), 0.0)
            wr = 0.5 ** (dist / args.vida_media)
    for v in range(4):
        ent = args.ent[v]
        for a in range(70):
            for b in range(35):
                A = diseno(XLa, a, b, ia, ib, ent)
                B = diseno(XLb, a, b, ia, ib, ent)
                if npc:
                    A, B = np.concatenate([A, Ga], 1), np.concatenate([B, Gb], 1)
                if dh:
                    A, B = np.concatenate([A, Ha], 1), np.concatenate([B, Hb], 1)
                y = Ya[ta, a, b, v].astype(np.float64)
                q = wr / wr.sum()
                mA, my = q @ A, q @ y
                r = getattr(args, "pool", 0)
                if r:                                      # it. 119: pendientes comunes con los píxeles vecinos, intercepto propio
                    As, ys, qs = [A - mA], [y - my], [q]
                    for a2 in range(max(0, a - r), min(70, a + r + 1)):
                        for b2 in range(max(0, b - r), min(35, b + r + 1)):
                            if (a2, b2) == (a, b):
                                continue
                            A2 = diseno(XLa, a2, b2, ia, ib, ent); y2 = Ya[ta, a2, b2, v].astype(np.float64)
                            As.append(A2 - q @ A2); ys.append(y2 - q @ y2); qs.append(q * args.pool_peso)
                    Ac, yc, qc = np.concatenate(As), np.concatenate(ys), np.concatenate(qs)
                    qc = qc / qc.sum()
                    sA = np.sqrt(qc @ Ac ** 2) + 1e-6
                    Az = Ac / sA
                    w = np.linalg.solve((Az * qc[:, None]).T @ Az + args.lam * np.eye(Az.shape[1]), (Az * qc[:, None]).T @ yc)
                    P[:, a, b, v] = my + ((B - mA) / sA) @ w
                    continue
                sA = np.sqrt(q @ (A - mA) ** 2) + 1e-6
                Az = (A - mA) / sA
                w = np.linalg.solve((Az * q[:, None]).T @ Az + args.lam * np.eye(Az.shape[1]), (Az * q[:, None]).T @ (y - my))
                P[:, a, b, v] = my + ((B - mA) / sA) @ w
    return P


def es(T):
    """Presión de vapor de saturación (hPa) con T en K (Bolton 1980)."""
    return 6.112 * np.exp(17.67 * (T - 273.15) / (T - 29.65))


def a_vapor(Z):
    """Canal 0: RH (%) -> presión de vapor e = RH·es(T)/100 (hPa), que el WPS interpola mejor que la RH."""
    Z = Z.astype(np.float64).copy(); Z[..., 0] = Z[..., 0] * es(Z[..., 1]) / 100; return Z


def de_vapor(P):
    P = P.copy(); P[..., 0] = np.clip(100 * P[..., 0] / es(P[..., 1]), 0, 100); return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nombre", default="n00")
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--lam", type=float, default=0.01)
    ap.add_argument("--entradas", default="", help="p. ej. RH:RH,T;T:T (por defecto cada variable con la suya)")
    ap.add_argument("--lags", default="0")
    ap.add_argument("--vida-media", type=float, default=0.0, help="días; pondera por recencia el ajuste del núcleo")
    ap.add_argument("--hora", type=int, default=0, help="hora UTC del núcleo (0 = arranque del WRF)")
    ap.add_argument("--horas-vecinas", type=int, default=0, help="it. 75: entrena también con las horas a ±n de --hora")
    ap.add_argument("--vapor", action="store_true", help="la RH se ajusta como presión de vapor y se reconvierte con la T predicha")
    ap.add_argument("--pool", type=int, default=0, help="it. 119: radio (píxeles) del ajuste con pendientes comunes")
    ap.add_argument("--pool-peso", type=float, default=1.0, help="it. 119: peso de cada píxel vecino en el ajuste")
    ap.add_argument("--dummies-hora", action="store_true", help="it. 105: indicadoras de h−1 y h+1 al agrupar horas")
    ap.add_argument("--pca-global", type=int, default=0, help="it. 102: n componentes del campo GFS entero como entradas extra")
    ap.add_argument("--base24", default="", help="it. 99: archivo 24 h ({ctx}_{trn,val}_{idx,P}); el núcleo ajusta Y − base")
    ap.add_argument("--explorar", action="store_true", help="solo imprime el score de las 00 UTC por fold")
    args = ap.parse_args()
    args.lags = [x if x == "d0" else int(x) for x in args.lags.split(",")]   # it. 79: "d0" = 00 UTC del día
    ent = {v: [v] for v in range(4)}
    for par in filter(None, args.entradas.split(";")):
        v, xs = par.split(":")
        ent[D.VARS.index(v)] = [4 if x == "S" else D.VARS.index(x) for x in xs.split(",")]   # it. 97: S = rapidez GFS
    args.ent = ent
    args.hora_obj = args.hora
    d = D.cargar()
    X, Y, t = d["Xtr"], d["Ytr"], d["ttr"]
    h = D.hora(t)
    G = D.gfs_interp(X)
    Xte = d["Xte"]
    Yf = Y
    if args.vapor:
        X, Yf, Xte = a_vapor(X), a_vapor(Y), a_vapor(Xte)
    if any(4 in e for e in ent.values()):                 # it. 97: canal extra con la rapidez del viento del GFS
        rap = lambda Z: np.concatenate([Z, np.hypot(Z[..., 2:3], Z[..., 3:4])], -1)
        X, Xte = rap(X), rap(Xte)
    post = de_vapor if args.vapor else (lambda P: P)
    ia, ib = vecinos(d, args.k)
    if args.base24:                                       # it. 99: residuo sobre una base de 24 h (cruzada en trn)
        zb = np.load(os.path.join(AQUI, args.base24))
        def base_de(ctx, idx, parte):
            pos = {k: i for i, k in enumerate(zb[f"{ctx}_{parte}_idx"].tolist())}
            return zb[f"{ctx}_{parte}_P"][[pos[k] for k in np.asarray(idx).tolist()]].astype(np.float64)
        conv = a_vapor if args.vapor else (lambda Z: Z.astype(np.float64))
    horas_ent = [(args.hora + j) % 24 for j in range(-args.horas_vecinas, args.horas_vecinas + 1)]
    sal = {}
    for f in D.folds():
        F = f["nombre"]
        tr = np.intersect1d(f["trn"], np.where(np.isin(h, horas_ent))[0])
        ev = np.asarray(f["val_eval"])
        e0 = ev[h[ev] == args.hora]
        if args.base24:
            Ytmp = Yf.copy(); Ytmp[tr] = Yf[tr] - conv(base_de(F, tr, "trn"))
            P0 = post(conv(base_de(F, e0, "val")) + ajustar_predecir(X, Ytmp, tr, X, e0, t, t, args, ia, ib))
        else:
            P0 = post(ajustar_predecir(X, Yf, tr, X, e0, t, t, args, ia, ib))
        r = np.sqrt(((P0 - Y[e0]) ** 2).reshape(-1, 4).mean(0))
        print(f"{F}: entrenado con {len(tr)} horas de {args.hora:02d} UTC | {args.hora:02d} UTC score {1 - (r / C).mean():.4f} RMSE {np.round(r, 3).tolist()}",
              flush=True)
        P = G[ev].astype(np.float64).copy()
        P[h[ev] == args.hora] = P0
        sal[F] = (ev, P)
    if args.explorar:
        return
    tr = np.where(np.isin(h, horas_ent))[0]
    te = np.where(D.hora(d["tte"]) == args.hora)[0]
    Pt = D.gfs_interp(d["Xte"]).astype(np.float64)
    if args.base24:
        Ytmp = Yf.copy(); Ytmp[tr] = Yf[tr] - conv(base_de("final", tr, "trn"))
        Pt[te] = post(conv(base_de("final", te, "val")) + ajustar_predecir(X, Ytmp, tr, Xte, te, t, d["tte"], args, ia, ib))
    else:
        Pt[te] = post(ajustar_predecir(X, Yf, tr, Xte, te, t, d["tte"], args, ia, ib))
    ev_te = np.where(D.hora(d["tte"]) % 3 == 0)[0]
    o = os.path.join(AQUI, "oof", args.nombre)
    i23 = np.concatenate([sal["F2"][0], sal["F3"][0]]); P23 = np.concatenate([sal["F2"][1], sal["F3"][1]])
    np.savez_compressed(o + ".npz", oof_idx=i23, oof_P=P23.astype(np.float32))
    np.savez_compressed(o + "_f1.npz", oof_idx=sal["F1"][0], oof_P=sal["F1"][1].astype(np.float32))
    np.savez_compressed(o + "_test.npz", test_idx=ev_te, test_P=Pt[ev_te].astype(np.float32))
    print("Guardado", o + "{,_f1,_test}.npz")


if __name__ == "__main__":
    main()
