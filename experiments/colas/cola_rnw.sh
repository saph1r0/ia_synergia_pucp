#!/bin/bash
# It. 227 · rn18w_lc4_sn = receta de nhw_lc4_sn (base núcleo con recencia nhw25_24h + cabeza local lc4, sin relieve ni lugar)
# con codificador ResNet-18 preentrenado. Uso: bash experiments/colas/cola_rnw.sh <folds F2,F3|F1|final> <semillas> <nombre>
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
SN="--wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --lc 4 --feats gfs_ventana,hora --sobre ridge --ridge-in --ridge oof/nhw25_24h.npz --resnet 18"
if [ "$1" = final ]; then F=(--folds "" --final); else F=(--folds "$1"); fi
echo "$(date +%H:%M) inicia $3"
$P $S $SN "${F[@]}" --semillas $2 --nombre $3 > $L/$3_log.txt 2>&1
echo "$(date +%H:%M) fin $3: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$3_log.txt | cut -c1-200 | tr '\n' ' ')"
echo "$(date +%H:%M) COLA_RNW_$3_TERMINADA"
