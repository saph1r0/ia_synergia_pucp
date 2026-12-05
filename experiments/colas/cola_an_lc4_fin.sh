#!/bin/bash
# Final de an_lc4 (todo el train → test, 5 semillas). Uso: PY=.venv/Scripts/python bash experiments/colas/cola_an_lc4_fin.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz --epocas 25 --lc 4"
echo "$(date +%H:%M) inicia an_lc4_fin"
$P $S $T --folds "" --final --semillas 0,1,2,3,4 --nombre an_lc4_fin > $L/an_lc4_fin_log.txt 2>&1
grep -E "Error|Traceback|Guardado" $L/an_lc4_fin_log.txt
echo "$(date +%H:%M) FIN_COLA_AN_LC4_FIN"
