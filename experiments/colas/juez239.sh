#!/bin/bash
# It. 239: trae las piezas de cnx_e20 de L1/L2, une semillas (val 5, F1 5, final 5), corre el juez encima del #37 y,
# si pasa, arma el CSV candidato (#40 = #37 + cnx_e20). Uso: bash experiments/colas/juez239.sh
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
R1=mauri-hp:Proyectos/repos/ia_synergia_pucp/experiments/oof; R2=lap-don:Documents/baba/ia_synergia_pucp/experiments/oof
for f in cnx_e20_f1_s012.npz cnx_e20_s3.npz cnx_e20_fin_s3_test.npz; do scp -q $R1/$f $L/ || exit 1; done
for f in cnx_e20_f1_s34.npz cnx_e20_s4.npz cnx_e20_fin_s4_test.npz; do scp -q $R2/$f $L/ || exit 1; done
$P experiments/unir_semillas.py oof/cnx_e20_3s.npz oof/cnx_e20_s3.npz oof/cnx_e20_4s.npz
$P experiments/unir_semillas.py oof/cnx_e20_4s.npz oof/cnx_e20_s4.npz oof/cnx_e20_5s.npz
$P experiments/unir_semillas.py oof/cnx_e20_f1_s012.npz oof/cnx_e20_f1_s34.npz oof/cnx_e20_f1.npz
$P experiments/unir_finales.py oof/cnx_e20_fin_test.npz oof/cnx_e20_fin_s012_test.npz:3 oof/cnx_e20_fin_s3_test.npz:1 oof/cnx_e20_fin_s4_test.npz:1
grep -hE "^F1:" $L/cnx_e20_f1_s012_log.txt 2>/dev/null | cut -c1-120
bash experiments/colas/juez_37.sh j239_cnx_e20.txt cnx_e20=oof/cnx_e20_5s.npz,oof/cnx_e20_f1.npz
PY=.venv/Scripts/python MAS="cnx_e20=oof/cnx_e20_5s.npz:oof/cnx_e20_fin_test.npz" MAS_F1="--f1 cnx_e20=oof/cnx_e20_f1.npz" \
  bash experiments/colas/armar_sexta.sh submissions/sub_40 > experiments/logs/armar_40.txt 2>&1
tail -2 experiments/logs/armar_40.txt
$P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_37.csv"); b = pd.read_csv("submissions/sub_40.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == len(s) and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("sub_40 SANIDAD", "OK" if ok else "FALLA", "| RMS de la diferencia con el #37:",
      {v: round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 4) for v in ["RH", "T", "U", "V"]})
PY
echo JUEZ239_TERMINADO
