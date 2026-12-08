#!/bin/bash
# Sexta tanda (it. 235+): U-Net con otro codificador preentrenado, receta de t3sn (sin relieve ni lugar).
# Uso: bash experiments/colas/cola_enc.sh "<opciones del codificador>" <folds F2,F3|F1|final> <semillas> <nombre>
#   p. ej. bash experiments/colas/cola_enc.sh "--convnext t" F2,F3 0 cnx_sn_s0
#   final → --folds "" --final (guarda oof/<nombre>_test.npz)
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
SN="--sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas ${EPOCAS:-25} --gfs17 16 --feats gfs_ventana,hora $1"
if [ "$2" = final ]; then F=(--folds "" --final); else F=(--folds "$2"); fi
echo "$(date +%H:%M) inicia $4"
$P $S $SN ${EXTRA:-} "${F[@]}" --semillas $3 --nombre $4 > $L/$4_log.txt 2>&1
echo "$(date +%H:%M) fin $4: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$4_log.txt | cut -c1-200 | tr '\n' ' ')"
echo "$(date +%H:%M) COLA_ENC_$4_TERMINADA"
