#!/bin/bash
# Fase A3 (plan v4): calendario de épocas sobre la config del #3 (T3a). Un trabajo pesado a la vez.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
C="--sobre gfs --static 8 --ridge-in --ridge oof/ridge_M1w_24h.npz --coords --wd 0.05 --drop 0.3 --ema 0.999 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $C ${@:2} --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV' $L/$1_log.txt)"; }
corre t4_e25 --epocas 25
corre t4_e20 --epocas 20
echo "$(date +%H:%M) COLA_A3_TERMINADA"
