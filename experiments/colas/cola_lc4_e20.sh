#!/bin/bash
# Iteración 72: t3c_lc4 con 20 épocas (la curva de lc4 tiene su pico en la ép. 20 y después sobreajusta), en lugar de lc4.
# Regla (escrita antes): reemplaza a lc4 si el paquete mejora en ≥ +0.0002 en los 46 días sin empeorar folds.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_lc4_e20.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_FNO_LC4_FIN $L/cola_fno_lc4_fin.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs --epocas 20 --lc 4"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
corre lc4e20 --folds F2,F3 --semillas 0,1,2
corre lc4e20_f1 --folds F1 --semillas 0,1,2
B="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo vesp_lc4=oof/k_vesp_lc4_m.npz,oof/k_vesp_lc4_f1_m.npz"
$P experiments/b7_especialistas_hora.py $B --nuevo lc4e20=oof/lc4e20.npz,oof/lc4e20_f1.npz 2>&1 | grep -v Warning | tee $L/lc4e20_regla.txt
echo "$(date +%H:%M) FIN_COLA_LC4_E20"
