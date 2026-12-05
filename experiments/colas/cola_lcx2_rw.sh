#!/bin/bash
# Iteraciones 70 (t3c_lcx2) y 78 (rw_lc4) en local: Kaggle quedó en cola sin arrancar. Reglas en el registor.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_lcx2_rw.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_NH_LC4 $L/cola_nh_lc4.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $F "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
B="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz --nuevo vesp_lc4=oof/k_vesp_lc4_m.npz,oof/k_vesp_lc4_f1_m.npz --nuevo an_lc4=oof/an_lc4.npz,oof/an_lc4_f1.npz --nuevo nh24w=oof/nh24w25.npz,oof/nh24w25_f1.npz"
corre lcx2 --sobre gfs --lc=-2 --folds F2,F3 --semillas 0,1,2
corre lcx2_f1 --sobre gfs --lc=-2 --folds F1 --semillas 0,1,2
$P experiments/b7_especialistas_hora.py $B --nuevo lcx2=oof/lcx2.npz,oof/lcx2_f1.npz 2>&1 | grep -v Warning | tee $L/lcx2_regla.txt
corre rw_lc4 --sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz --lc 4 --folds F2,F3 --semillas 0,1,2
corre rw_lc4_f1 --sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz --lc 4 --folds F1 --semillas 0,1,2
$P experiments/b7_especialistas_hora.py $B --nuevo rw_lc4=oof/rw_lc4.npz,oof/rw_lc4_f1.npz 2>&1 | grep -v Warning | tee $L/rw_lc4_regla.txt
echo "$(date +%H:%M) FIN_COLA_LCX2_RW"
