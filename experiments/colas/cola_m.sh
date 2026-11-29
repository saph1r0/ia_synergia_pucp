#!/bin/bash
# Cola M (29-11, plan "lo que no consideramos"): épocas propias de cada especialista y un especialista de viento
# sobre la base del #2 (la más distinta). 3 semillas, F2/F3; se comparan contra las versiones de 3 semillas actuales
# (f_vesp: 25 ép.; j_esp_rht: 25 ép.) dentro de la mezcla del #8.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
GB="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --gfs17 16 $F"
RID="--ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre m_vesp_e20 $GB --epocas 20 --vars U,V $CV
corre m_rht_e30  $GB --epocas 30 --vars RH,T $CV
corre m_vesp_e15 $GB --epocas 15 --vars U,V $CV
corre m_u2_vesp  $RID --vars U,V $CV
echo "$(date +%H:%M) COLA_M_TERMINADA"
