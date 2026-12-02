#!/bin/bash
# Etapa 2 (30-11): especialistas S1–S6 sobre la última mezcla que mejoró (sub_13_salto o sub_12). Espera a la etapa 1.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG="$1"
until grep -q "CADENA_SALTO_TERMINADA" "$LOG" 2>/dev/null; do sleep 20; done
sleep 150     # deja terminar la subida automática de la etapa 1
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
B="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 $F"
G0="$B --epocas 25 --gfs17 16"
RW="--ridge-in --ridge oof/ridge_M1w_24h.npz"
U2="--ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -2)"; }
NUEVOS=""
[ -f $L/y_plana16_fin_test.npz ] && NUEVOS="y_plana16=oof/y_plana16.npz:oof/y_plana16_fin_test.npz"
BASE=submissions/sub_13_salto.json; [ -f $BASE ] || BASE=submissions/sub_12_plan_v6.json
echo "$(date +%H:%M) base: $BASE"
for c in "s_rht_b3|RH,T|$G0 $RW --vars RH,T" \
         "s_vesp_b3|U,V|$G0 $RW --vars U,V" \
         "s_rht_sol|RH,T|$G0 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,sol,cielo_visible --vars RH,T" \
         "s_rht_estab|RH,T|$G0 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,estabilidad --vars RH,T" \
         "s_vesp_abd|U,V|$G0 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,abrigo_dinamico --vars U,V" \
         "s_rht_u2|RH,T|$U2 --vars RH,T"; do
  IFS='|' read -r n vs args <<< "$c"
  corre $n $args --folds F2,F3 --semillas 0,1,2
  [ -f $L/$n.npz ] || { echo "$(date +%H:%M) $n sin resultado"; continue; }
  $P experiments/a8_compuesto_vars.py $L/$n.npz $L/t3c_5s.npz $L/c_$n.npz $vs > /dev/null
  R=$($P experiments/a4_miembro_nuevo.py $n=oof/c_$n.npz --iw 0 --sub $BASE 2>&1 | grep "Δ F2"); echo "$(date +%H:%M) junio $n: $R"
  if $P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R"; then
    corre ${n}_f1 $args --folds F1 --semillas 0,1,2
    $P experiments/a8_compuesto_vars.py $L/${n}_f1.npz $L/s_t3c_f1.npz $L/c_${n}_f1.npz $vs > /dev/null
    R1=$($P experiments/a5_control_f1.py --nuevo $n=oof/c_$n.npz,oof/c_${n}_f1.npz 2>&1 | grep -E "^  #9 \+ $n  "); echo "$(date +%H:%M) F1 $n: $R1"
    if $P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0 else 1)" "$R1"; then
      corre ${n}_fin $args --folds "" --final --semillas 0,1,2,3,4
      $P experiments/a8_compuesto_vars.py $L/${n}_fin_test.npz $L/t3c_10s_test.npz $L/c_${n}_fin_test.npz $vs --clave test > /dev/null
      NUEVOS="$NUEVOS $n=oof/c_$n.npz:oof/c_${n}_fin_test.npz"
      echo "$(date +%H:%M) $n PASA y entra a la mezcla"
    else echo "$(date +%H:%M) $n NO PASA F1"; fi
  else echo "$(date +%H:%M) $n NO PASA junio"; fi
done
if [ -n "$NUEVOS" ]; then
  M=$($P -c "import json;print(' '.join(json.load(open('$BASE'))['modelos']))")
  B=$($P -c "import json;f=json.load(open('$BASE'))['folds'];print(f[0],f[1])")
  SAL=$($P experiments/m10_ensamble.py $M $NUEVOS --csv submissions/tmp_esp.csv 2>&1 | grep -E "ENSAMBLE|CSV"); echo "$SAL" | cut -c1-300
  if $P -c "import re,sys; m=re.search(r'folds \[([0-9.]+), ([0-9.]+)\]', sys.argv[1]); b=[float(x) for x in sys.argv[2].split()]; sys.exit(0 if m and float(m[1])>=b[0]+0.001 and float(m[2])>=b[1]+0.001 else 1)" "$SAL" "$B"; then
    mv submissions/tmp_esp.csv submissions/sub_14_esp.csv; mv submissions/tmp_esp.json submissions/sub_14_esp.json
    $P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_12_plan_v6.csv"); b = pd.read_csv("submissions/sub_14_esp.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #12:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]])
PY
    echo "$(date +%H:%M) CSV #14 LISTO: submissions/sub_14_esp.csv"
  else echo "$(date +%H:%M) la mezcla con especialistas no gana +0.001 en F2 y F3 sobre la base: sin #14"; fi
else echo "$(date +%H:%M) ningún especialista pasa: sin #14"; fi
echo "CADENA_ESP_TERMINADA"
