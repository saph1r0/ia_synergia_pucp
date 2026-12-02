#!/bin/bash
# Cadena automática del plan v6 (29-11, 23:10): si t3c + sol (f_t3c_sol) suma como miembro a la mezcla del #9
# (+0.001 en F2 y F3), sigue sola: control F1 (≥ 0) → final con 5 semillas → CSV #11 (#9 + t3c_sol).
P=.venv/bin/python; L=experiments/oof
LOG_F="$1"
until grep -q "COLA_F_TERMINADA" "$LOG_F" 2>/dev/null; do sleep 15; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,sol,cielo_visible"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
R=$($P experiments/a4_miembro_nuevo.py sol=oof/f_t3c_sol.npz --iw 0 2>&1 | grep "Δ F2")
echo "$(date +%H:%M) junio (miembro): $R"
$P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R" \
  || { echo "$(date +%H:%M) NO PASA como miembro: sin #11 automático (revisar a mano el reemplazo de t3c)"; echo "CADENA_F6_TERMINADA"; exit 0; }
echo "$(date +%H:%M) PASA en junio → control F1"
$P experiments/m7_unet_residual.py $G0 --folds F1 --semillas 0,1,2 --nombre f_t3c_sol_f1 > $L/f_t3c_sol_f1_log.txt 2>&1
R1=$($P experiments/a5_control_f1.py --nuevo sol=oof/f_t3c_sol.npz,oof/f_t3c_sol_f1.npz 2>&1 | grep -E "^  #9 \+ sol  ")
echo "$(date +%H:%M) F1: $R1"
$P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0 else 1)" "$R1" \
  || { echo "$(date +%H:%M) NO PASA en F1: sin #11"; echo "CADENA_F6_TERMINADA"; exit 0; }
echo "$(date +%H:%M) PASA en F1 → final con 5 semillas"
$P experiments/m7_unet_residual.py $G0 --folds "" --final --semillas 0,1,2,3,4 --nombre f_t3c_sol_fin > $L/f_t3c_sol_fin_log.txt 2>&1
M=$($P -c "import json;print(' '.join(json.load(open('submissions/sub_09_8_con_10_semillas.json'))['modelos']))")
$P experiments/m10_ensamble.py $M sol=oof/f_t3c_sol.npz:oof/f_t3c_sol_fin_test.npz --csv submissions/sub_11_9_mas_sol.csv 2>&1 | grep -E "ENSAMBLE|CSV|pesos finales"
$P - <<'PY'
import pandas as pd, numpy as np
a=pd.read_csv('submissions/sub_09_8_con_10_semillas.csv'); b=pd.read_csv('submissions/sub_11_9_mas_sol.csv'); s=pd.read_csv('data/sample_submission.csv')
ok=len(b)==646800 and (b.id.values==s.id.values).all() and not b.isna().any().any() and b.RH.between(0,100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #9:", [round(float(np.corrcoef(a[v],b[v])[0,1]),4) for v in ['RH','T','U','V']],
      "| p99 viento %.2f" % np.percentile(np.hypot(b.U,b.V),99))
PY
echo "$(date +%H:%M) CSV #11 LISTO: submissions/sub_11_9_mas_sol.csv"
echo "CADENA_F6_TERMINADA"
