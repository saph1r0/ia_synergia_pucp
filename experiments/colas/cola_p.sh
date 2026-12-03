#!/bin/bash
# Cola P (29-11, plan v5.1): I2 · abrigo dinámico (Sx a barlovento y sotavento según la dirección del GFS de cada hora)
# como feature de t3c; 3 semillas en F2/F3, pareadas con o_t3c_tta (misma configuración sin la feature).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_O="$1"
until grep -q "COLA_O_TERMINADA" "$LOG_O" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,abrigo_dinamico"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre p_t3c_abrdin $G0 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_P_TERMINADA"
