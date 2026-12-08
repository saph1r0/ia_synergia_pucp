#!/bin/bash
# It. 239: resto de cnx_e20 (F1 s0–4, F2/F3 s3–4, final s0–4) repartido en la PC, L1 y L2 apenas se liberan.
cd "$(dirname "$0")/../.." || exit 1
L=experiments/logs; O="--convnext t"
esperar () { until grep -q "$2" "$L/$1" 2>/dev/null; do sleep 20; done; }
R1='cd /c/Users/mauri/Proyectos/repos/ia_synergia_pucp'; R2='cd /c/Users/mario/Documents/baba/ia_synergia_pucp'
( esperar cola_cnxe20_l1.txt COLA_ENC_cnx_e20_s1_TERMINADA
  ssh mauri-hp "$R1 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F1 0,1,2 cnx_e20_f1_s012 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F2,F3 3 cnx_e20_s3" > $L/cola_cnxe20_resto_l1.txt 2>&1 ) &
( esperar cola_cnxe20_l2.txt COLA_ENC_cnx_sd3_s0_TERMINADA
  ssh lap-don "$R2 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F1 3,4 cnx_e20_f1_s34 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F2,F3 4 cnx_e20_s4" > $L/cola_cnxe20_resto_l2.txt 2>&1 ) &
( esperar cola_vit_s0_pc.txt COLA_ENC_vit_sn_s0_TERMINADA
  EPOCAS=20 bash experiments/colas/cola_enc.sh "$O" final 0,1,2,3,4 cnx_e20_fin > $L/cola_cnxe20_fin_pc.txt 2>&1 ) &
wait
echo CNX_E20_RESTO_TERMINADO
