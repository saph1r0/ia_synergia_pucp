#!/bin/bash
# Cola E (plan v4): nueva base = T3c (U-Net sobre GFS + GFS 17×13, SIN ridge de entrada, 25 ép.).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
RID="--ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre e_t3c_final $G0 --folds "" --final --semillas 0,1,2,3,4
corre e_t3c_s34   $G0 --folds F2,F3 --semillas 3,4
corre e_ctx       $G0 --contexto $CV
corre e_s16       $G0 --static 16 $CV
corre e_sinfut    $G0 --lags -2,-1,0 $CV
corre e_u2g       $RID --gfs17 16 $CV
corre e_pr05      $G0 --peso-regimen 0.5 $CV
echo "$(date +%H:%M) COLA_E_TERMINADA"
