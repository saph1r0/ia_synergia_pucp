#!/bin/bash
# Objetivo 0.53, iteración 19: FNO sobre la base mezclada 50/50 análogos + ridge_w (oof/base_an_rw.npz; F1 0.463,
# F2 0.451, F3 0.431: mejor que cada base sola). Regla (escrita antes de correr): miembro nuevo encima del #20
# (a7 con fno_an5 en la base) "-> PASA" y 46 días Δ ≥ +0.001 → finales y #21.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --fno 32,12,10,4 --coords --wd 0.05 --drop 0.3 --ema 0.999"
B="--sobre ridge --ridge-in --ridge oof/base_an_rw.npz --epocas 30"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $F $B "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre fno_anrw --folds F2,F3 --semillas 0,1,2
corre fno_anrw_f1 --folds F1 --semillas 0,1,2
$P experiments/a7_regla_combinada.py fno_anrw=oof/fno_anrw.npz,oof/fno_anrw_f1.npz --sub submissions/sub_17_fno_u2w_corr.json \
  --extra fno=oof/fno_v1.npz,oof/fno_v1_f1.npz --extra fno_u2=oof/fno_u2.npz,oof/fno_u2_f1.npz \
  --extra fno_u2w=oof/fno_u2w.npz,oof/fno_u2w_f1.npz --extra fno_an=oof/fno_an5.npz,oof/fno_an5_f1.npz 2>&1 | grep -v Warning | tee $L/fno_anrw_regla.txt
echo "$(date +%H:%M) FIN_COLA_FNO_ANRW"
