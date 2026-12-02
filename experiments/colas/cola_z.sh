#!/bin/bash
# Cola Z (29-11, 22:10): experto de noche con los mismos pasos de entrenamiento que t3c (55 épocas). Espera a la cola Y.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG="$1"
until grep -q "COLA_Y_TERMINADA" "$LOG" 2>/dev/null; do sleep 15; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre z_t3c_noche55 $G0 --epocas 55 --horas-ent 4-14 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_Z_TERMINADA"
