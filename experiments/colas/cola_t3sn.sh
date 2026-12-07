#!/bin/bash
# It. 181 · t3sn = t3c sin relieve ni lugar (A13 ab_sinnada) como miembro global. Reparto (7-12):
#   PC: F1 (5 semillas) · L1: F2,F3 semillas 3,4 · L2: final s0,1 · L3: final s2,3,4
# Las semillas 0-2 de F2,F3 son oof/ab_sinnada.npz (A13). Se unen con experiments/unir_semillas.py.
cd "$(dirname "$0")/../.."
export PYTHONUTF8=1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
T="--sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
corre ${1:-t3sn_f1} $T --folds ${2:-F1} --semillas ${3:-0,1,2,3,4}
