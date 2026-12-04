#!/bin/bash
# Objetivo 0.53, iteración 32: especialista de viento (receta de vesp = t3c + --vars U,V) con la pérdida ponderada por
# recencia (vida media 60 d, relativa al final del entrenamiento de cada fold: ventana expansiva, sin fuga). 3 semillas.
# Regla (escrita antes): como miembro nuevo del #20 (b4 --nuevo, con h00 a las 00 UTC) 46 días Δ ≥ +0.001 sobre el #20
# (+0.00231 del #20 + 0.001 = +0.00331 vs #17 en b4) e IC90 > 0. Espera a la cola del final de h03.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q "FIN_COLA_FIN_HORAS" $L/cola_fin_h03_run.txt 2>/dev/null; do read -t 60 < /dev/zero 2>/dev/null || sleep 60; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs --epocas 25 --vars U,V --vida-media 60"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre vesp_vm60 --folds F2,F3 --semillas 0,1,2
corre vesp_vm60_f1 --folds F1 --semillas 0,1,2
echo "$(date +%H:%M) FIN_COLA_VESP_VM60"
