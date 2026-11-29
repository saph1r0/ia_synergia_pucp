#!/bin/bash
# Fase B (continuación) sobre la base B3 (GFS + GFS 17×13, 25 ép.). Un trabajo pesado a la vez.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
G="$G0 --ridge-in --ridge oof/ridge_M1w_24h.npz"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre b3_final   $G --folds "" --final --semillas 0,1,2,3,4
corre c_t3c      $G0 $CV
corre c_ctx      $G --contexto $CV
corre c_pr05     $G --peso-regimen 0.5 $CV
corre c_s16      $G --static 16 $CV
echo "$(date +%H:%M) COLA_C_TERMINADA"
