#!/bin/bash
# It. 261 (sonda P6b): espera los finales de rn18_x3 y dn121 (5 semillas cada uno), los une y arma
# submissions/sub_41 = #37 + rn18_x3 + dn121 + cnx_e20 (no lo envía). Uso: bash experiments/colas/armar_p6b.sh
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; G=experiments/logs
traer_fin() {   # $1 nombre (sin _test)
  local m R; until grep -q "COLA_RN_$1_TERMINADA" $G/trabajador_*.txt 2>/dev/null; do sleep 30; done
  m=$(grep -l "COLA_RN_$1_TERMINADA" $G/trabajador_*.txt | head -1)
  case "$m" in *_l1.txt) R=mauri-hp:Proyectos/repos/ia_synergia_pucp ;; *_l2.txt) R=lap-don:Documents/baba/ia_synergia_pucp ;;
    *_l3.txt) R=maurice-hp:Documentos/Hackathons/ia_synergia_pucp ;; *) R="" ;; esac
  [ -n "$R" ] && scp -q $R/experiments/oof/$1_test.npz $R/experiments/oof/$1_log.txt experiments/oof/
  [ -f experiments/oof/$1_test.npz ] || echo "FALTA $1_test.npz"; }
for s in 0 1 2 3 4; do traer_fin rn18_x3_fin_s$s; traer_fin dn121_fin_s$s; done
cd experiments
for m in rn18_x3 dn121; do
  $P unir_finales.py oof/${m}_fin_test.npz oof/${m}_fin_s0_test.npz:1 oof/${m}_fin_s1_test.npz:1 oof/${m}_fin_s2_test.npz:1 oof/${m}_fin_s3_test.npz:1 oof/${m}_fin_s4_test.npz:1; done
cd ..
PY=.venv/Scripts/python MAS="rn18_x3=oof/rn18_x3_3s.npz:oof/rn18_x3_fin_test.npz dn121=oof/dn121_3s.npz:oof/dn121_fin_test.npz cnx_e20=oof/cnx_e20_5s.npz:oof/cnx_e20_fin_test.npz" \
  MAS_F1="--f1 rn18_x3=oof/rn18_x3_3s.npz --f1 dn121=oof/dn121_3s.npz --f1 cnx_e20=oof/cnx_e20_f1.npz" \
  bash experiments/colas/armar_sexta.sh submissions/sub_41 > $G/armar_41_p6b.txt 2>&1
tail -2 $G/armar_41_p6b.txt
$P - <<'PY'
import pandas as pd, numpy as np, json
a = pd.read_csv("submissions/sub_37.csv"); b = pd.read_csv("submissions/sub_41.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == len(s) and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("sub_41 SANIDAD", "OK" if ok else "FALLA", "| RMS de la diferencia con el #37:",
      {v: round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 4) for v in ["RH", "T", "U", "V"]})
j = json.load(open("submissions/sub_41_mezcla_global.json", encoding="utf-8"))["pesos"]
print("pesos nuevos:", {m: {v: round(j[v].get(m, 0), 3) for v in j} for m in ("rn18_x3", "dn121", "cnx_e20")})
PY
echo ARMAR_P6B_TERMINADO
