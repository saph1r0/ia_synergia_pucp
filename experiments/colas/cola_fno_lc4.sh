#!/bin/bash
# Objetivo 0.53, iteración 66: FNO (receta de fno_v1) + cabeza lineal local (--lc 4) como miembro global nuevo del
# paquete de la 65. Regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (b7 --nuevo) sin
# empeorar folds. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_fno_lc4.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_FIN_H0006X3 $L/cola_fin_h0006x3.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --fno 32,12,10,4 --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs --epocas 25 --lc 4"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
corre fno_lc4 --folds F2,F3 --semillas 0,1,2
corre fno_lc4_f1 --folds F1 --semillas 0,1,2
$P experiments/b7_especialistas_hora.py 3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz \
  --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz --nuevo fno_lc4=oof/fno_lc4.npz,oof/fno_lc4_f1.npz 2>&1 | grep -v Warning | tee $L/fno_lc4_regla.txt
echo "$(date +%H:%M) FIN_COLA_FNO_LC4"
