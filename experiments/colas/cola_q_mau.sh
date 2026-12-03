#!/bin/bash
# Cola Q (I1 de propuestas_sub10.md): U-Net de t3c + ConvGRU que recorre las horas del día desde el reinicio del WRF
# (experiments/m11_convgru.py). Misma configuración y semillas que c_t3c; la muestra es un día (24 horas), así que hay
# ~130 pasos por época en vez de ~180: se prueban 25 y 40 épocas. Si no entra en 8 GB: --amp.
P=.venv/bin/python; S=experiments/m11_convgru.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --gfs17 16 $F"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre q_gru_e25 $G0 --epocas 25 $CV
corre q_gru_e40 $G0 --epocas 40 $CV
echo "$(date +%H:%M) COLA_Q_TERMINADA"
