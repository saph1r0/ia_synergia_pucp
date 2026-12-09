#!/bin/bash
# It. 222 · vesp_dannv = vesp (receta t3c + --vars U,V) + DANN λ 0.1 con el bloque val como objetivo. Cribado F2/F3, semillas 0–2.
# Uso: bash experiments/colas/cola_vdannv.sh <semillas> <sufijo>
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
T3C="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
corre vesp_dannv_$2 $T3C --vars U,V --dann 0.1 --dann-objetivo val --folds F2,F3 --semillas $1
echo "$(date +%H:%M) COLA_VDANNV_$2_TERMINADA"
