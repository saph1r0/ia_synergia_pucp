#!/bin/bash
# It. 224: une t3sn_sinh (s0 mauri-hp, s1 lap-don, s2 maurice-hp) y compara F2/F3 con ab_sinnada (mismas semillas).
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
trae () { for i in 1 2 3; do timeout 300 scp -q -o ConnectTimeout=10 "$1:$2/experiments/oof/$3" $L/ && return 0; sleep 5; done; echo "no se pudo traer $3 de $1"; return 1; }
trae mauri-hp Proyectos/repos/ia_synergia_pucp t3sn_sinh_s0.npz
trae lap-don Documents/baba/ia_synergia_pucp t3sn_sinh_s1.npz
trae maurice-hp Documentos/Hackathons/ia_synergia_pucp t3sn_sinh_s2.npz
$P experiments/unir_semillas.py oof/t3sn_sinh_s0.npz oof/t3sn_sinh_s1.npz oof/t3sn_sinh_s01.npz
$P experiments/unir_semillas.py oof/t3sn_sinh_s01.npz oof/t3sn_sinh_s2.npz oof/t3sn_sinh_3s.npz
$P - <<'PY'
import sys; sys.path.insert(0, "experiments"); import numpy as np, datos as D
d = D.cargar(); Y = d["Ytr"]; f = {x["nombre"]: x for x in D.folds()}
def sc(n):
    z = np.load(f"experiments/oof/{n}.npz"); pos = {k: i for i, k in enumerate(z["oof_idx"])}
    return [D.score(z["oof_P"][[pos[i] for i in f[k]["val_eval"]]], Y[f[k]["val_eval"]])["score_oficial"] for k in ("F2", "F3")]
a, b = sc("ab_sinnada"), sc("t3sn_sinh_3s")
print(f"cribado 224: t3sn_sinh F2 {b[0]:.4f} F3 {b[1]:.4f} | t3sn F2 {a[0]:.4f} F3 {a[1]:.4f} | Δ {b[0]-a[0]:+.4f} {b[1]-a[1]:+.4f}")
PY
