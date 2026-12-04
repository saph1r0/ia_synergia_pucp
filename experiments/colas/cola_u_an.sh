#!/bin/bash
# Objetivo 0.53, iteración 14: U-Net de t3c sobre análogos (la FNO sobre análogos fue mucho mejor sola que fno_u2).
# Regla (escrita antes de correr): (a) reemplazo de t3c: c6 vs o_t3c_tta ≥ +0.002 en F2 y F3; o (b) miembro nuevo:
# a7 "-> PASA" y 46 días Δ ≥ +0.001. Si pasa → final 5 semillas y #20 (sobre el #19).
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_u_an.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25"
B="--sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T $B "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre u_an --folds F2,F3 --semillas 0,1,2
$P experiments/c6_comparar.py base=oof/o_t3c_tta.npz u_an=oof/u_an.npz 2>&1 | grep -v Warning | tail -6
corre u_an_f1 --folds F1 --semillas 0,1,2
$P experiments/a7_regla_combinada.py u_an=oof/u_an.npz,oof/u_an_f1.npz --sub submissions/sub_17_fno_u2w_corr.json \
  --extra fno=oof/fno_v1.npz,oof/fno_v1_f1.npz --extra fno_u2=oof/fno_u2.npz,oof/fno_u2_f1.npz \
  --extra fno_u2w=oof/fno_u2w.npz,oof/fno_u2w_f1.npz 2>&1 | grep -v Warning | tee $L/u_an_regla.txt
echo "$(date +%H:%M) FIN_COLA_U_AN"
