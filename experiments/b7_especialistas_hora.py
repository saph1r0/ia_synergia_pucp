"""
B7 · Paquete de especialistas por hora sobre el #20 (objetivo 0.53, 2.ª tanda). El especialista de la hora h (t3c entrenada
solo con h−2..h+2) no es mejor que t3c en su hora, pero suma por diversidad en una mezcla de esa hora (iteración 27:
03 UTC +0.0007 en 46 días). Este script evalúa varias horas a la vez.

Base = #20: mezcla global (10 miembros, pesos por variable) + a las 00 UTC mezcla propia con ridge, ridge_w, análogos y h00.
Variantes, solo en las horas con especialista (las demás quedan como el #20):
  mezcla   pesos propios de la hora con los 10 miembros + ridge, ridge_w, análogos + el especialista
  alfa     P = P_base + α_v·(S_h − P_base), un α por variable y hora (mínimos cuadrados, recortado a [0, 1])
Pesos y α ajustados en un fold y evaluados en otro (F2 con F3, F3 con F2, F1 con F2+F3); regla de 46 días como a7.

Con --bandas n (iteración 33) el esquema α usa un α por variable y por banda de altura (n terciles/cuantiles del DEM).
Con --solo-alfa se omite la variante «mezcla».
Con --alfa00 (iteración 46) la variante usa a las 00 UTC el esquema α con h00 en vez de la mezcla propia.
Con --nuevo nombre=oof23.npz,oof1.npz (repetible; iteración 65) la variante agrega ese miembro a la mezcla global y a
los candidatos de la mezcla propia de las 00 UTC (la base no).
Con --guardar ruta.npz guarda las predicciones del paquete (P), de la base (B), Y e idx de cada fold.
Con --mas00 oof23.npz,oof1.npz (iteración 38) la variante agrega ese candidato a la mezcla propia de las 00 UTC (la base no).

Uso: python experiments/b7_especialistas_hora.py 3=oof/h03.npz,oof/h03_f1.npz [9=oof/h09.npz,oof/h09_f1.npz ...] [--bandas 3]
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402
import m10_ensamble as E  # noqa: E402
from a4_miembro_nuevo import leer  # noqa: E402
from a5_control_f1 import CANALES, F1_MIEMBROS  # noqa: E402
from b1_posproceso import mezcla  # noqa: E402
from b4_hora00 import EXTRAS, F1_FNO, leer_f1  # noqa: E402

H00 = ("oof/h00.npz", "oof/h00_f1.npz")


def fwls_ajuste(Ms, P, Y, W=None, lam=0.0):
    """It. 177 (FWLS, Sill et al. 2009): γ por miembro y variable en P + Σ_m γ_m·f·(P_m − P), f = dispersión entre
    miembros / su media en el trn. Mínimos cuadrados sobre el residuo de la mezcla.
    It. 180 (--fwls2): W = pesos de la mezcla → γ solo para los miembros activos (peso > 1e-6); lam = ridge relativo."""
    gam = []
    for k in range(4):
        sd = np.std(np.stack([m[..., k] for m in Ms], 0), axis=0)
        mu = float(sd.mean()); f = sd / mu
        act = [j for j in range(len(Ms)) if W is None or W[k][j] > 1e-6]
        X = np.stack([(f * (Ms[j][..., k] - P[..., k])).ravel() for j in act], 1).astype(np.float64)
        r = (Y[..., k] - P[..., k]).ravel().astype(np.float64)
        if lam:
            G = X.T @ X; G += lam * np.mean(np.diag(G)) * np.eye(len(G))
            ga = np.linalg.solve(G, X.T @ r)
        else:
            ga = np.linalg.lstsq(X, r, rcond=None)[0]
        g = np.zeros(len(Ms)); g[act] = ga
        gam.append((g, mu))
    return gam


def fwls_aplicar(Ms, P, gam):
    P = P.copy()
    for k, (g, mu) in enumerate(gam):
        f = np.std(np.stack([m[..., k] for m in Ms], 0), axis=0) / mu
        P[..., k] = P[..., k] + sum(gi * f * (m[..., k] - P[..., k]) for gi, m in zip(g, Ms))
    return P


def main():
    mas00 = sys.argv[sys.argv.index("--mas00") + 1].split(",") if "--mas00" in sys.argv else None
    alfa00 = "--alfa00" in sys.argv       # iteración 46: a las 00 UTC esquema α con h00 en vez de la mezcla propia
    nuevos = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--nuevo"]   # it. 65: miembros globales nuevos
    args = [a for a in sys.argv[1:] if "=" in a and a not in nuevos]
    nb = int(sys.argv[sys.argv.index("--bandas") + 1]) if "--bandas" in sys.argv else 1
    esp = {int(a.split("=")[0]): a.split("=")[1].split(",") for a in args}
    d = D.cargar()
    dem = d["dem"].astype(np.float64)
    banda = np.digitize(dem, np.quantile(dem, np.linspace(0, 1, nb + 1)[1:-1])) if nb > 1 else np.zeros(dem.shape, int)
    fs = {x["nombre"]: x["val_eval"] for x in D.folds()}
    ch = D.catalogo_horas(); ch = ch[ch.conjunto == "train"].set_index("idx")
    mods = [m.split("=", 1) for m in json.load(open(os.path.join(AQUI, "..", "submissions/sub_20_global.json")))["modelos"]]
    if "--mu-pesos" in sys.argv:                         # it. 127: pesos convexos con penalización L2
        E.MU_RIDGE = float(sys.argv[sys.argv.index("--mu-pesos") + 1])
    bm = None
    if "--bandas-mezcla" in sys.argv:                    # it. 126: cortes de altura en m, p. ej. 1500,3500
        cortes = [float(x) for x in sys.argv[sys.argv.index("--bandas-mezcla") + 1].split(",")]
        bm = np.digitize(D.cargar()["dem"].astype(np.float64), cortes)
    quitar = set(sys.argv[sys.argv.index("--quitar") + 1].split(",")) if "--quitar" in sys.argv else set()
    gcomun = ([[int(x) for x in gr.split(",")] for gr in sys.argv[sys.argv.index("--alfa-comun") + 1].split(";")]
              if "--alfa-comun" in sys.argv else [])    # it. 146: horas que comparten un α por variable
    comun = [h for gr in gcomun for h in gr]            # it. 160: varios grupos separados por ";" (p. ej. "9,12;18,21")
    nbc = int(sys.argv[sys.argv.index("--bandas-comun") + 1]) if "--bandas-comun" in sys.argv else 1
    mcomun = "--mezcla-comun" in sys.argv               # it. 162: en el grupo, mezcla convexa (miembros + S) en vez de α
    lam = float(sys.argv[sys.argv.index("--alfa-parcial") + 1]) if "--alfa-parcial" in sys.argv else 0.0
    suave = float(sys.argv[sys.argv.index("--alfa-suave") + 1]) if "--alfa-suave" in sys.argv else 0.0
    if suave:
        from scipy.ndimage import gaussian_filter
    bandac = (np.digitize(dem, np.quantile(dem, np.linspace(0, 1, nbc + 1)[1:-1])) if nbc > 1
              else np.zeros(dem.shape, int))
    nombres = [n for n, _ in mods] + [x.split("=")[0] for x in nuevos]
    M, X, S, Y, H, dias, N = {}, {}, {}, {}, {}, {}, {}
    for F in ("F1", "F2", "F3"):
        i = fs[F]
        Mf = {n: leer_f1(r.split(":")[0] if F != "F1" else {**F1_MIEMBROS, **F1_FNO}[n], i) for n, r in mods}
        if F == "F1":
            for n, c in CANALES.items():
                otros = [k for k in range(4) if k not in c]; Mf[n][..., otros] = Mf["t3c"][..., otros]
        M[F] = [D.recorte_fisico(m) for m in Mf.values()]
        N[F] = [D.recorte_fisico(leer(x.split("=")[1].split(",")[F == "F1"], i)) for x in nuevos]
        X[F] = [D.recorte_fisico(leer_f1(r, i)) for r in EXTRAS.values()]
        S[F] = {0: D.recorte_fisico(leer(H00[F == "F1"], i))}
        if mas00:
            S[F]["m00"] = D.recorte_fisico(leer(mas00[F == "F1"], i))
        for h, (r23, r1) in esp.items():
            S[F][h] = D.recorte_fisico(leer(r1 if F == "F1" else r23, i))
        Y[F] = d["Ytr"][i]; H[F] = ch.loc[i, "hora_utc"].to_numpy(); dias[F] = np.array([f"{F}{t[:8]}" for t in d["ttr"][i]])

    def cat(dic, folds, j=None):
        return np.concatenate([dic[F] if j is None else dic[F][j] for F in folds])

    def predecir(te, tr, modo):
        """Predicción de `te` con parámetros ajustados en los folds `tr`."""
        MM = {F: M[F] + (N[F] if modo != "base" else []) for F in M}   # la variante lleva los miembros nuevos
        if modo != "base" and quitar:                   # it. 112: poda de miembros (solo en la variante)
            MM = {F: [m for nm, m in zip(nombres, MM[F]) if nm not in quitar] for F in MM}
        Mt = [cat(MM, tr, j) for j in range(len(MM[te]))]; Xt = [cat(X, tr, j) for j in range(len(EXTRAS))]
        Yt, Ht = cat(Y, tr), cat(H, tr)
        St = {h: np.concatenate([S[F][h] for F in tr]) for h in S[te]}
        x00 = mas00 is not None and modo != "base"
        P = mezcla(MM[te], [E.mejores_pesos(Mt, Yt, np.ones(len(Yt), bool), k) for k in range(4)])
        gam = None
        if ("--fwls" in sys.argv or "--fwls2" in sys.argv) and modo != "base":   # it. 177/180: pesos según la dispersión
            Wt0 = [E.mejores_pesos(Mt, Yt, np.ones(len(Yt), bool), k) for k in range(4)]
            Pt0 = mezcla(Mt, Wt0)
            gam = fwls_ajuste(Mt, Pt0, Yt, Wt0, 0.01) if "--fwls2" in sys.argv else fwls_ajuste(Mt, Pt0, Yt)
            print(te, "γ FWLS:", [np.round(g, 3).tolist() for g, _ in gam], flush=True)
            P = fwls_aplicar(MM[te], P, gam)
        if bm is not None and modo != "base":           # it. 126: pesos de la mezcla global por banda de altura
            for g in np.unique(bm):
                px = bm == g
                Wg = [E.mejores_pesos(Mt, Yt, np.ones(len(Yt), bool), k, px=px) for k in range(4)]
                P[:, px] = mezcla([m[:, px] for m in MM[te]], Wg)
        horas = [0] + (list(esp) if modo != "base" else [])
        acom = {}
        if comun and modo == "alfa":                    # it. 146: un α por variable común a las horas `comun`
            Pt = mezcla(Mt, [E.mejores_pesos(Mt, Yt, np.ones(len(Yt), bool), k) for k in range(4)])
            Pt = fwls_aplicar(Mt, Pt, gam) if gam is not None else Pt
            for gi, gr in enumerate(gcomun):
                ht = np.isin(Ht, gr)
                if mcomun:                              # it. 162: pesos de miembros + especialista con las horas del grupo
                    Sf = np.zeros_like(Mt[0])
                    for h in gr:
                        Sf[Ht == h] = St[h][Ht == h]
                    acom[gi, "W"] = [E.mejores_pesos(Mt + [Sf], Yt, ht, k) for k in range(4)]
                    continue
                Sc = np.zeros_like(Pt[ht])
                for h in gr:
                    Sc[Ht[ht] == h] = St[h][Ht == h]
                for k in range(4):
                    if suave:                           # it. 158: α por píxel con sumas suavizadas (gaussiana σ px)
                        dlt = (Sc[..., k] - Pt[ht][..., k]).astype(np.float64); r = (Yt[ht][..., k] - Pt[ht][..., k]).astype(np.float64)
                        num = gaussian_filter((dlt * r).sum(0), suave, mode="nearest")
                        den = gaussian_filter((dlt * dlt).sum(0), suave, mode="nearest")
                        acom[gi, k, "px"] = np.clip(num / den, 0, 1)
                        continue
                    for g in range(nbc):                # it. 152: --bandas-comun n (terciles del DEM si n = 3)
                        m = bandac == g
                        dlt = (Sc[..., k][:, m] - Pt[ht][..., k][:, m]).astype(np.float64)
                        r = (Yt[ht][..., k][:, m] - Pt[ht][..., k][:, m]).astype(np.float64)
                        acom[gi, k, g] = float(np.clip((dlt * r).sum() / (dlt * dlt).sum(), 0, 1))
        for h in horas:
            gi = next((i for i, gr in enumerate(gcomun) if h in gr), None)
            if h in comun and modo == "alfa" and mcomun:
                he = H[te] == h
                P[he] = mezcla([c[he] for c in MM[te] + [S[te][h]]], acom[gi, "W"])
                continue
            if h in comun and modo == "alfa" and suave:
                he = H[te] == h
                for k in range(4):
                    P[he, ..., k] = P[he, ..., k] + acom[gi, k, "px"][None] * (S[te][h][he][..., k] - P[he, ..., k])
                continue
            if h in comun and modo == "alfa":
                he = H[te] == h
                for k in range(4):
                    for g in range(nbc):
                        m = bandac == g
                        a = acom[gi, k, g]
                        if lam:                         # it. 165: α_h = λ·α propio de la hora + (1 − λ)·α común
                            hh = Ht == h
                            dlt = (St[h][hh][..., k][:, m] - Pt[hh][..., k][:, m]).astype(np.float64)
                            r = (Yt[hh][..., k][:, m] - Pt[hh][..., k][:, m]).astype(np.float64)
                            a = lam * float(np.clip((dlt * r).sum() / (dlt * dlt).sum(), 0, 1)) + (1 - lam) * a
                        Pk = P[he, ..., k]
                        Pk[:, m] = Pk[:, m] + a * (S[te][h][he][..., k][:, m] - Pk[:, m])
                        P[he, ..., k] = Pk
                continue
            he, ht = H[te] == h, Ht == h
            if (h == 0 and not (alfa00 and modo != "base")) or modo == "mezcla":
                C = Mt + Xt + [St[h]]; Ce = MM[te] + X[te] + [S[te][h]]
                if h == 0 and x00:
                    C = C + [St["m00"]]; Ce = Ce + [S[te]["m00"]]
                W = [E.mejores_pesos(C, Yt, ht, k) for k in range(4)]
                P[he] = mezcla([c[he] for c in Ce], W)
            else:                                            # alfa sobre la base de esa hora
                Pt = mezcla(Mt, [E.mejores_pesos(Mt, Yt, np.ones(len(Yt), bool), k) for k in range(4)])
                Pt = fwls_aplicar(Mt, Pt, gam) if gam is not None else Pt
                for k in range(4):
                    for g in range(nb):
                        m = banda == g
                        dlt = (St[h][ht][..., k][:, m] - Pt[ht][..., k][:, m]).astype(np.float64)
                        r = (Yt[ht][..., k][:, m] - Pt[ht][..., k][:, m]).astype(np.float64)
                        a = float(np.clip((dlt * r).sum() / (dlt * dlt).sum(), 0, 1))
                        Pk = P[he, ..., k]
                        Pk[:, m] = Pk[:, m] + a * (S[te][h][he][..., k][:, m] - Pk[:, m])
                        P[he, ..., k] = Pk
        return D.recorte_fisico(P)

    planes = (("F2", ["F3"]), ("F3", ["F2"]), ("F1", ["F2", "F3"]))
    if "--planes3" in sys.argv:                          # it. 106: cada fold con los pesos de los otros dos
        planes = (("F2", ["F1", "F3"]), ("F3", ["F1", "F2"]), ("F1", ["F2", "F3"]))
    sc = lambda P, Yk: D.score(P, Yk)["score_oficial"]
    base = {te: predecir(te, tr, "base") for te, tr in planes}
    YY = np.concatenate([Y[te] for te, _ in planes]); DD = np.concatenate([dias[te] for te, _ in planes])
    ud = np.unique(DD); pos = {x: np.where(DD == x)[0] for x in ud}
    for modo in (("alfa",) if "--solo-alfa" in sys.argv else ("mezcla", "alfa")):
        var = {te: predecir(te, tr, modo) for te, tr in planes}
        if "--guardar" in sys.argv:                  # predicciones del paquete por fold, para experimentos encima
            g = sys.argv[sys.argv.index("--guardar") + 1]
            np.savez_compressed(g, **{f"{te}_{c}": x for te, _ in planes
                                      for c, x in (("P", var[te]), ("B", base[te]), ("Y", Y[te]), ("idx", fs[te]))})
        dk = {te: sc(var[te], Y[te]) - sc(base[te], Y[te]) for te, _ in planes}
        A0 = np.concatenate([base[te] for te, _ in planes]); A1 = np.concatenate([var[te] for te, _ in planes])
        obs = sc(A1, YY) - sc(A0, YY)
        rng = np.random.default_rng(0); bs = []
        for _ in range(400):
            m = np.concatenate([pos[ud[i]] for i in rng.integers(0, len(ud), len(ud))])
            bs.append(sc(A1[m], YY[m]) - sc(A0[m], YY[m]))
        lo, hi = np.percentile(bs, [5, 95]); neg = sum(v < 0 for v in dk.values())
        porh = []
        for h in ([0] if mas00 or alfa00 else []) + list(esp):
            e0 = np.concatenate([base[te][H[te] == h] for te, _ in planes]); e1 = np.concatenate([var[te][H[te] == h] for te, _ in planes])
            yh = np.concatenate([Y[te][H[te] == h] for te, _ in planes])
            porh.append(f"{h:02d} UTC {sc(e0, yh):.4f}→{sc(e1, yh):.4f}")
        print(f"{modo:6s} horas {sorted(esp)}: Δ F1 {dk['F1']:+.5f}  Δ F2 {dk['F2']:+.5f}  Δ F3 {dk['F3']:+.5f} | 46 días Δ "
              f"{obs:+.6f} IC90 [{lo:+.4f}, {hi:+.4f}] P(Δ>0) {np.mean(np.array(bs) > 0):.2f} -> "
              f"{'PASA' if lo > 0 and neg <= 1 else 'NO PASA'} | {'; '.join(porh)}", flush=True)


if __name__ == "__main__":
    main()
