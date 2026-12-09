#!/bin/bash
# It. 251: poda de miembros sobre la configuración del #37 (juez b7 con --quitar, uno por vez). Salida: oof/poda37_<m>.txt
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
source experiments/colas/paquete_24.inc
VIG="--nuevo nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz --nuevo t3sn=oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz --nuevo rn34=oof/rn34_sn_s59.npz,oof/rn34_sn_f1_s59.npz --nuevo rn18=oof/rn18_sn_5s.npz,oof/rn18_sn_f1.npz"
for m in ${MIEMBROS:-u2 fno_u2 nh24w t3c b3 u3 fno_an fno an_lc4 vesp_lc4 lc4 fno_u2w nhw_lc4_sn nh24k6w nh24vw t3sn vesp rht rn34 rn18}; do
  Q=$m; [ -n "$QUITADOS" ] && Q=$QUITADOS,$m
  $P experiments/b7_especialistas_hora.py $B24 $VIG --quitar $Q > $L/poda37_$m.txt 2>&1
  echo "sin $m: $(tail -1 $L/poda37_$m.txt | grep -oE 'Δ F1.*P\(Δ>0\) [0-9.]+')"
done
echo PODA37_TERMINADA
