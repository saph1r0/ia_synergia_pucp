#!/bin/bash
# Etapa 3 (30-11): familia nueva FNO → mejor configuración → especialistas → mezcla → CSV #15. Espera a la etapa 2.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG="$1"
until grep -q "CADENA_ESP_TERMINADA" "$LOG" 2>/dev/null; do sleep 20; done
sleep 150     # deja terminar la subida automática de la etapa 2
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -2)"; }
cv () { grep -oE "^CV base .* -> \+ U-Net [0-9.]+" $L/$1_log.txt 2>/dev/null | grep -oE "[0-9.]+$"; }
# 1) base: 3 configuraciones
for c in "fno_v1|32,12,10,4" "fno_v2|48,16,12,4" "fno_v3|32,24,16,4"; do
  IFS='|' read -r n cfg <<< "$c"; corre $n $G0 --fno $cfg --folds F2,F3 --semillas 0,1,2
done
MEJOR=""; MCV=0; MCFG=""
for c in "fno_v1|32,12,10,4" "fno_v2|48,16,12,4" "fno_v3|32,24,16,4"; do
  IFS='|' read -r n cfg <<< "$c"; v=$(cv $n); echo "$(date +%H:%M) $n ($cfg): CV ${v:-sin resultado}"
  [ -n "$v" ] && $P -c "import sys; sys.exit(0 if float('$v') > float('$MCV') else 1)" && { MEJOR=$n; MCV=$v; MCFG=$cfg; }
done
[ -n "$MEJOR" ] || { echo "$(date +%H:%M) ninguna FNO terminó"; echo "CADENA_FNO_TERMINADA"; exit 0; }
echo "$(date +%H:%M) mejor base FNO: $MEJOR ($MCFG) CV $MCV (t3c 3 sem.: 0.4913)"
# 2) especialistas de la mejor
corre fno_uv  $G0 --fno $MCFG --vars U,V  --folds F2,F3 --semillas 0,1,2
corre fno_rht $G0 --fno $MCFG --vars RH,T --folds F2,F3 --semillas 0,1,2
[ -f $L/fno_uv.npz ]  && $P experiments/a8_compuesto_vars.py $L/fno_uv.npz  $L/t3c_5s.npz $L/c_fno_uv.npz  U,V  > /dev/null
[ -f $L/fno_rht.npz ] && $P experiments/a8_compuesto_vars.py $L/fno_rht.npz $L/t3c_5s.npz $L/c_fno_rht.npz RH,T > /dev/null
# 3) candidatos: base y especialistas
BASE=submissions/sub_14_esp.json; [ -f $BASE ] || BASE=submissions/sub_13_salto.json; [ -f $BASE ] || BASE=submissions/sub_12_plan_v6.json
echo "$(date +%H:%M) base: $BASE"
NUEVOS=""
for c in "fno_base|$MEJOR|RH,T,U,V|" "fno_uv|fno_uv|U,V|--vars U,V" "fno_rht|fno_rht|RH,T|--vars RH,T"; do
  IFS='|' read -r n src vs extra <<< "$c"
  [ -f $L/$src.npz ] || continue
  if [ "$vs" = "RH,T,U,V" ]; then OOF=oof/$src.npz; else OOF=oof/c_$src.npz; fi
  R=$($P experiments/a4_miembro_nuevo.py $n=$OOF --iw 0 --sub $BASE 2>&1 | grep -E "Δ F2|corr"); echo "$(date +%H:%M) junio $n: $R" | tr '\n' ' '; echo
  if $P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R"; then
    corre ${n}_f1 $G0 --fno $MCFG $extra --folds F1 --semillas 0,1,2
    if [ "$vs" = "RH,T,U,V" ]; then OF1=oof/${n}_f1.npz; else $P experiments/a8_compuesto_vars.py $L/${n}_f1.npz $L/s_t3c_f1.npz $L/c_${n}_f1.npz $vs > /dev/null; OF1=oof/c_${n}_f1.npz; fi
    R1=$($P experiments/a5_control_f1.py --nuevo $n=$OOF,$OF1 2>&1 | grep -E "^  #9 \+ $n  "); echo "$(date +%H:%M) F1 $n: $R1"
    if $P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0 else 1)" "$R1"; then
      corre ${n}_fin $G0 --fno $MCFG $extra --folds "" --final --semillas 0,1,2,3,4
      if [ "$vs" = "RH,T,U,V" ]; then TST=oof/${n}_fin_test.npz; else $P experiments/a8_compuesto_vars.py $L/${n}_fin_test.npz $L/t3c_10s_test.npz $L/c_${n}_fin_test.npz $vs --clave test > /dev/null; TST=oof/c_${n}_fin_test.npz; fi
      NUEVOS="$NUEVOS $n=$OOF:$TST"; echo "$(date +%H:%M) $n PASA y entra a la mezcla"
    else echo "$(date +%H:%M) $n NO PASA F1"; fi
  else echo "$(date +%H:%M) $n NO PASA junio"; fi
done
# 4) mezcla final solo si hay miembros nuevos que la mejoren
if [ -n "$NUEVOS" ]; then
  M=$($P -c "import json;print(' '.join(json.load(open('$BASE'))['modelos']))")
  B=$($P -c "import json;f=json.load(open('$BASE'))['folds'];print(f[0],f[1])")
  SAL=$($P experiments/m10_ensamble.py $M $NUEVOS --csv submissions/tmp_fno.csv 2>&1 | grep -E "ENSAMBLE|CSV"); echo "$SAL" | cut -c1-300
  if $P -c "import re,sys; m=re.search(r'folds \[([0-9.]+), ([0-9.]+)\]', sys.argv[1]); b=[float(x) for x in sys.argv[2].split()]; sys.exit(0 if m and float(m[1])>=b[0]+0.001 and float(m[2])>=b[1]+0.001 else 1)" "$SAL" "$B"; then
    mv submissions/tmp_fno.csv submissions/sub_15_fno.csv; mv submissions/tmp_fno.json submissions/sub_15_fno.json
    $P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_12_plan_v6.csv"); b = pd.read_csv("submissions/sub_15_fno.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #12:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]])
PY
    echo "$(date +%H:%M) CSV #15 LISTO: submissions/sub_15_fno.csv"
  else echo "$(date +%H:%M) la mezcla con FNO no gana +0.001 en F2 y F3: sin #15"; fi
else echo "$(date +%H:%M) ningún miembro FNO pasa: sin #15"; fi
echo "CADENA_FNO_TERMINADA"
