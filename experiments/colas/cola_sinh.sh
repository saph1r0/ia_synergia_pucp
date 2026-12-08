#!/bin/bash
# It. 224 · t3sn_sinh = t3sn sin la hora como entrada (--feats gfs_ventana): la ablación que falta en la familia
# «menos entradas» (A13 quitó relieve y lugar y es lo único que se trasladó al LB en #29–#31). Cribado F2/F3.
# Uso: bash experiments/colas/cola_sinh.sh <semillas> <sufijo>
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
corre t3sn_sinh_$2 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana --folds F2,F3 --semillas $1
echo "$(date +%H:%M) COLA_SINH_$2_TERMINADA"
