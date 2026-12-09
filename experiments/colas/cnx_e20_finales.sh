#!/bin/bash
# It. 239: finales de cnx_e20 repartidos: PC s0–2 (tras el ViT), L1 s3 y L2 s4 (tras su parte de cnx_e20_resto.sh).
cd "$(dirname "$0")/../.." || exit 1
L=experiments/logs; O="--convnext t"
esperar () { until grep -q "$2" "$L/$1" 2>/dev/null; do sleep 20; done; }
R1='cd /c/Users/mauri/Proyectos/repos/ia_synergia_pucp'; R2='cd /c/Users/mario/Documents/baba/ia_synergia_pucp'
( esperar cola_cnxe20_resto_l1.txt COLA_ENC_cnx_e20_s3_TERMINADA
  ssh mauri-hp "$R1 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' final 3 cnx_e20_fin_s3" > $L/cola_cnxe20_fin_l1.txt 2>&1 ) &
( esperar cola_cnxe20_resto_l2.txt COLA_ENC_cnx_e20_s4_TERMINADA
  ssh lap-don "$R2 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' final 4 cnx_e20_fin_s4" > $L/cola_cnxe20_fin_l2.txt 2>&1 ) &
( esperar cola_vit_s0_pc.txt COLA_ENC_vit_sn_s0_TERMINADA
  EPOCAS=20 bash experiments/colas/cola_enc.sh "$O" final 0,1,2 cnx_e20_fin_s012 > $L/cola_cnxe20_fin_pc.txt 2>&1 ) &
wait
echo CNX_E20_FINALES_TERMINADOS
