#!/bin/bash
# Cola de especialistas (30-11, madrugada): la estrategia de los saltos #6–#8. Espera a que la cola de cierre llegue a su
# E+ (o termine), la detiene y corre S1–S6 → F1 → finales → E+ reducido → CSV #13 (criterios en registor.md).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_CIERRE="$1"
until grep -qE "inicia ep_t3c|CADENA_CIERRE_TERMINADA" "$LOG_CIERRE" 2>/dev/null; do sleep 15; done
pkill -f "colas/cola_cierre.sh" ; sleep 2; pkill -f "m7_unet_residual.py .*--nombre ep_t3c" ; sleep 5
echo "$(date +%H:%M) cola de cierre detenida antes de su E+"
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
B="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 $F"
G0="$B --epocas 25 --gfs17 16"
RW="--ridge-in --ridge oof/ridge_M1w_24h.npz"
U2="--ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -2)"; }
NUEVOS=""
[ -f $L/y_plana16_fin_test.npz ] && NUEVOS="y_plana16=oof/y_plana16.npz:oof/y_plana16_fin_test.npz"
BASE=submissions/sub_12_plan_v6.json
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
# E+ reducido: semillas 10–14 de t3c, vesp y rht (15 por miembro)
corre ep_t3c  $G0 --folds "" --final --semillas 10,11,12,13,14
corre ep_vesp $G0 --vars U,V --folds "" --final --semillas 10,11,12,13,14
corre ep_rht  $G0 --vars RH,T --folds "" --final --semillas 10,11,12,13,14
$P - <<'PY'
import numpy as np
L = "experiments/oof/"
def carga(n):
    o = np.load(L + n + ".npz"); return o["test_idx"], o["test_P"]
it, t10 = carga("t3c_10s_test"); _, v10 = carga("vesp_10s_uv_test"); _, r10 = carga("rht_10s_only_test")
def alinea(n):
    i, P = carga(n); pos = {k: j for j, k in enumerate(i.tolist())}; return P[[pos[k] for k in it.tolist()]]
try:
    tn, vn, rn = alinea("ep_t3c_test"), alinea("ep_vesp_test"), alinea("ep_rht_test")
except Exception as e:
    print("E+ incompleto:", e); tn = None
corr = lambda a, b: min(float(np.corrcoef(a[..., k].ravel(), b[..., k].ravel())[0, 1]) for k in range(a.shape[-1]))
ok = tn is not None and corr(t10, tn) >= 0.99 and corr(v10[..., 2:], vn[..., 2:]) >= 0.99 and corr(r10[..., :2], rn[..., :2]) >= 0.99
w = 10 / 15
t15 = w * t10 + (1 - w) * tn if ok else t10
v15 = t15.copy(); v15[..., 2:] = w * v10[..., 2:] + (1 - w) * vn[..., 2:] if ok else v10[..., 2:]
r15 = t15.copy(); r15[..., :2] = w * r10[..., :2] + (1 - w) * rn[..., :2] if ok else r10[..., :2]
print("E+:", "OK (15 semillas)" if ok else "se queda con 10 semillas")
for n, P in (("t3c_15s_test", t15), ("vesp_15s_uv_test", v15), ("rht_15s_only_test", r15)):
    np.savez_compressed(L + n + ".npz", test_idx=it, test_P=P)
PY
M=$($P -c "
import json; ms=json.load(open('$BASE'))['modelos']
rep={'t3c':'oof/t3c_15s_test.npz','vesp':'oof/vesp_15s_uv_test.npz','rht':'oof/rht_15s_only_test.npz'}
print(' '.join(f\"{m.split('=',1)[0]}={m.split('=',1)[1].split(':')[0]}:{rep[m.split('=',1)[0]]}\" if m.split('=',1)[0] in rep else m for m in ms))")
echo "$(date +%H:%M) mezcla #13: #12 + E+ +${NUEVOS:- (sin especialistas nuevos)}"
SAL=$($P experiments/m10_ensamble.py $M $NUEVOS --csv submissions/sub_13_plan_v6.csv 2>&1 | grep -E "ENSAMBLE|CSV")
echo "$SAL" | cut -c1-300
# la mezcla con especialistas nuevos debe ganar ≥ +0.001 en F2 y F3 al #12 (0.5062 / 0.4996); solo con E+ basta la sanidad
if [ -n "$NUEVOS" ]; then
  $P -c "import re,sys; m=re.search(r'folds \[([0-9.]+), ([0-9.]+)\]', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.5072 and float(m[2])>=0.5006 else 1)" "$SAL" \
    || { echo "$(date +%H:%M) la mezcla con especialistas no gana +0.001 en F2 y F3: se arma solo con E+";
         $P experiments/m10_ensamble.py $M --csv submissions/sub_13_plan_v6.csv 2>&1 | grep -E "ENSAMBLE|CSV" | cut -c1-200; }
fi
$P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_12_plan_v6.csv"); b = pd.read_csv("submissions/sub_13_plan_v6.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #12:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]],
      "| dif RMS con #12:", [round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 3) for v in ["RH", "T", "U", "V"]])
PY
echo "$(date +%H:%M) CSV #13 LISTO: submissions/sub_13_plan_v6.csv"
echo "CADENA_ESP_TERMINADA"
