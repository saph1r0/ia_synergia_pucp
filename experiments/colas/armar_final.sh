#!/bin/bash
# Arma las dos submissions finales de Kaggle desde las predicciones guardadas de cada miembro (experiments/oof/):
#   #44 = #37 + 4 EDSR preentrenadas (sr_edsr, sr_edsr30, sr_le330, sr_le340)          LB público 0.52455
#   #45 = #44 + EDSR con relieve (sr_le330dem)                                         LB público 0.52450
# La cadena es armar_sexta.sh -> armar_31 -> armar_29 -> armar_24 (pesos por variable con m10_ensamble.py sobre F2/F3,
# correcciones del #13f, mezcla propia de las 00 UTC, especialistas por hora y estiramiento del viento).
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_final.sh 45 submissions/nb_sub_45
#      Compara el CSV armado con submissions/sub_<N>.csv (el enviado) si existe.
cd "$(dirname "$0")/../.." || exit 1
N=${1:?falta 44 o 45}; SAL=${2:-submissions/nb_sub_$N}
P=${PY:-.venv/Scripts/python}; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
MAS="sr_edsr=oof/sr_edsr_5s.npz:oof/sr_edsr_fin_test.npz sr_edsr30=oof/sr_edsr30_5s.npz:oof/sr_edsr30_fin_test.npz sr_le330=oof/sr_le330_5s.npz:oof/sr_le330_fin_test.npz sr_le340=oof/sr_le340_5s.npz:oof/sr_le340_fin_test.npz"
MAS_F1="--f1 sr_edsr=oof/sr_edsr_5s.npz --f1 sr_edsr30=oof/sr_edsr30_5s.npz --f1 sr_le330=oof/sr_le330_5s.npz --f1 sr_le340=oof/sr_le340_5s.npz"
if [ "$N" = 45 ]; then
  MAS="$MAS sr_le330dem=oof/sr_le330dem_5s.npz:oof/sr_le330dem_fin_test.npz"; MAS_F1="$MAS_F1 --f1 sr_le330dem=oof/sr_le330dem_5s.npz"
fi
PY=$P MAS="$MAS" MAS_F1="$MAS_F1" bash experiments/colas/armar_sexta.sh $SAL
$P - "$SAL.csv" "submissions/sub_$N.csv" <<'PY'
import sys, os, numpy as np, pandas as pd
a, b = sys.argv[1:3]
x = pd.read_csv(a); s = pd.read_csv("data/sample_submission.csv")
ok = len(x) == len(s) and (x.id.values == s.id.values).all() and not x.isna().any().any() and x.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| filas", len(x))
if os.path.exists(b):
    y = pd.read_csv(b)
    print(f"máx |Δ| frente a {b} (el enviado):", {v: float(np.abs(x[v] - y[v]).max()) for v in ["RH", "T", "U", "V"]})
PY
