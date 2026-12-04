#!/bin/bash
# Finales del #20 (todo el train → test, 5 semillas): fno_an (FNO sobre análogos) y h00 (especialista de 00 UTC).
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999"
echo "$(date +%H:%M) inicia fno_an_fin"
$P $S $F --fno 32,12,10,4 --sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz --epocas 30 --folds "" --final --semillas 0,1,2,3,4 --nombre fno_an_fin > $L/fno_an_fin_log.txt 2>&1
grep -E "Error|Traceback|Guardado" $L/fno_an_fin_log.txt
echo "$(date +%H:%M) inicia h00_fin"
$P $S $F --static 8 --gfs17 16 --sobre gfs --horas-ent 0-0 --epocas 400 --cada 100 --folds "" --final --semillas 0,1,2,3,4 --nombre h00_fin > $L/h00_fin_log.txt 2>&1
grep -E "Error|Traceback|Guardado" $L/h00_fin_log.txt
echo "$(date +%H:%M) FIN_COLA_FIN_20"
