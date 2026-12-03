#!/bin/bash
# Cola J (madrugada del 29-11): después de la cola I. Más especialistas sobre T3c, como el de U,V que sí sumó a la mezcla.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_I="$1"
until grep -q "COLA_I_TERMINADA" "$LOG_I" 2>/dev/null; do sleep 30; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre j_esp_rht $G0 --vars RH,T --folds F2,F3 --semillas 0,1,2
corre j_esp_v   $G0 --vars V   --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_J_TERMINADA"
