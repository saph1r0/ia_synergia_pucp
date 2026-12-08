#!/bin/bash
# It. 229: une rn50_sn (s0 maurice-hp, s1 lap-don, s2 PC) y criba en m10 encima de rn34 + rn18 (0.5165 · 0.5035).
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
trae () { for i in 1 2 3; do timeout 300 scp -q -o ConnectTimeout=10 "$1:$2/experiments/oof/$3" $L/ && return 0; sleep 5; done; echo "no se pudo traer $3 de $1"; return 1; }
trae maurice-hp Documentos/Hackathons/ia_synergia_pucp rn50_sn_s0.npz
trae lap-don Documents/baba/ia_synergia_pucp rn50_sn_s1.npz
$P experiments/unir_semillas.py oof/rn50_sn_s0.npz oof/rn50_sn_s1.npz oof/rn50_sn_s01.npz
$P experiments/unir_semillas.py oof/rn50_sn_s01.npz oof/rn50_sn_s2.npz oof/rn50_sn_3s.npz
$P - <<'PY'
import sys; sys.path.insert(0, "experiments"); import numpy as np, datos as D
d = D.cargar(); Y = d["Ytr"]; f = {x["nombre"]: x for x in D.folds()}
z = np.load("experiments/oof/rn50_sn_3s.npz"); pos = {k: i for i, k in enumerate(z["oof_idx"])}
print("rn50 sola (3 semillas):", [round(D.score(z["oof_P"][[pos[i] for i in f[k]["val_eval"]]], Y[f[k]["val_eval"]])["score_oficial"], 4) for k in ("F2", "F3")])
PY
bash experiments/colas/criba_m10.sh rn34=oof/k_rn34_sn.npz rn18=oof/rn18_sn.npz rn50=oof/rn50_sn_3s.npz > $L/c229_rn50.txt
echo "cribado 229 (base rn34 + rn18: 0.5165 · 0.5035): $(cat $L/c229_rn50.txt)"
