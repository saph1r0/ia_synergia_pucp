#!/bin/bash
# It. 204 (PC) · t3sn con más pasado en el GFS fino (--lags=-4..2; con "=" porque el valor empieza con "-"). Espera a cola_l10.
cd "$(dirname "$0")/../.."
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
while ! grep -q TERMINADA experiments/logs/cola_l10_pc.txt 2>/dev/null; do sleep 30; done
corre t3sn_l4 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora --lags=-4,-3,-2,-1,0,1,2 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_L4_TERMINADA"
