#!/bin/bash
# Cola H (30-11, madrugada): predicción directa como miembro diverso. Espera a la cadena de la noche (#12).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG="$1"
until grep -q "CADENA_NOCHE_TERMINADA" "$LOG" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre media --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -2)"; }
corre h_media $G0 --folds F2,F3 --semillas 0,1,2
BASE=submissions/sub_12_plan_v6.json
[ -f $BASE ] || BASE=submissions/sub_09_8_con_10_semillas.json
R=$($P experiments/a4_miembro_nuevo.py h=oof/h_media.npz --iw 0 --sub $BASE 2>&1 | grep "Δ F2"); echo "$(date +%H:%M) junio (sobre $BASE): $R"
if $P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R"; then
  corre h_media_f1 $G0 --folds F1 --semillas 0,1,2
  R1=$($P experiments/a5_control_f1.py --nuevo h=oof/h_media.npz,oof/h_media_f1.npz 2>&1 | grep -E "^  #9 \+ h  "); echo "$(date +%H:%M) F1: $R1"
  if $P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0 else 1)" "$R1"; then
    corre h_media_fin $G0 --folds "" --final --semillas 0,1,2,3,4
    M=$($P -c "import json;print(' '.join(json.load(open('$BASE'))['modelos']))")
    $P experiments/m10_ensamble.py $M h=oof/h_media.npz:oof/h_media_fin_test.npz --csv submissions/sub_13_plan_v6.csv 2>&1 | grep -E "ENSAMBLE|CSV" | cut -c1-300
    $P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_09_8_con_10_semillas.csv"); b = pd.read_csv("submissions/sub_13_plan_v6.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #9:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]])
PY
    echo "$(date +%H:%M) CSV #13 LISTO: submissions/sub_13_plan_v6.csv"
  else echo "$(date +%H:%M) H NO PASA F1"; fi
else echo "$(date +%H:%M) H NO PASA junio"; fi
echo "CADENA_H_TERMINADA"
