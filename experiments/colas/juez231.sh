#!/bin/bash
# It. 231: une rn18_np (s0–1 lap-don, s2 maurice-hp), compara con rn18 preentrenada (mismas semillas) y criba en m10 encima de rn34 + rn18.
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
trae () { for i in 1 2 3; do timeout 300 scp -q -o ConnectTimeout=10 "$1:$2/experiments/oof/$3" $L/ && return 0; sleep 5; done; echo "no se pudo traer $3 de $1"; return 1; }
trae lap-don Documents/baba/ia_synergia_pucp rn18_np_s01.npz
trae maurice-hp Documentos/Hackathons/ia_synergia_pucp rn18_np_s2.npz
$P experiments/unir_semillas.py oof/rn18_np_s01.npz oof/rn18_np_s2.npz oof/rn18_np_3s.npz
$P - <<'PY'
import sys; sys.path.insert(0, "experiments"); import numpy as np, datos as D
d = D.cargar(); Y = d["Ytr"]; f = {x["nombre"]: x for x in D.folds()}
def sc(n):
    z = np.load(f"experiments/oof/{n}.npz"); pos = {k: i for i, k in enumerate(z["oof_idx"])}
    return [D.score(z["oof_P"][[pos[i] for i in f[k]["val_eval"]]], Y[f[k]["val_eval"]])["score_oficial"] for k in ("F2", "F3")]
a, b = sc("rn18_sn"), sc("rn18_np_3s")
print(f"231 sola: sin preentreno F2 {b[0]:.4f} F3 {b[1]:.4f} | preentrenada F2 {a[0]:.4f} F3 {a[1]:.4f} | Δ {b[0]-a[0]:+.4f} {b[1]-a[1]:+.4f}")
PY
bash experiments/colas/criba_m10.sh rn34=oof/k_rn34_sn.npz rn18=oof/rn18_sn.npz rn18np=oof/rn18_np_3s.npz > $L/c231_rn18np.txt
echo "cribado 231 (base rn34 + rn18: 0.5165 · 0.5035): $(cat $L/c231_rn18np.txt)"
