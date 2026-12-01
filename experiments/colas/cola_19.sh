#!/bin/bash
# Hacia el #19: especialista de viento sin la hora y OOF de 5 semillas para las FNO ridge. Un entrenamiento a la vez.
cd "$(dirname "$0")/../.." || exit 1
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
SH="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,dem,dem_desc,viento_relieve,dem_abrigo --vars U,V"
FR="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --fno 32,12,10,4 --coords --wd 0.05 --drop 0.3 --ema 0.999 --sobre ridge --ridge-in --epocas 30"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-110; }
# 1) especialista de viento sin la hora
corre vesp_sinh $SH --folds F2,F3 --semillas 0,1,2,3,4
corre vesp_sinh_f1 $SH --folds F1 --semillas 0,1,2
$P experiments/a8_compuesto_vars.py $L/vesp_sinh.npz $L/t3c_5s.npz $L/c_vesp_sinh.npz U,V > /dev/null
$P experiments/a8_compuesto_vars.py $L/vesp_sinh_f1.npz $L/s_t3c_f1.npz $L/c_vesp_sinh_f1.npz U,V > /dev/null
EX="--extra fno=oof/fno_v1.npz,oof/fno_v1_f1.npz --extra fno_u2=oof/fno_u2.npz,oof/fno_u2_f1.npz --extra fno_u2w=oof/fno_u2w.npz,oof/fno_u2w_f1.npz"
$P experiments/a7_regla_combinada.py vesp_sinh=oof/c_vesp_sinh.npz,oof/c_vesp_sinh_f1.npz $EX 2>&1 | grep -v Warning | tail -1 | tee $L/vesp_sinh_regla.txt
echo "  (informativo) como reemplazo de vesp en el #17:"; $P experiments/a10_juez_doble.py vesp=oof/c_vesp_sinh.npz --sub submissions/sub_17_fno_u2w_corr.json 2>&1 | grep -v Warning | head -2
grep -q -- "-> PASA$" $L/vesp_sinh_regla.txt && corre vesp_sinh_fin $SH --folds "" --final --semillas 0,1,2,3,4
# 2) OOF de 5 semillas para fno_u2 y fno_u2w
corre fno_u2_s34 $FR --folds F2,F3 --semillas 3,4
corre fno_u2w_s34 $FR --ridge oof/ridge_M1w_24h.npz --folds F2,F3 --semillas 3,4
$P - <<'PY'
import numpy as np
L = "experiments/oof/"
for n in ("fno_u2", "fno_u2w"):
    a, b = np.load(L + f"{n}.npz"), np.load(L + f"{n}_s34.npz"); assert (a["oof_idx"] == b["oof_idx"]).all()
    P = np.mean([a[f"oof_P_s{s}"] for s in (0, 1, 2)] + [b[f"oof_P_s{s}"] for s in (3, 4)], 0)
    np.savez_compressed(L + f"{n}_5s.npz", oof_idx=a["oof_idx"], oof_P=P); print(f"{n}_5s: OOF de 5 semillas")
PY
echo "  #17 con las FNO ridge en OOF de 5 semillas:"; $P experiments/a10_juez_doble.py fno_u2=oof/fno_u2_5s.npz fno_u2w=oof/fno_u2w_5s.npz --sub submissions/sub_17_fno_u2w_corr.json 2>&1 | grep -v Warning | head -2
echo FIN_COLA19
