#!/bin/bash
# It. 254: S a las 03 UTC = ½·h0006x3 + ½·h0006rn34 (3 semillas) en el esquema α, juez encima del #37.
cd "$(dirname "$0")/../.." || exit 1
until grep -q "COLA_RN_h0006rn34_s2_TERMINADA" experiments/logs/cola_254_pc.txt 2>/dev/null; do sleep 30; done
P=../.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
cd experiments
$P unir_semillas.py oof/h0006rn34_s0.npz oof/h0006rn34_s1.npz oof/h0006rn34_s01.npz > /dev/null
$P unir_semillas.py oof/h0006rn34_s01.npz oof/h0006rn34_s2.npz oof/h0006rn34_3s.npz
$P promediar_miembros.py oof/h03mix_val.npz oof/h0006x3.npz:0.5 oof/h0006rn34_3s.npz:0.5
$P promediar_miembros.py oof/h03mix_f1.npz oof/h0006x3_f1.npz:0.5 oof/h0006rn34_3s.npz:0.5
cd ..
source experiments/colas/paquete_24.inc
B=${B24/3=oof\/h0006x3.npz,oof\/h0006x3_f1.npz/3=oof\/h03mix_val.npz,oof\/h03mix_f1.npz}
VIG="--nuevo nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz --nuevo t3sn=oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz --nuevo rn34=oof/rn34_sn_s59.npz,oof/rn34_sn_f1_s59.npz --nuevo rn18=oof/rn18_sn_5s.npz,oof/rn18_sn_f1.npz"
.venv/Scripts/python.exe experiments/b7_especialistas_hora.py $B $VIG > experiments/oof/j254_h03mix.txt 2>&1
echo "$(date +%H:%M) 254: $(tail -1 experiments/oof/j254_h03mix.txt | cut -c1-230)"
