#!/bin/bash
# Cola V (29-11, 21:25): I1 de Mauricio (m11_convgru.py, su configuración y criterio de cola_q_mau.sh) en la laptop,
# porque en Kaggle va mucho más lento. 25 épocas, F2/F3, semillas 0–2.
P=.venv/bin/python; S=experiments/m11_convgru.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[23]|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -4)"; }
corre v_mau_gru_e25 $G0 --epocas 25 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_V_TERMINADA"
