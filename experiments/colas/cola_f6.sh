#!/bin/bash
# Cola F (plan v6, 29-11, 23:15): t3c + forzamiento solar por píxel (sol directo, memoria del calentamiento, cielo visible).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,sol,cielo_visible"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[23]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-150 | head -4)"; }
corre f_t3c_sol $G0 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_F_TERMINADA"
