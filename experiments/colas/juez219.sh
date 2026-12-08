#!/bin/bash
# It. 219: trae los OOF de las laptops, une semillas y corre el cribado y el juez (miembro extra de la configuración del #31).
# Uso: bash experiments/colas/juez219.sh [cribado|todo]
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
trae () { for i in 1 2 3; do timeout 300 scp -q -o ConnectTimeout=10 "$1:$2/experiments/oof/$3" $L/ && return 0; sleep 5; done; echo "no se pudo traer $3 de $1"; return 1; }
trae mauri-hp Proyectos/repos/ia_synergia_pucp t3sn_dannv_s0.npz
trae lap-don Documents/baba/ia_synergia_pucp t3sn_dannv_s1.npz
$P experiments/unir_semillas.py oof/t3sn_dannv_s0.npz oof/t3sn_dannv_s1.npz oof/t3sn_dannv_s01.npz
$P experiments/unir_semillas.py oof/t3sn_dannv_s01.npz oof/t3sn_dannv_s2.npz oof/t3sn_dannv_3s.npz
$P - <<'PY'
import sys; sys.path.insert(0, "experiments"); import numpy as np, datos as D
d = D.cargar(); Y = d["Ytr"]; f = {x["nombre"]: x for x in D.folds()}
def sc(n):
    z = np.load(f"experiments/oof/{n}.npz"); pos = {k: i for i, k in enumerate(z["oof_idx"])}
    return [D.score(z["oof_P"][[pos[i] for i in f[k]["val_eval"]]], Y[f[k]["val_eval"]])["score_oficial"] for k in ("F2", "F3")]
a, b = sc("ab_sinnada"), sc("t3sn_dannv_3s")
print(f"cribado 219 (semillas 0–2): t3sn_dannv F2 {b[0]:.4f} F3 {b[1]:.4f} | t3sn F2 {a[0]:.4f} F3 {a[1]:.4f} | Δ {b[0]-a[0]:+.4f} {b[1]-a[1]:+.4f}")
PY
[ "$1" = todo ] || exit 0
$P experiments/unir_semillas.py oof/t3sn_dannv_3s.npz oof/k_t3sn_dannv34.npz oof/t3sn_dannv_5s.npz
trae maurice-hp Documentos/Hackathons/ia_synergia_pucp t3sn_dann_fin_a_test.npz
$P experiments/unir_finales.py oof/t3sn_dann_fin_test.npz oof/t3sn_dann_fin_a_test.npz:3 oof/t3sn_dann_fin_b_test.npz:2
source experiments/colas/paquete_24.inc
$P experiments/b7_especialistas_hora.py $B24 --nuevo nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz --nuevo t3sn=oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz \
  --nuevo t3sn_dannv=oof/t3sn_dannv_5s.npz,oof/k_t3sn_dannv_f1.npz > $L/j219_dannv.txt 2>&1
tail -1 $L/j219_dannv.txt | cut -c1-260
