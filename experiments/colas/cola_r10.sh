#!/bin/bash
# It. 205 (PC) · rht (especialista RH,T, receta de cola_j.sh) con las semillas 5-9 en F2/F3. Log: experiments/logs/cola_r10_pc.txt
cd "$(dirname "$0")/../.."
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
RHT="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --vars RH,T"
corre j_rht_s59 $RHT --folds F2,F3 --semillas 5,6,7,8,9
echo "$(date +%H:%M) COLA_R10_TERMINADA"
