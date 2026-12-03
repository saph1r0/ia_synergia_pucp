#!/bin/bash
# OJO (29-11, 18:40): I2 ya se corrió con la versión de Angelo (colas/cola_p.sh, p_t3c_abrdin) y NO pasa (F2 −0.0024 / F3 −0.0040).
# Cola O (I2 de propuestas_sub10.md): abrigo del relieve según la dirección del viento GFS(t) (Sx de Winstral en
# 8 sectores, 2 canales: barlovento y sotavento). Cribado pareado contra c_t3c y f_vesp (mismas semillas 0,1,2).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,abrigo_dinamico"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre o_t3c_abd  $G0 $CV
corre o_vesp_abd $G0 --vars U,V $CV
echo "$(date +%H:%M) COLA_O_TERMINADA"
