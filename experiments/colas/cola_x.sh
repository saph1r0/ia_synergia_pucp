#!/bin/bash
# Cola X (29-11, 21:30): especialistas por hora (noche UTC 4–14) y por régimen (viento fuerte ×3). Espera a la cola W.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG="$1"
until grep -q "COLA_W_TERMINADA" "$LOG" 2>/dev/null; do sleep 15; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre x_t3c_noche   $G0 --horas-ent 4-14 --folds F2,F3 --semillas 0,1,2
corre x_vesp_fuerte $G0 --vars U,V --peso-fuerte 3 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_X_TERMINADA"
