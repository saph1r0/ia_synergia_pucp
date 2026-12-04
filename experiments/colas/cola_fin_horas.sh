#!/bin/bash
# Finales de los especialistas por hora (todo el train → test, 5 semillas). Uso: bash cola_fin_horas.sh 3 6 9 ...
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
for h in "$@"; do
  n=$(printf "h%02d_fin" $h); echo "$(date +%H:%M) inicia $n"
  $P $S $T --horas-ent $((h-2))-$((h+2)) --epocas 120 --cada 40 --folds "" --final --semillas 0,1,2,3,4 --nombre $n > $L/${n}_log.txt 2>&1
  grep -E "Error|Traceback|Guardado" $L/${n}_log.txt
done
echo "$(date +%H:%M) FIN_COLA_FIN_HORAS"
