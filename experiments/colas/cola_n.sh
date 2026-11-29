#!/bin/bash
# Cola N (29-11): semillas 5–9 de los finales (todo el train) de los 3 miembros con más peso en la mezcla del #8
# (t3c, especialista U,V y especialista RH,T: ~90 % de Σw²·σ² de la mezcla). Mismos comandos que e_t3c_final,
# f_vesp_final y k_esp_rht_final, solo cambian las semillas. El test de 10 semillas = promedio de ambos archivos.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E 'Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre n_t3c_s59  $G0            --folds "" --final --semillas 5,6,7,8,9
corre n_vesp_s59 $G0 --vars U,V  --folds "" --final --semillas 5,6,7,8,9
corre n_rht_s59  $G0 --vars RH,T --folds "" --final --semillas 5,6,7,8,9
echo "$(date +%H:%M) COLA_N_TERMINADA"
