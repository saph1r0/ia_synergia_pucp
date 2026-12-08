#!/bin/bash
# It. 225: une rn18_sn (F2/F3 s0–2 + s3–4, F1 s0–4, final s0–4; todo en la PC) y corre el juez encima de la configuración del #36.
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
$P experiments/unir_semillas.py oof/rn18_sn.npz oof/rn18_sn_s34.npz oof/rn18_sn_5s.npz
grep -hE "^F1:" $L/rn18_sn_f1_log.txt | cut -c1-120
source experiments/colas/paquete_24.inc
VIG="--nuevo nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz --nuevo t3sn=oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz --nuevo rn34=oof/rn34_sn_s59.npz,oof/rn34_sn_f1_s59.npz"
$P experiments/b7_especialistas_hora.py $B24 $VIG --nuevo rn18=oof/rn18_sn_5s.npz,oof/rn18_sn_f1.npz > $L/j225_rn18.txt 2>&1
echo "juez 225 (encima del #36): $(tail -1 $L/j225_rn18.txt | cut -c1-220)"
