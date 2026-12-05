#!/bin/bash
# Objetivo 0.53, iteración 53: especialista de las 00 UTC con el GFS de la hora sola (--lags=0). A las 00 UTC el WRF es su
# estado inicial = GFS de esa hora interpolado: los lags t±1, t±2 solo agregan ruido. Candidato extra de la mezcla propia
# de las 00 UTC (b7 --mas00) encima del #21. Regla (escrita antes): acumulable si mejora al #21 en ≥ +0.0002 en los
# 46 días sin empeorar folds; envío solo si el acumulado llega a ≥ +0.001 sobre el #21.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_h00l0.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre h00l0 --horas-ent 0-0 --lags=0 --epocas 400 --cada 100 --folds F2,F3 --semillas 0,1,2
corre h00l0_f1 --horas-ent 0-0 --lags=0 --epocas 400 --cada 100 --folds F1 --semillas 0,1,2
$P experiments/b7_especialistas_hora.py 3=oof/k_h0006_t3c.npz,oof/k_h0006_t3c_f1.npz --solo-alfa --mas00 oof/h00l0.npz,oof/h00l0_f1.npz 2>&1 | grep -v Warning | tee $L/h00l0_regla.txt
echo "$(date +%H:%M) FIN_COLA_H00L0"
