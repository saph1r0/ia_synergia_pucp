#!/bin/bash
# It. 230 · rn18_t3c = ResNet-18 preentrenada con la receta de t3c (relieve y lugar). Uso: bash experiments/colas/cola_rnt.sh <folds> <semillas> <nombre>
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
T3C="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --sobre gfs --resnet ${PROF:-18}"
if [ "$1" = final ]; then F=(--folds "" --final); else F=(--folds "$1"); fi
echo "$(date +%H:%M) inicia $3"
$P $S $T3C "${F[@]}" --semillas $2 --nombre $3 > $L/$3_log.txt 2>&1
echo "$(date +%H:%M) fin $3: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$3_log.txt | cut -c1-200 | tr '\n' ' ')"
echo "$(date +%H:%M) COLA_RNT_$3_TERMINADA"
