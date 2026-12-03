#!/bin/bash
# Cola K (29-11): después de la cola J. Final (todo el train, 5 semillas) del especialista RH,T, que pasó como miembro
# de la mezcla (0.5005 → 0.5026: F2 +0.0022, F3 +0.0019). El final del especialista V se agrega a mano si pasa.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_J="$1"
until grep -q "COLA_J_TERMINADA" "$LOG_J" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre k_esp_rht_final $G0 --vars RH,T --folds "" --final --semillas 0,1,2,3,4
echo "$(date +%H:%M) COLA_K_TERMINADA"
