#!/bin/bash
# Objetivo 0.53, iteración 40: especialista de media jornada (12–23 UTC, 50 épocas ≈ 25 épocas de t3c en datos), esquema α
# a las 12, 15, 18 y 21 UTC. La 35 mostró que a las 03 UTC una ventana ancha (00–06) rinde más que una de 5 h.
# Regla (escrita antes): sobre el paquete de la 35 (α a las 03 con h0006), 46 días Δ ≥ +0.001 e IC90 > 0.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre h1223 --horas-ent 12-23 --epocas 50 --cada 25 --folds F2,F3 --semillas 0,1,2
corre h1223_f1 --horas-ent 12-23 --epocas 50 --cada 25 --folds F1 --semillas 0,1,2
echo "$(date +%H:%M) FIN_COLA_H1223"
