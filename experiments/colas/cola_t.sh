#!/bin/bash
# Cola T (29-11, apuesta paralela): A1 U-Net + 2 bloques de atención en el cuello; A2 bagging por 5 bloques de tiempo.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_S="$1"
until grep -q "COLA_S_TERMINADA" "$LOG_S" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre a_att2 $G0 --atencion 2 --folds F2,F3 --semillas 0,1,2
corre a_bag  $G0 --bolsas 5 --folds F2,F3 --semillas 0,1,2,3,4
echo "$(date +%H:%M) COLA_T_TERMINADA"
