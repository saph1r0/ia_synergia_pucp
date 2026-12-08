#!/bin/bash
# Sexta tanda: corre m7 con una receta completa dada. Uso: bash experiments/colas/cola_gen.sh "<opciones>" <folds|final> <semillas> <nombre>
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof; export PYTHONUTF8=1
if [ "$2" = final ]; then F=(--folds "" --final); else F=(--folds "$2"); fi
echo "$(date +%H:%M) inicia $4"
$P $S $1 ${EXTRA:-} "${F[@]}" --semillas $3 --nombre $4 > $L/$4_log.txt 2>&1
echo "$(date +%H:%M) fin $4: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$4_log.txt | cut -c1-200 | tr '\n' ' ')"
echo "$(date +%H:%M) COLA_GEN_$4_TERMINADA"
