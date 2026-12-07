#!/bin/bash
# It. 210 (PC) · t3sn con ventana angosta del GFS fino (--lags=-1,0,1). Log: experiments/logs/cola_l1_pc.txt
cd "$(dirname "$0")/../.."
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
corre t3sn_l1 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora --lags=-1,0,1 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_L1_TERMINADA"
# It. 211 · t3sn con 8 canales en el codificador del GFS grueso (0: −0.012; 32: F2 + / F3 −)
corre t3sn_g8 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 8 --feats gfs_ventana,hora --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_G8_TERMINADA"
