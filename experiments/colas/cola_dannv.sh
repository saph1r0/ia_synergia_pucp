#!/bin/bash
# It. 219 · t3sn_dannv = t3sn + DANN λ 0.1 con el bloque val como dominio objetivo (simulación fiel del final de la 215).
# F1 (semillas 0–4) corre en Kaggle (synergia-kaggle-cola-2, trabajo t3sn_dannv). F2/F3 local, una semilla por máquina:
# Uso: bash experiments/colas/cola_dannv.sh <semilla>   → oof/t3sn_dannv_s<semilla>.npz
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
SN="--sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora --dann 0.1 --dann-objetivo val"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
corre t3sn_dannv_s$1 $SN --folds F2,F3 --semillas $1
echo "$(date +%H:%M) COLA_DANNV_s$1_TERMINADA"
