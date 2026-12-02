#!/bin/bash
# Cola R (29-11, plan v5.1): I5 · par de U-Net (configuración t3c) con aprendizaje de correlación negativa, λ = 0.3.
# 3 semillas en F2/F3; el miembro es el promedio del par. Criterio: +0.001 en F2 y F3 dentro de la mezcla.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_Q="$1"
until grep -q "COLA_Q_TERMINADA" "$LOG_Q" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre r_ncl03 $G0 --ncl 0.3 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_R_TERMINADA"
