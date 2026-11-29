"""
C6 · Comparación pareada base vs candidatos (protocolo del plan v3.1).
=======================================================================
Cada .npz de m7_unet_residual.py guarda oof_idx, oof_P (media de semillas) y oof_P_s{k} (por semilla).
Deciden F2 y F3 (F1 se reporta si está). Reglas:
    cribado (≥ 3 semillas pareadas): media de las diferencias por semilla ≥ +0.002 y > 0 en F2 y en F3
    aceptación (≥ 5 semillas):       el ensamble supera a la base en F2 y en F3, media ≥ +0.003
Uso:
    python experiments/c6_comparar.py base=oof/t1_base.npz gfs=oof/t1_gfs.npz lead=oof/t1_lead.npz
El primero es la base.
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

DECIDEN = ("F2", "F3")


def cargar(ruta):
    o = dict(np.load(ruta if os.path.isabs(ruta) else os.path.join(AQUI, ruta)))
    sem = [int(k.split("_s")[1]) for k in o if k.startswith("oof_P_s")]
    return o, sorted(sem)


def scores(o, sem, Y, idx_fold):
    """{fold: {'ens': score, s: score_semilla}} sobre las horas de cada fold."""
    pos = {k: i for i, k in enumerate(o["oof_idx"].tolist())}
    out = {}
    for f, idx in idx_fold.items():
        if not all(i in pos for i in idx):
            continue
        r = [pos[i] for i in idx]
        out[f] = {"ens": D.score(D.recorte_fisico(o["oof_P"][r]), Y[idx])["score_oficial"]}
        for s in sem:
            out[f][s] = D.score(D.recorte_fisico(o[f"oof_P_s{s}"][r]), Y[idx])["score_oficial"]
    return out


def main():
    d = D.cargar()
    idx_fold = {f["nombre"]: f["val_eval"] for f in D.folds()}
    Y = d["Ytr"]
    mods = [m.split("=") for m in sys.argv[1:]]
    (nb, rb), cand = mods[0], mods[1:]
    ob, sb = cargar(rb)
    Sb = scores(ob, sb, Y, idx_fold)
    print(f"BASE {nb}: semillas {sb} | " + " ".join(f"{f} {v['ens']:.4f}" for f, v in Sb.items()))
    for n, r in cand:
        oc, sc = cargar(r)
        Sc = scores(oc, sc, Y, idx_fold)
        comunes = sorted(set(sb) & set(sc))
        lineas, pasa_crib, pasa_acep = [], [], []
        for f in DECIDEN:
            if f not in Sc or f not in Sb:
                continue
            dif = [Sc[f][s] - Sb[f][s] for s in comunes]
            de = Sc[f]["ens"] - Sb[f]["ens"]
            lineas.append(f"{f}: dif pareada {np.mean(dif):+.4f} {np.round(dif, 4).tolist()} | ensamble {de:+.4f}")
            pasa_crib.append(np.mean(dif) > 0); pasa_acep.append(de > 0)
        md = np.mean([np.mean([Sc[f][s] - Sb[f][s] for s in comunes]) for f in DECIDEN if f in Sc])
        me = np.mean([Sc[f]["ens"] - Sb[f]["ens"] for f in DECIDEN if f in Sc])
        crib = len(comunes) >= 3 and all(pasa_crib) and md >= 0.002
        acep = len(comunes) >= 5 and all(pasa_acep) and me >= 0.003
        extra = f" | F1 ens {Sc['F1']['ens'] - Sb['F1']['ens']:+.4f}" if "F1" in Sc and "F1" in Sb else ""
        print(f"\n{n} (semillas pareadas {comunes}):\n  " + "\n  ".join(lineas)
              + f"\n  media F2/F3: pareada {md:+.4f}, ensamble {me:+.4f}{extra}"
              + f"\n  CRIBADO {'PASA' if crib else 'no pasa'}"
              + (f" | ACEPTACIÓN {'PASA' if acep else 'no pasa'}" if len(comunes) >= 5 else ""))


if __name__ == "__main__":
    main()
