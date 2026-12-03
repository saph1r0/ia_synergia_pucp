#!/bin/bash
# Plan J (experiments/PLAN_J_PAPERS.md): J1 base MicroMet, J2 C-Mixup, J3 SAM. Un entrenamiento a la vez.
# Requiere: data/ de Kaggle, .venv con requirements.txt y los OOF del #17 en experiments/oof/
# (o_t3c_tta, fno_v1, fno_u2, fno_u2w y sus _f1, y los de sub_12_plan_v6.json).
# Uso: bash experiments/colas/cola_plan_j.sh [j1|j2|j3|todo]   (por defecto: todo, en ese orden)
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
QUE=${1:-todo}
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25"
FNO="--fno 32,12,10,4"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "MicroMet|^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-120; }
EX="--extra fno=oof/fno_v1.npz,oof/fno_v1_f1.npz --extra fno_u2=oof/fno_u2.npz,oof/fno_u2_f1.npz --extra fno_u2w=oof/fno_u2w.npz,oof/fno_u2w_f1.npz"

# ---- J1 · miembros nuevos sobre la base MicroMet: regla de 46 días contra el #17 -> final de 5 semillas si pasa
if [[ $QUE == j1 || $QUE == todo ]]; then
  for n in j1_t3c_mm j1_fno_mm; do
    X=$T; [[ $n == j1_fno_mm ]] && X="$T $FNO"
    corre $n    $X --sobre micromet --folds F2,F3 --semillas 0,1,2
    corre ${n}_f1 $X --sobre micromet --folds F1 --semillas 0,1,2
    $P experiments/a7_regla_combinada.py $n=oof/$n.npz,oof/${n}_f1.npz $EX 2>&1 | grep -v Warning | tail -1 | tee $L/${n}_regla.txt
    grep -q -- "-> PASA$" $L/${n}_regla.txt && corre ${n}_fin $X --sobre micromet --folds "" --final --semillas 0,1,2,3,4
  done
fi

# ---- J2 / J3 · reemplazo de t3c: cribado pareado contra o_t3c_tta (≥ +0.002 en F2 y en F3)
if [[ $QUE == j2 || $QUE == todo ]]; then
  corre j2_t3c_cmix01 $T --sobre gfs --cmixup 0.1 --folds F2,F3 --semillas 0,1,2
  corre j2_t3c_cmix03 $T --sobre gfs --cmixup 0.3 --folds F2,F3 --semillas 0,1,2
  $P experiments/c6_comparar.py base=oof/o_t3c_tta.npz cmix01=oof/j2_t3c_cmix01.npz cmix03=oof/j2_t3c_cmix03.npz 2>&1 | grep -v Warning
fi
if [[ $QUE == j3 || $QUE == todo ]]; then
  corre j3_t3c_sam05 $T --sobre gfs --sam 0.05 --folds F2,F3 --semillas 0,1,2
  corre j3_t3c_sam02 $T --sobre gfs --sam 0.02 --folds F2,F3 --semillas 0,1,2
  $P experiments/c6_comparar.py base=oof/o_t3c_tta.npz sam05=oof/j3_t3c_sam05.npz sam02=oof/j3_t3c_sam02.npz 2>&1 | grep -v Warning
fi
echo "$(date +%H:%M) FIN_COLA_J"
