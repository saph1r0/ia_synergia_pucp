#!/bin/bash
# DANN en la FNO (fno_v1 con --dann 0.1, pareado con oof/fno_v1.npz) y F1 de t3c con DANN (control de mayo de la etapa 2).
# Espera a cola_dann2.sh. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_dann3.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q "FIN_COLA_DANN2" $L/cola_dann2_run.txt 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || sleep 30; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre fno_dann01 --fno 32,12,10,4 --dann 0.1 --folds F2,F3 --semillas 0,1,2
$P experiments/c6_comparar.py base=oof/fno_v1.npz fno_dann01=oof/fno_dann01.npz 2>&1 | grep -v Warning | tail -6
$P experiments/a10_juez_doble.py fno=oof/fno_dann01.npz --sub submissions/sub_17_fno_u2w_corr.json 2>&1 | grep -v Warning
corre pd_t3c_dann01_f1 --dann 0.1 --folds F1 --semillas 0,1,2
echo "$(date +%H:%M) FIN_COLA_DANN3"
