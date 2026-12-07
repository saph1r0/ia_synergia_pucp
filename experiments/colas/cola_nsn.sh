#!/bin/bash
# It. 185 · nhw_lc4_sn (nhw_lc4 sin relieve ni lugar) completo: F2,F3 s0-2 (L1, cribado) + s3,4 (L2), F1 5 semillas
# (L1), final s0,1 (L3) y s2,3,4 (PC). Uso en la PC: bash experiments/colas/cola_nsn.sh
cd "$(dirname "$0")/../.."
export PYTHONUTF8=1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
SN="--wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --lc 4 --feats gfs_ventana,hora --sobre ridge --ridge-in --ridge oof/nhw25_24h.npz"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
corre nhw_lc4_sn_fin_b $SN --folds "" --final --semillas 2,3,4
