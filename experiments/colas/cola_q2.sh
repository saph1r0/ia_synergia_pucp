#!/bin/bash
# Cola Q2 (29-11, 19:00): I1 corregido (1 día por lote, EMA 0.9985) y después I5 (NCL λ = 0.3).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[23]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-160 | head -4)"; }
corre q_gru_l1 $G0 --ema 0.9985 --recurrente --lote-dias 1 --epocas 30 --folds F2,F3 --semillas 0,1,2
corre r_ncl03  $G0 --ema 0.999 --epocas 25 --ncl 0.3 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_Q2_TERMINADA"
