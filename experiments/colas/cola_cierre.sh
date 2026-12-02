#!/bin/bash
# Cola de cierre (30-11): regla combinada para a_bag e y_plana16, E+ (20 semillas en t3c, vesp, rht) y CSV #14.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG="$1"
until grep -q "CADENA_H_TERMINADA" "$LOG" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -2)"; }
NUEVOS=""
for c in "a_bag|--bolsas 5|0,1,2,3,4" "y_plana16|--plana 16|0,1,2"; do
  IFS='|' read -r n extra sem <<< "$c"
  corre ${n}_f1 $G0 $extra --folds F1 --semillas $sem
  R=$($P experiments/a7_regla_combinada.py $n=oof/$n.npz,oof/${n}_f1.npz 2>&1 | grep -v Warn | tail -1); echo "$(date +%H:%M) $R"
  if echo "$R" | grep -q -- "-> PASA"; then
    corre ${n}_fin $G0 $extra --folds "" --final --semillas 0,1,2,3,4
    [ -f $L/${n}_fin_test.npz ] && NUEVOS="$NUEVOS $n=oof/$n.npz:oof/${n}_fin_test.npz"
  fi
done
# E+: semillas 10–19 de los 3 miembros principales
corre ep_t3c  $G0 --folds "" --final --semillas 10,11,12,13,14,15,16,17,18,19
corre ep_vesp $G0 --vars U,V --folds "" --final --semillas 10,11,12,13,14,15,16,17,18,19
corre ep_rht  $G0 --vars RH,T --folds "" --final --semillas 10,11,12,13,14,15,16,17,18,19
$P - <<'PY'
import numpy as np
L = "experiments/oof/"
def carga(n):
    o = np.load(L + n + ".npz"); return o["test_idx"], o["test_P"]
it, t10 = carga("t3c_10s_test"); _, v10 = carga("vesp_10s_uv_test"); _, r10 = carga("rht_10s_only_test")
def alinea(n):
    i, P = carga(n); pos = {k: j for j, k in enumerate(i.tolist())}; return P[[pos[k] for k in it.tolist()]]
tn, vn, rn = alinea("ep_t3c_test"), alinea("ep_vesp_test"), alinea("ep_rht_test")
corr = lambda a, b: min(float(np.corrcoef(a[..., k].ravel(), b[..., k].ravel())[0, 1]) for k in range(a.shape[-1]))
ok = corr(t10, tn) >= 0.99 and corr(v10[..., 2:], vn[..., 2:]) >= 0.99 and corr(r10[..., :2], rn[..., :2]) >= 0.99
print(f"E+: corr semillas 0–9 vs 10–19 t3c {corr(t10, tn):.4f} vesp(U,V) {corr(v10[..., 2:], vn[..., 2:]):.4f} rht(RH,T) {corr(r10[..., :2], rn[..., :2]):.4f} -> {'OK' if ok else 'NO (se queda con 10 semillas)'}")
t20 = (t10 + tn) / 2 if ok else t10
v20 = t20.copy(); v20[..., 2:] = (v10[..., 2:] + vn[..., 2:]) / 2 if ok else v10[..., 2:]
r20 = t20.copy(); r20[..., :2] = (r10[..., :2] + rn[..., :2]) / 2 if ok else r10[..., :2]
for n, P in (("t3c_20s_test", t20), ("vesp_20s_uv_test", v20), ("rht_20s_only_test", r20)):
    np.savez_compressed(L + n + ".npz", test_idx=it, test_P=P)
PY
BASE=submissions/sub_13_plan_v6.json; [ -f $BASE ] || BASE=submissions/sub_12_plan_v6.json; [ -f $BASE ] || BASE=submissions/sub_09_8_con_10_semillas.json
M=$($P -c "
import json,re; ms=json.load(open('$BASE'))['modelos']
rep={'t3c':'oof/t3c_20s_test.npz','vesp':'oof/vesp_20s_uv_test.npz','rht':'oof/rht_20s_only_test.npz'}
out=[]
for m in ms:
    n,r=m.split('=',1); o=r.split(':')[0]
    out.append(f'{n}={o}:{rep[n]}' if n in rep else m)
print(' '.join(out))")
echo "$(date +%H:%M) mezcla #14: base $BASE + E+ +${NUEVOS:- (sin miembros nuevos)}"
$P experiments/m10_ensamble.py $M $NUEVOS --csv submissions/sub_14_plan_v6.csv 2>&1 | grep -E "ENSAMBLE|CSV" | cut -c1-300
$P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_09_8_con_10_semillas.csv"); b = pd.read_csv("submissions/sub_14_plan_v6.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #9:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]],
      "| dif RMS con #9:", [round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 3) for v in ["RH", "T", "U", "V"]])
PY
echo "$(date +%H:%M) CSV #14 LISTO: submissions/sub_14_plan_v6.csv"
echo "CADENA_CIERRE_TERMINADA"
