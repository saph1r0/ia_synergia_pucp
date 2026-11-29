#!/bin/bash
# Cola H (plan v5): después de la cola G. Semillas 3–4 del especialista U,V (aceptación, una sola vez) y finales para el #7.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_G="$1"
until grep -q "COLA_G_TERMINADA" "$LOG_G" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre f_vesp_s34 $G0 --vars U,V --folds F2,F3 --semillas 3,4
if grep -q "gana en F2 y F3? True" "$LOG_G"; then corre g_t3c_final_todas $G0 --pred-todas --folds "" --final --semillas 0,1,2,3,4; fi
corre f_vesp_final $G0 --vars U,V --folds "" --final --semillas 0,1,2,3,4
echo "$(date +%H:%M) COLA_H_TERMINADA"
