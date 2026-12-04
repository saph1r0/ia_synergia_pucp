#!/bin/bash
# Objetivo 0.53, iteración 49: especialista de las 03 UTC con ventana 00–09 y pesos gaussianos por hora (centro 03, σ 2.5 h)
# en la pérdida: más datos que 00–06 pero con el foco en las 03 UTC (la curva por ancho de ventana tuvo su pico en 00–06).
# Regla (escrita antes): reemplaza a h0006 si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
G="--horas-ent 0-9 --horas-sigma 2.5 --horas-centro 3 --epocas 100 --cada 50"
corre h03g $G --folds F2,F3 --semillas 0,1,2
corre h03g_f1 $G --folds F1 --semillas 0,1,2
$P experiments/b7_especialistas_hora.py 3=oof/h03g.npz,oof/h03g_f1.npz --solo-alfa 2>&1 | grep -v Warning
echo "$(date +%H:%M) FIN_COLA_H03G"
