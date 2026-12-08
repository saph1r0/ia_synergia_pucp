#!/bin/bash
# It. 244: cnx_sd3e20 (ConvNeXt-T, profundidad estocástica 0.3, 20 épocas), F2/F3: L1 s0, L2 s1, PC s2, tras los finales de la 239.
cd "$(dirname "$0")/../.." || exit 1
L=experiments/logs; O="--convnext t --cnx-sd 0.3"
esperar () { until grep -q "$2" "$L/$1" 2>/dev/null; do sleep 20; done; }
R1='cd /c/Users/mauri/Proyectos/repos/ia_synergia_pucp'; R2='cd /c/Users/mario/Documents/baba/ia_synergia_pucp'
( esperar cola_cnxe20_fin_l1.txt COLA_ENC_cnx_e20_fin_s3_TERMINADA
  ssh mauri-hp "$R1 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F2,F3 0 cnx_sd3e20_s0 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F1 0 cnx_sd3e20_f1_s0" > $L/cola_244_l1.txt 2>&1 ) &
( esperar cola_cnxe20_fin_l2.txt COLA_ENC_cnx_e20_fin_s4_TERMINADA
  ssh lap-don "$R2 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F2,F3 1 cnx_sd3e20_s1 && EPOCAS=20 bash experiments/colas/cola_enc.sh '$O' F1 1 cnx_sd3e20_f1_s1" > $L/cola_244_l2.txt 2>&1 ) &
( esperar cola_cnxe20_fin_pc.txt COLA_ENC_cnx_e20_fin_s012_TERMINADA
  EPOCAS=20 bash experiments/colas/cola_enc.sh "$O" F2,F3 2 cnx_sd3e20_s2 > $L/cola_244_pc.txt 2>&1 && EPOCAS=20 bash experiments/colas/cola_enc.sh "$O" F1 2 cnx_sd3e20_f1_s2 >> $L/cola_244_pc.txt 2>&1 ) &
wait
echo COLA_244_TERMINADA
