#!/bin/bash
# Cola L (29-11): después de la cola K. Los especialistas por variable son lo único que suma a la mezcla:
#  - semillas 3–4 del especialista RH,T (para estimar sus pesos con 5 semillas, como los demás miembros)
#  - especialistas solo T y solo RH (¿separarlos da más diversidad que RH,T juntos?)
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_K="$1"
until grep -q "COLA_K_TERMINADA" "$LOG_K" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre l_esp_rht_s34 $G0 --vars RH,T --folds F2,F3 --semillas 3,4
corre l_esp_t       $G0 --vars T  --folds F2,F3 --semillas 0,1,2
corre l_esp_rh      $G0 --vars RH --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_L_TERMINADA"
