#!/bin/bash
# Cadena automática (29-11, 21:30): si la I1 de Mauricio (cola V) pasa como miembro de la mezcla del #9, sigue sola:
# control F1 → final con 5 semillas → CSV #11. Criterios de registor.md (miembro +0.001 en F2 y F3; F1 ≥ 0).
P=.venv/bin/python; L=experiments/oof
LOG_V="$1"
until grep -q "COLA_V_TERMINADA" "$LOG_V" 2>/dev/null; do sleep 15; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --gfs17 16 $F --epocas 25"
R=$($P experiments/a4_miembro_nuevo.py gru=oof/v_mau_gru_e25.npz --iw 0 2>&1 | grep "Δ F2")
echo "$(date +%H:%M) junio: $R"
$P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R" \
  || { echo "$(date +%H:%M) NO PASA en junio: sin #11"; echo "CADENA_V_TERMINADA"; exit 0; }
echo "$(date +%H:%M) PASA en junio → control F1"
$P experiments/m11_convgru.py $G0 --folds F1 --semillas 0,1,2 --nombre v_mau_f1 > $L/v_mau_f1_log.txt 2>&1
R1=$($P experiments/a5_control_f1.py --nuevo gru=oof/v_mau_gru_e25.npz,oof/v_mau_f1.npz 2>&1 | grep -E "^  #9 \+ gru  ")
echo "$(date +%H:%M) F1: $R1"
$P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0 else 1)" "$R1" \
  || { echo "$(date +%H:%M) NO PASA en F1: sin #11"; echo "CADENA_V_TERMINADA"; exit 0; }
echo "$(date +%H:%M) PASA en F1 → final con 5 semillas"
$P experiments/m11_convgru.py $G0 --folds "" --final --semillas 0,1,2,3,4 --nombre v_mau_fin > $L/v_mau_fin_log.txt 2>&1
M=$($P -c "import json;print(' '.join(json.load(open('submissions/sub_09_8_con_10_semillas.json'))['modelos']))")
$P experiments/m10_ensamble.py $M gru=oof/v_mau_gru_e25.npz:oof/v_mau_fin_test.npz --csv submissions/sub_11_9_mas_gru_mau.csv 2>&1 | grep -E "ENSAMBLE|CSV"
$P - <<'PY'
import pandas as pd, numpy as np
a=pd.read_csv('submissions/sub_09_8_con_10_semillas.csv'); b=pd.read_csv('submissions/sub_11_9_mas_gru_mau.csv'); s=pd.read_csv('data/sample_submission.csv')
ok=len(b)==646800 and (b.id.values==s.id.values).all() and not b.isna().any().any() and b.RH.between(0,100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #9:", [round(float(np.corrcoef(a[v],b[v])[0,1]),4) for v in ['RH','T','U','V']])
PY
echo "$(date +%H:%M) CSV #11 LISTO: submissions/sub_11_9_mas_gru_mau.csv"
echo "CADENA_V_TERMINADA"
