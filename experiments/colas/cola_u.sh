#!/bin/bash
# Cola U (29-11, 20:55): A2b · bagging por 5 bloques de tiempo sin dejar fuera nunca el más reciente (bloques 0–3),
# 2 semillas por bloque = 8 redes, F2/F3.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre a_bag2 $G0 --bolsas 5 --bolsa-sin-ultimo --folds F2,F3 --semillas 0,1,2,3,4,5,6,7
echo "$(date +%H:%M) COLA_U_TERMINADA"
