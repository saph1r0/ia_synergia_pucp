#!/bin/bash
# Sexta tanda: juez b7 sobre la configuración del #45 (#44 + sr_le330dem, it. 298) con miembros nuevos.
# Uso: bash experiments/colas/juez_37.sh <salida.txt> nombre=val.npz,f1.npz [nombre2=...]
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
source experiments/colas/paquete_24.inc
VIG="--nuevo nhw_lc4_sn=${NHWSN:-oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz} --nuevo t3sn=${T3SN:-oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz} --nuevo rn34=oof/rn34_sn_s59.npz,oof/rn34_sn_f1_s59.npz --nuevo rn18=${RN18:-oof/rn18_sn_5s.npz,oof/rn18_sn_f1.npz} --nuevo sr_edsr=oof/sr_edsr_5s.npz,oof/sr_edsr_5s.npz --nuevo sr_edsr30=oof/sr_edsr30_5s.npz,oof/sr_edsr30_5s.npz --nuevo sr_le330=oof/sr_le330_5s.npz,oof/sr_le330_5s.npz --nuevo sr_le340=oof/sr_le340_5s.npz,oof/sr_le340_5s.npz --nuevo sr_le330dem=oof/sr_le330dem_5s.npz,oof/sr_le330dem_5s.npz"
SAL=$1; shift
N=""; for m in "$@"; do N="$N --nuevo $m"; done
$P experiments/b7_especialistas_hora.py $B24 $VIG $N > $L/$SAL 2>&1
echo "juez ($*) encima del #45: $(tail -1 $L/$SAL | cut -c1-230)"
