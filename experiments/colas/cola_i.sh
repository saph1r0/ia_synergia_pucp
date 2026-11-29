#!/bin/bash
# Cola I (madrugada del 29-11): después de la cola H.
#  1) Optuna sobre T3c (m5 de Sophia): 30 pruebas en F3 con 1 semilla y poda Hyperband. Sin --amp, para que la
#     confirmación use exactamente los mismos cálculos que la referencia T3c.
#  2) Confirmación del top-3 en F2,F3 con semillas 0,1,2 (se compara pareado contra T3c con c6_comparar.py).
#  3) Miembros de viento de Sophia sobre T3c: S3 (pérdida de velocidad y dirección, λ chicos) y E2 (DenseLoss α 0.25).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_H="$1"
until grep -q "COLA_H_TERMINADA" "$LOG_H" 2>/dev/null; do sleep 30; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
BASE="--sobre gfs --static 8 --coords --gfs17 16 $F"
G0="$BASE --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
echo "$(date +%H:%M) inicia Optuna (30 pruebas)"
$P experiments/m5_optuna_unet.py --estudio t3c --pruebas 30 --base-args "$BASE" > $L/optuna_t3c_log.txt 2>&1
echo "$(date +%H:%M) fin Optuna: $(grep -E '^mejor|Error|Traceback' $L/optuna_t3c_log.txt | head -2)"
$P experiments/m5_optuna_unet.py --estudio t3c --confirmar 3 > $L/optuna_t3c_confirmar_log.txt 2>&1
echo "$(date +%H:%M) fin confirmación top-3: $(grep -E '^CV|Error|Traceback' $L/optuna_t3c_confirmar_log.txt | tr '\n' ' ' | head -c 400)"
corre i_s3_veldir $G0 --perdida-viento vel_dir --lam-vel 0.2 --lam-dir 0.2 --folds F2,F3 --semillas 0,1,2
corre i_e2_dl025  $G0 --peso-viento 0.25 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_I_TERMINADA"
