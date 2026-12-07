#!/bin/bash
# It. 212 (PC) · lc4 sin relieve ni lugar sobre la base ridge con viento. Log: experiments/logs/cola_rw_pc.txt
cd "$(dirname "$0")/../.."
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
corre rw_lc4_sn --sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --lc 4 --feats gfs_ventana,hora --folds F1,F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_RW_TERMINADA"
