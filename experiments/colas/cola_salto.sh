#!/bin/bash
# Etapa 1 (30-11): S0 = t3c con historia del día en el GFS grueso 17×13; si mejora, se propaga a vesp y rht (salto).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_CIERRE="$1"
until grep -qE "inicia ep_t3c|CADENA_CIERRE_TERMINADA" "$LOG_CIERRE" 2>/dev/null; do sleep 15; done
pkill -f "colas/cola_cierre.sh" ; sleep 2; pkill -f "m7_unet_residual.py .*--nombre ep_t3c" ; sleep 5
echo "$(date +%H:%M) cola de cierre detenida antes de su E+"
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -2)"; }
fold () { grep -oE "^$2: .*U-Net [0-9.]+" $L/$1_log.txt | grep -oE "[0-9.]+$"; }
corre t3c_h6  $G0 --lags17 -6,-4,-2,-1,0,1,2 --folds F2,F3 --semillas 0,1,2
corre t3c_h12 $G0 --lags17 -12,-9,-6,-3,-2,-1,0,1,2 --folds F2,F3 --semillas 0,1,2
# referencia pareada: o_t3c_tta (misma configuración y semillas, sin historia) F2 0.4916 / F3 0.4910
MEJOR=""; MMIN=-1; ML17=""
for c in "t3c_h6|-6,-4,-2,-1,0,1,2" "t3c_h12|-12,-9,-6,-3,-2,-1,0,1,2"; do
  IFS='|' read -r n l17 <<< "$c"; a=$(fold $n F2); b=$(fold $n F3)
  [ -n "$a" ] && [ -n "$b" ] || continue
  m=$($P -c "print(min($a-0.4916, $b-0.4910))"); echo "$(date +%H:%M) $n sola: F2 $a ($($P -c "print(f'{$a-0.4916:+.4f}')")) F3 $b ($($P -c "print(f'{$b-0.4910:+.4f}')"))"
  $P -c "import sys; sys.exit(0 if $m > $MMIN else 1)" && { MEJOR=$n; MMIN=$m; ML17=$l17; }
done
SAL_OK=0
if [ -n "$MEJOR" ] && $P -c "import sys; sys.exit(0 if $MMIN >= 0.002 else 1)"; then
  echo "$(date +%H:%M) SALTO: $MEJOR gana ≥ +0.002 sola en F2 y F3 → se propaga a vesp y rht"
  H="--lags17 $ML17"
  corre t3c_hx_s34 $G0 $H --folds F2,F3 --semillas 3,4
  $P - "$MEJOR" <<'PY'
import sys, numpy as np
L = "experiments/oof/"; a = np.load(L + sys.argv[1] + ".npz"); b = np.load(L + "t3c_hx_s34.npz")
assert (a["oof_idx"] == b["oof_idx"]).all()
P = np.mean([a[f"oof_P_s{s}"] for s in (0, 1, 2)] + [b[f"oof_P_s{s}"] for s in (3, 4)], 0)
np.savez_compressed(L + "t3c_hx_5s.npz", oof_idx=a["oof_idx"], oof_P=P); print("t3c_hx_5s: 5 semillas")
PY
  corre vesp_hx $G0 $H --vars U,V  --folds F2,F3 --semillas 0,1,2,3,4
  corre rht_hx  $G0 $H --vars RH,T --folds F2,F3 --semillas 0,1,2,3,4
  $P experiments/a8_compuesto_vars.py $L/vesp_hx.npz $L/t3c_hx_5s.npz $L/c_vesp_hx.npz U,V > /dev/null
  $P experiments/a8_compuesto_vars.py $L/rht_hx.npz  $L/t3c_hx_5s.npz $L/c_rht_hx.npz  RH,T > /dev/null
  R=$($P experiments/a4_miembro_nuevo.py t3c=oof/t3c_hx_5s.npz vesp=oof/c_vesp_hx.npz rht=oof/c_rht_hx.npz --iw 0 --sub submissions/sub_12_plan_v6.json 2>&1 | grep "Δ F2" | head -1)
  echo "$(date +%H:%M) mezcla con los 3 reemplazados: $R"
  if $P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R"; then
    corre t3c_hx_f1  $G0 $H --folds F1 --semillas 0,1,2
    corre vesp_hx_f1 $G0 $H --vars U,V  --folds F1 --semillas 0,1,2
    corre rht_hx_f1  $G0 $H --vars RH,T --folds F1 --semillas 0,1,2
    $P experiments/a8_compuesto_vars.py $L/vesp_hx_f1.npz $L/t3c_hx_f1.npz $L/c_vesp_hx_f1.npz U,V > /dev/null
    $P experiments/a8_compuesto_vars.py $L/rht_hx_f1.npz  $L/t3c_hx_f1.npz $L/c_rht_hx_f1.npz  RH,T > /dev/null
    R1=$($P experiments/a9_reemplazo_f1.py t3c=oof/t3c_hx_5s.npz,oof/t3c_hx_f1.npz vesp=oof/c_vesp_hx.npz,oof/c_vesp_hx_f1.npz rht=oof/c_rht_hx.npz,oof/c_rht_hx_f1.npz 2>&1 | grep "^F1")
    echo "$(date +%H:%M) $R1"
    if echo "$R1" | $P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.stdin.read()); sys.exit(0 if m and float(m[1])>=0 else 1)"; then
      corre t3c_hx_fin  $G0 $H --folds "" --final --semillas 0,1,2,3,4,5,6,7,8,9
      corre vesp_hx_fin $G0 $H --vars U,V  --folds "" --final --semillas 0,1,2,3,4,5,6,7,8,9
      corre rht_hx_fin  $G0 $H --vars RH,T --folds "" --final --semillas 0,1,2,3,4,5,6,7,8,9
      $P experiments/a8_compuesto_vars.py $L/vesp_hx_fin_test.npz $L/t3c_hx_fin_test.npz $L/c_vesp_hx_fin_test.npz U,V --clave test > /dev/null
      $P experiments/a8_compuesto_vars.py $L/rht_hx_fin_test.npz  $L/t3c_hx_fin_test.npz $L/c_rht_hx_fin_test.npz  RH,T --clave test > /dev/null
      M=$($P -c "
import json; ms=json.load(open('submissions/sub_12_plan_v6.json'))['modelos']
rep={'t3c':'t3c=oof/t3c_hx_5s.npz:oof/t3c_hx_fin_test.npz','vesp':'vesp=oof/c_vesp_hx.npz:oof/c_vesp_hx_fin_test.npz','rht':'rht=oof/c_rht_hx.npz:oof/c_rht_hx_fin_test.npz'}
print(' '.join(rep.get(m.split('=',1)[0], m) for m in ms))")
      $P experiments/m10_ensamble.py $M --csv submissions/tmp_salto.csv 2>&1 | grep -E "ENSAMBLE|CSV" | cut -c1-250
      mv submissions/tmp_salto.csv submissions/sub_13_salto.csv; mv submissions/tmp_salto.json submissions/sub_13_salto.json; SAL_OK=1
    else echo "$(date +%H:%M) el salto NO PASA F1"; fi
  else echo "$(date +%H:%M) el salto NO PASA en la mezcla"; fi
elif [ -n "$MEJOR" ]; then
  echo "$(date +%H:%M) sin salto (mejor variante $MEJOR, mínimo Δ sola $MMIN) → criterio de miembro"
  R=$($P experiments/a4_miembro_nuevo.py hx=oof/$MEJOR.npz --iw 0 --sub submissions/sub_12_plan_v6.json 2>&1 | grep "Δ F2"); echo "$(date +%H:%M) junio: $R"
  if $P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R"; then
    corre ${MEJOR}_f1 $G0 --lags17 $ML17 --folds F1 --semillas 0,1,2
    R1=$($P experiments/a5_control_f1.py --nuevo hx=oof/$MEJOR.npz,oof/${MEJOR}_f1.npz 2>&1 | grep -E "^  #9 \+ hx  "); echo "$(date +%H:%M) F1: $R1"
    if $P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0 else 1)" "$R1"; then
      corre ${MEJOR}_fin $G0 --lags17 $ML17 --folds "" --final --semillas 0,1,2,3,4
      M=$($P -c "import json;print(' '.join(json.load(open('submissions/sub_12_plan_v6.json'))['modelos']))")
      $P experiments/m10_ensamble.py $M hx=oof/$MEJOR.npz:oof/${MEJOR}_fin_test.npz --csv submissions/tmp_salto.csv 2>&1 | grep -E "ENSAMBLE|CSV" | cut -c1-250
      mv submissions/tmp_salto.csv submissions/sub_13_salto.csv; mv submissions/tmp_salto.json submissions/sub_13_salto.json; SAL_OK=1
    else echo "$(date +%H:%M) NO PASA F1"; fi
  else echo "$(date +%H:%M) NO PASA como miembro"; fi
fi
if [ $SAL_OK = 1 ]; then
  $P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_12_plan_v6.csv"); b = pd.read_csv("submissions/sub_13_salto.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #12:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]])
PY
  echo "$(date +%H:%M) CSV #13 LISTO: submissions/sub_13_salto.csv"
fi
echo "CADENA_SALTO_TERMINADA"
