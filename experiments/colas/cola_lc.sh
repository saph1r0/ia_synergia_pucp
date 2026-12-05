#!/bin/bash
# Objetivo 0.53, iteración 62: t3c + cabeza lineal local (m7 --lc 4: por píxel, combinación lineal propia de las 4×4
# celdas GFS vecinas de cada variable en los 5 lags, sumada a la salida). Regla (escrita antes): etapa 1 = cribado pareado
# con o_t3c_tta (c6) ≥ +0.002 en F2 y en F3, o miembro nuevo ≥ +0.0005 en F2 y F3; si pasa → F1, regla de 46 días y
# versiones --lc de vesp y rht. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_lc.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_NUCLEO $L/cola_nucleo.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs --epocas 25"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
corre t3c_lc4 --lc 4 --folds F2,F3 --semillas 0,1,2
$P experiments/c6_comparar.py base=oof/o_t3c_tta.npz t3c_lc4=oof/t3c_lc4.npz 2>&1 | grep -v Warning | tee $L/t3c_lc4_cribado.txt
echo "$(date +%H:%M) FIN_COLA_LC"
