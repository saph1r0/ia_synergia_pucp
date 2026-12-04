#!/bin/bash
# Objetivo 0.53, iteración 27: especialista del arranque del WRF (horas 01–05 UTC), usado solo a las 03 UTC.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre h03 --horas-ent 1-5 --epocas 120 --cada 40 --folds F2,F3 --semillas 0,1,2
corre h03_f1 --horas-ent 1-5 --epocas 120 --cada 40 --folds F1 --semillas 0,1,2
$P experiments/b4_hora00.py --hora 3 --sub submissions/sub_20_global.json --mas h03=oof/h03.npz,oof/h03_f1.npz 2>&1 | grep -v Warning | tee $L/h03_regla.txt
echo "$(date +%H:%M) FIN_COLA_H03"
