#!/bin/bash
# Objetivo 0.53, iteración 58: especialista del reinicio (h0006: t3c con 00–06 UTC, 120 épocas) sobre la base núcleo
# (GFS interpolado como el WPS; a las 00 UTC el WRF ES esa base) en vez de la bilineal. Esquema α a las 03 UTC (b7) encima
# del paquete de la 54. Regla (escrita antes): reemplaza a h0006 si el paquete mejora en ≥ +0.0002 en los 46 días sin
# empeorar folds. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_h0006nb.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_NUCLEO $L/cola_nucleo.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre nucleo --ridge oof/nucleo_24h.npz"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-200; }
corre h0006nb --horas-ent 0-6 --epocas 120 --cada 40 --folds F2,F3 --semillas 0,1,2
corre h0006nb_f1 --horas-ent 0-6 --epocas 120 --cada 40 --folds F1 --semillas 0,1,2
$P experiments/b7_especialistas_hora.py 3=oof/h0006nb.npz,oof/h0006nb_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz 2>&1 | grep -v Warning | tee $L/h0006nb_regla.txt
echo "$(date +%H:%M) FIN_COLA_H0006NB"
