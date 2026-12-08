#!/bin/bash
# It. 257: une las 5 semillas de rn34rec (validación F1/F2/F3 y final), corre el juez encima del #37 y arma el candidato
# #41 = #37 + rn34rec (no lo envía). Uso: bash experiments/colas/armar_41.sh
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
G=experiments/logs
for n in rn34rec_s3 rn34rec_s4 rn34rec_fin_s0 rn34rec_fin_s1 rn34rec_fin_s2 rn34rec_fin_s3 rn34rec_fin_s4; do
  until grep -q "COLA_[A-Z]*_${n}_TERMINADA" $G/*.txt 2>/dev/null; do sleep 30; done; done
bash experiments/colas/traer.sh rn34rec_s0 rn34rec_s1 rn34rec_s2 rn34rec_s3 rn34rec_s4
for s in 0 1 2 3 4; do m=$(grep -l "COLA_RN_rn34rec_fin_s${s}_TERMINADA" $G/*.txt | head -1)
  case "$m" in *_l1.txt) R=mauri-hp:Proyectos/repos/ia_synergia_pucp ;; *_l2.txt) R=lap-don:Documents/baba/ia_synergia_pucp ;;
    *_l3.txt) R=maurice-hp:Documentos/Hackathons/ia_synergia_pucp ;; *) R="" ;; esac
  [ -n "$R" ] && scp -q $R/experiments/oof/rn34rec_fin_s${s}_test.npz experiments/oof/; done
cd experiments
$P unir_semillas.py oof/rn34rec_3s.npz oof/rn34rec_s3.npz oof/rn34rec_4s.npz > /dev/null
$P unir_semillas.py oof/rn34rec_4s.npz oof/rn34rec_s4.npz oof/rn34rec_5s.npz
$P unir_finales.py oof/rn34rec_fin_test.npz oof/rn34rec_fin_s0_test.npz:1 oof/rn34rec_fin_s1_test.npz:1 oof/rn34rec_fin_s2_test.npz:1 oof/rn34rec_fin_s3_test.npz:1 oof/rn34rec_fin_s4_test.npz:1
cd ..
bash experiments/colas/juez_37.sh j257_rn34rec_5s.txt rn34rec=oof/rn34rec_5s.npz,oof/rn34rec_5s.npz
PY=.venv/Scripts/python MAS="rn34rec=oof/rn34rec_5s.npz:oof/rn34rec_fin_test.npz" MAS_F1="--f1 rn34rec=oof/rn34rec_5s.npz" \
  bash experiments/colas/armar_sexta.sh submissions/sub_41 > $G/armar_41.txt 2>&1
tail -2 $G/armar_41.txt
$P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_37.csv"); b = pd.read_csv("submissions/sub_41.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == len(s) and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("sub_41 SANIDAD", "OK" if ok else "FALLA", "| RMS de la diferencia con el #37:",
      {v: round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 4) for v in ["RH", "T", "U", "V"]})
PY
echo ARMAR41_TERMINADO
