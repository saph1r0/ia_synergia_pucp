#!/bin/bash
# Cola F (plan v5): base T3c (U-Net sobre GFS + GFS 17×13, sin ridge de entrada, 25 ép.). Ordenada por valor esperado.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16"
RID="--ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre f_forz      $G0 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,forzamiento_dia $CV
corre e_u2g       $RID --gfs17 16 $CV
corre f_vesp      $G0 $F --vars U,V $CV
corre e_sinfut    $G0 $F --lags -2,-1,0 $CV
corre e_t3c_s34   $G0 $F --folds F2,F3 --semillas 3,4
corre e_ctx       $G0 $F --contexto $CV
corre e_s16       $G0 $F --static 16 $CV
corre e_pr05      $G0 $F --peso-regimen 0.5 $CV
echo "$(date +%H:%M) COLA_F_TERMINADA"
