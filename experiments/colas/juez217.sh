#!/bin/bash
# It. 217: une la ResNet-34 (rn34_sn) de Kaggle: F2/F3 s0–2 (v30) + s3–4 (Kaggle-2 v23), F1 s0–4 (v32), final s0–4 (Kaggle-2 v22);
# corre el juez como miembro extra de la configuración del #31 y, si pasa (≥ +0.0002 sin empeorar folds), arma el #36.
# Uso: bash experiments/colas/juez217.sh <dir con F1> <dir con s3–4> <dir con el final>
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
T=$(mktemp -d); for x in 1 2 3; do d=${!x}; unzip -o -q "$d"/resultado_rn34_sn.zip -d $T/$x || exit 1; done
cp $T/1/k_rn34_sn_f1.npz $L/ && cp $T/2/k_rn34_sn.npz $L/k_rn34_sn_s34.npz && cp $T/3/k_rn34_sn_fin_test.npz $L/ || exit 1
cp $T/1/k_rn34_sn_f1_log.txt $T/3/k_rn34_sn_fin_log.txt $L/ 2>/dev/null; rm -rf $T
grep -hE "^F[123]:" $L/k_rn34_sn_f1_log.txt | cut -c1-120
$P experiments/unir_semillas.py oof/k_rn34_sn.npz oof/k_rn34_sn_s34.npz oof/k_rn34_sn_5s.npz
source experiments/colas/paquete_24.inc
VIG="--nuevo nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz --nuevo t3sn=oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz"
$P experiments/b7_especialistas_hora.py $B24 $VIG --nuevo rn34=oof/k_rn34_sn_5s.npz,oof/k_rn34_sn_f1.npz > $L/j217_rn34.txt 2>&1
echo "juez 217: $(tail -1 $L/j217_rn34.txt | cut -c1-220)"
