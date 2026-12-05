#!/bin/bash
# Iteración 64: finales (todo el train → test, 5 semillas) de las dos variantes del especialista 00–06 UTC que entran en
# el promedio h0006x3 (h0006 + h0006l3 + h0006sd; el final de h0006 ya existe: oof/h0006_fin_test.npz).
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_fin_h0006x3.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs --epocas 120 --cada 40 --horas-ent 0-6"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S ${T/dem_abrigo/$3} $2 --folds "" --final --semillas 0,1,2,3,4 --nombre $1 > $L/$1_log.txt 2>&1; grep -E "Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-200; }
corre h0006l3_fin "--lags=-3,-2,-1,0,1,2" dem_abrigo
corre h0006sd_fin "" dem_abrigo,secuencia_dia
echo "$(date +%H:%M) FIN_COLA_FIN_H0006X3"
