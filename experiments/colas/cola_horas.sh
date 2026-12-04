#!/bin/bash
# Objetivo 0.53, iteración 29: especialistas por hora (t3c entrenada con h−2..h+2), F2/F3 y F1, 3 semillas.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_horas.sh 9 15 6 12
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
for h in "$@"; do
  n=$(printf "h%02d" $h); r="$((h-2))-$((h+2))"
  corre $n --horas-ent $r --epocas 120 --cada 40 --folds F2,F3 --semillas 0,1,2
  corre ${n}_f1 --horas-ent $r --epocas 120 --cada 40 --folds F1 --semillas 0,1,2
done
echo "$(date +%H:%M) FIN_COLA_HORAS"
