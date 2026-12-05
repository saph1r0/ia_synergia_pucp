#!/bin/bash
# #22 = mezcla global del #20 + t3c_lc4 y vesp_lc4 (U-Net con cabeza lineal local, it. 62/65/67; pesos m10 en F2+F3) + correcciones del
#       #13f + mezcla propia de las 00 UTC con h00 y el núcleo lineal del arranque n00 (it. 54) + α a las 03 UTC con el
#       promedio de 3 especialistas 00–06 UTC (h0006x3, it. 64).
# Validación (b7, 46 días): +0.00352 IC90 [+0.0030, +0.0040] sobre el #20 (#21: +0.00117).
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_22.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}
SAL=${1:-submissions/sub_22}
NUEVO=${NUEVO:-lc4=oof/t3c_lc4.npz:oof/t3c_lc4_fin_test.npz vesp_lc4=oof/k_vesp_lc4_m.npz:oof/vesp_lc4_fin_test_m.npz}
NUEVO_F1=${NUEVO_F1:---f1 lc4=oof/k_t3c_lc4_f1.npz --f1 vesp_lc4=oof/k_vesp_lc4_f1_m.npz}
H03=${H03:-oof/h0006x3.npz,oof/h0006x3_f1.npz,oof/h0006x3_fin_test.npz}
EXTRA00=${EXTRA00:---mas n00=oof/n00.npz,oof/n00_f1.npz,oof/n00_test.npz}
M=$($P -c "import json;print(' '.join(json.load(open('submissions/sub_20_global.json'))['modelos']))")
$P experiments/m10_ensamble.py $M $NUEVO --csv ${SAL}_tmp.csv 2>&1 | grep -E "ENSAMBLE|CSV|peso|folds usados" | cut -c1-250
SAL=$SAL $P - <<'PY'
import os, sys, numpy as np, pandas as pd
sal = os.environ["SAL"]
s = pd.read_csv("data/sample_submission.csv"); a = pd.read_csv("submissions/sub_20_global.csv"); b = pd.read_csv(f"{sal}_tmp.csv")
sys.path.insert(0, "experiments"); import datos as D
dem = D.cargar()["dem"].astype(np.float64)
r = b.id.str[11:13].astype(int).values; c = b.id.str[14:16].astype(int).values
b["RH"] = np.clip(b.RH + 1.2, 0, 100).round(4); b["T"] = (b["T"] - 0.15 - 0.0001 * (dem[r, c] - dem.mean())).round(4)
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD global", "OK" if ok else "FALLA", "| corr. con la global del #20:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 5) for v in ["RH","T","U","V"]])
b.to_csv(f"{sal}_global.csv", index=False)
PY
mv ${SAL}_tmp.json ${SAL}_global.json; rm -f ${SAL}_tmp.csv
$P experiments/armar_19_h00.py --base ${SAL}_global --salida ${SAL}_00 --f1 fno_an=oof/fno_an5_f1.npz $NUEVO_F1 \
  --mas h00=oof/h00.npz,oof/h00_f1.npz,oof/h00_fin_test.npz $EXTRA00 2>&1 | grep -v Warning
$P experiments/armar_21_horas.py 3=$H03 --base ${SAL}_00 --glob ${SAL}_global $NUEVO_F1 --salida $SAL 2>&1 | grep -v Warning
