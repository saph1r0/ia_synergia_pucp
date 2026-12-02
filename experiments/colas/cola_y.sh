#!/bin/bash
# Cola Y (29-11, 22:05): red plana de alta resolución (16 bloques) como miembro diverso. Espera a la cola X.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG="$1"
until grep -q "COLA_X_TERMINADA" "$LOG" 2>/dev/null; do sleep 15; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre y_plana16 $G0 --plana 16 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_Y_TERMINADA"
