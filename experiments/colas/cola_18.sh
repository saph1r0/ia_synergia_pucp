#!/bin/bash
# Hacia el #18: fno_u2g (regla de 46 días) y semillas 5–9 de las 3 FNO. Un entrenamiento a la vez.
cd "$(dirname "$0")/../.." || exit 1
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --fno 32,12,10,4 --coords --wd 0.05 --drop 0.3 --ema 0.999"
G0="--sobre gfs --static 8 --gfs17 16 --epocas 25"; U2="--sobre ridge --ridge-in --epocas 30"
U2W="$U2 --ridge oof/ridge_M1w_24h.npz"; U2G="$U2 --gfs17 16"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-110; }
corre fno_u2g $F $U2G --folds F2,F3 --semillas 0,1,2
corre fno_u2g_f1 $F $U2G --folds F1 --semillas 0,1,2
$P experiments/a7_regla_combinada.py fno_u2g=oof/fno_u2g.npz,oof/fno_u2g_f1.npz --extra fno=oof/fno_v1.npz,oof/fno_v1_f1.npz \
   --extra fno_u2=oof/fno_u2.npz,oof/fno_u2_f1.npz --extra fno_u2w=oof/fno_u2w.npz,oof/fno_u2w_f1.npz 2>&1 | grep -v Warning | tail -1 | tee $L/fno_u2g_regla.txt
grep -q -- "-> PASA$" $L/fno_u2g_regla.txt && corre fno_u2g_fin $F $U2G --folds "" --final --semillas 0,1,2,3,4
corre fno_v1_fin59 $F $G0 --folds "" --final --semillas 5,6,7,8,9
corre fno_u2_fin59 $F $U2 --folds "" --final --semillas 5,6,7,8,9
corre fno_u2w_fin59 $F $U2W --folds "" --final --semillas 5,6,7,8,9
echo FIN_COLA18
