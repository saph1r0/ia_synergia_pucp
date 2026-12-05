#!/bin/bash
# Iteración 85: t3c_lc4 + ajuste fino con los últimos 30 días del train (3 épocas, lr 2e-4) en lugar de lc4.
# Regla (escrita antes): reemplaza a lc4 si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_lc4af.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_LCX2_RW $L/cola_lcx2_rw.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs --epocas 25 --lc 4 --ajuste-fino 30,3,2e-4"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-260; }
corre lc4af --folds F2,F3 --semillas 0,1,2
corre lc4af_f1 --folds F1 --semillas 0,1,2
B="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo vesp_lc4=oof/k_vesp_lc4_m.npz,oof/k_vesp_lc4_f1_m.npz --nuevo an_lc4=oof/an_lc4.npz,oof/an_lc4_f1.npz --nuevo nh24w=oof/nh24w25.npz,oof/nh24w25_f1.npz"
echo "lc4af en lugar de lc4:"; $P experiments/b7_especialistas_hora.py $B --nuevo lc4af=oof/lc4af.npz,oof/lc4af_f1.npz 2>&1 | grep -v Warning | tee $L/lc4af_regla.txt
echo "lc4af además de lc4:"; $P experiments/b7_especialistas_hora.py $B --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz --nuevo lc4af=oof/lc4af.npz,oof/lc4af_f1.npz 2>&1 | grep -v Warning | tee -a $L/lc4af_regla.txt
echo "$(date +%H:%M) FIN_COLA_LC4AF"
