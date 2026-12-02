#!/bin/bash
# Cola O (29-11, plan v5.1): I3 · TTA con el GFS desplazado ±⅛ y ±¼ de celda sobre t3c (3 semillas, F2/F3),
# guardando los modelos por fold para reusarlos.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|TTA|Guardado|Error|Traceback' $L/$1_log.txt | head -6)"; }
corre o_t3c_tta $G0 --folds F2,F3 --semillas 0,1,2 --guardar-folds --tta 0.125,0.25
echo "$(date +%H:%M) COLA_O_TERMINADA"
