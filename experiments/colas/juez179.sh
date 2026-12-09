#!/usr/bin/env bash
# It. 179 (interrumpida 6-12): juez de la recencia de 15 d en las bases núcleo miembros.
# Requiere oof/nhw15_24h.npz y oof/nhvw15_24h.npz, construidas de a una:
#   m12_nucleo_horas24.py --vida-media 15 --procesos 12 --salida oof/nhw15_24h.npz
#   m12_nucleo_horas24.py --vida-media 15 --entradas "U:U,V;V:U,V" --procesos 12 --salida oof/nhvw15_24h.npz
# Uso (desde la raíz del repo): bash experiments/colas/juez179.sh
source experiments/colas/paquete_151.inc
# it. 179: miembros nh24w15 y nh24vw15 = val de las bases de 15 d en las horas evaluadas (mismos idx que los vigentes)
$P - <<'PY'
import numpy as np
for base, ref, sal in (("nhw15_24h", "nh24w25", "nh24w15"), ("nhvw15_24h", "nh24vw", "nh24vw15"), ("nhvw25_24h", "nh24vw", "nh24vw_chk")):
    b = np.load(f"experiments/oof/{base}.npz")
    for suf, folds in (("", ("F2", "F3")), ("_f1", ("F1",))):
        r = np.load(f"experiments/oof/{ref}{suf}.npz"); ia = r["oof_idx"].tolist()
        pos = {}
        for F in folds:
            for j, k in enumerate(b[f"{F}_val_idx"].tolist()):
                pos[k] = (F, j)
        P = np.stack([b[f"{pos[k][0]}_val_P"][pos[k][1]] for k in ia]).astype(np.float32)
        np.savez_compressed(f"experiments/oof/{sal}{suf}.npz", oof_idx=r["oof_idx"], oof_P=P)
        print(sal + suf, len(ia), "max |Δ| con", ref, float(np.abs(P - r["oof_P"]).max()))
PY
B9=$(echo "$B" | sed -e 's#nh24w=oof/nh24w25.npz,oof/nh24w25_f1.npz#nh24w=oof/nh24w15.npz,oof/nh24w15_f1.npz#' -e 's#nh24vw=oof/nh24vw.npz,oof/nh24vw_f1.npz#nh24vw=oof/nh24vw15.npz,oof/nh24vw15_f1.npz#')
echo "$B9" | tr ' ' '\n' | grep -E "^nh24"
$P experiments/b7_especialistas_hora.py $B9 2>&1 | grep -v Warning | tee $L/vm15_miembros_regla.txt
