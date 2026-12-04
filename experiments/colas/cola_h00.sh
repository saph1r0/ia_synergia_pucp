#!/bin/bash
# Objetivo 0.53, iteración 15: especialista de las 00 UTC (reinicio del WRF). t3c entrenada solo con las 00 UTC (~1/24 de
# las horas → 400 épocas ≈ los pasos de t3c). Se usa SOLO a las 00 UTC como candidato extra de la mezcla de esa hora (#19).
# Regla (escrita antes de correr): b4_hora00 "00 propio + extras" con h00, 46 días Δ ≥ +0.0023 (#19 = +0.0013, +0.001 más)
# e IC90 > 0. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_h00.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre h00 --horas-ent 0-0 --epocas 400 --cada 100 --folds F2,F3 --semillas 0,1,2
corre h00_f1 --horas-ent 0-0 --epocas 400 --cada 100 --folds F1 --semillas 0,1,2
$P experiments/b4_hora00.py --mas h00=oof/h00.npz,oof/h00_f1.npz 2>&1 | grep -v Warning | tee $L/h00_regla.txt
echo "$(date +%H:%M) FIN_COLA_H00"
