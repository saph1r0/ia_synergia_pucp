"""
Semillas en paralelo (B7) · corre m7 con UNA semilla por proceso, varios procesos por GPU, y une los .npz.
==========================================================================================================
La U-Net es chica (70×35, lote 16): una sola corrida deja la GPU esperando a Python. Varios procesos en la misma
GPU (y en todas las GPU visibles, p. ej. T4×2 en Kaggle) multiplican el rendimiento sin cambiar nada del
entrenamiento: cada semilla es exactamente la corrida que haría m7 con `--semillas s`.

Uso (mismos flags que m7; --semillas y --nombre se reparten):
    python experiments/paralelo.py --por-gpu 3 -- <flags de m7> --semillas 0,1,2 --nombre t_pglob
Salida: experiments/oof/<nombre>.npz con oof_P (media de semillas), oof_P_s{k}, test_P (si --final) y los pesos
models/<nombre>_s{k}.pt: el mismo formato que m7 (lo leen c6_comparar.py, a4_miembro_nuevo.py y m10_ensamble.py).
"""
import argparse
import os
import subprocess
import sys
import time

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--por-gpu", type=int, default=3, help="procesos simultáneos por GPU")
    a, resto = ap.parse_known_args()
    resto = [x for x in resto if x != "--"]
    sem = resto[resto.index("--semillas") + 1].split(",")
    nombre = resto[resto.index("--nombre") + 1]
    base = [x for i, x in enumerate(resto) if x not in ("--semillas", "--nombre")
            and (i == 0 or resto[i - 1] not in ("--semillas", "--nombre"))]
    try:
        import torch
        n_gpu = max(torch.cuda.device_count(), 1)
    except Exception:
        n_gpu = 1
    cupos = n_gpu * a.por_gpu
    print(f"{len(sem)} semillas · {n_gpu} GPU · {a.por_gpu} procesos por GPU", flush=True)
    t0, pendientes, vivos = time.time(), list(enumerate(sem)), []
    while pendientes or vivos:
        while pendientes and len(vivos) < cupos:
            k, s = pendientes.pop(0)
            env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(k % n_gpu), PYTHONUNBUFFERED="1")
            log = open(os.path.join(AQUI, "oof", f"{nombre}_s{s}_log.txt"), "w")
            cmd = [sys.executable, os.path.join(AQUI, "m7_unet_residual.py"), *base,
                   "--semillas", s, "--nombre", f"{nombre}_s{s}"]
            vivos.append((s, subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env), log))
        time.sleep(5)
        for v in list(vivos):
            if v[1].poll() is not None:
                v[2].close(); vivos.remove(v)
                print(f"semilla {v[0]} terminó (código {v[1].returncode}) · {time.time() - t0:.0f}s", flush=True)
                if v[1].returncode:
                    sys.exit(f"falló la semilla {v[0]}: ver experiments/oof/{nombre}_s{v[0]}_log.txt")
    # unir: mismo formato que una corrida de m7 con todas las semillas
    out, P, Pt = {}, [], []
    for s in sem:
        cv = os.path.join(AQUI, "oof", f"{nombre}_s{s}.npz")
        te = os.path.join(AQUI, "oof", f"{nombre}_s{s}_test.npz")
        z = dict(np.load(cv if os.path.exists(cv) else te))
        if "oof_P" in z:
            if "oof_idx" in out:
                assert np.array_equal(out["oof_idx"], z["oof_idx"]), "las semillas no tienen las mismas horas"
            out.update(oof_idx=z["oof_idx"], folds=z["folds"])
            out[f"oof_P_s{s}"] = z["oof_P"]; P.append(z["oof_P"])
        if "test_P" in z:
            out["test_idx"] = z["test_idx"]; Pt.append(z["test_P"])
        pt = os.path.join(AQUI, "..", "models", f"{nombre}_s{s}_s{s}.pt")
        if os.path.exists(pt):
            os.replace(pt, os.path.join(AQUI, "..", "models", f"{nombre}_s{s}.pt"))
    if P:
        out.update(oof_P=np.mean(P, 0), semillas=np.array([int(s) for s in sem]))
    if Pt:
        out["test_P"] = np.mean(Pt, 0)
    sufijo = "" if P else "_test"
    np.savez_compressed(os.path.join(AQUI, "oof", f"{nombre}{sufijo}.npz"), **out)
    for s in sem:                                    # resumen por fold de cada semilla (líneas F2:/F3: de su log)
        with open(os.path.join(AQUI, "oof", f"{nombre}_s{s}_log.txt")) as fh:
            print(f"s{s}: " + " | ".join(l.split("| curva")[0].strip() for l in fh if l[:2] in ("F1", "F2", "F3")))
    print(f"Guardado oof/{nombre}{sufijo}.npz · {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, AQUI)
    main()
