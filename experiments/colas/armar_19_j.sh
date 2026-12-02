#!/bin/bash
# #19 = mezcla del #17 + los miembros J1 que pasaron la regla de 46 días (pesos m10 en F2+F3) + correcciones del #13f
# (RH +1.2 %, T −0.15 K, T −0.1 K/km). Uso: bash experiments/colas/armar_19_j.sh j1_t3c_mm [j1_fno_mm]
# Cada miembro necesita oof/<n>.npz (F2/F3) y oof/<n>_fin_test.npz (cola_plan_j.sh lo genera si pasa). No sube nada a Kaggle.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}
[[ $# -ge 1 ]] || { echo "falta al menos un miembro (p. ej. j1_t3c_mm)"; exit 1; }
NUEVOS=""
for n in "$@"; do
  [[ -f experiments/oof/${n}_fin_test.npz ]] || { echo "falta experiments/oof/${n}_fin_test.npz: ¿pasó la regla?"; exit 1; }
  NUEVOS="$NUEVOS $n=oof/$n.npz:oof/${n}_fin_test.npz"
done
M=$($P -c "import json;print(' '.join(json.load(open('submissions/sub_17_fno_u2w_corr.json'))['modelos']))")
$P experiments/m10_ensamble.py $M $NUEVOS --csv submissions/tmp_19.csv 2>&1 | grep -E "ENSAMBLE|CSV|peso" | cut -c1-250
$P - <<'PY'
import pandas as pd, numpy as np, sys
sys.path.insert(0, "experiments"); import datos as D
s = pd.read_csv("data/sample_submission.csv"); a = pd.read_csv("submissions/sub_17_fno_u2w_corr.csv"); b = pd.read_csv("submissions/tmp_19.csv")
dem = D.cargar()["dem"].astype(np.float64)
r = b.id.str[11:13].astype(int).values; c = b.id.str[14:16].astype(int).values
b["RH"] = np.clip(b.RH + 1.2, 0, 100).round(4); b["T"] = (b["T"] - 0.15 - 0.0001 * (dem[r, c] - dem.mean())).round(4)
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr. con #17:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]])
if ok:
    b.to_csv("submissions/sub_19_plan_j.csv", index=False); print("-> submissions/sub_19_plan_j.csv")
PY
mv submissions/tmp_19.json submissions/sub_19_plan_j.json 2>/dev/null; rm -f submissions/tmp_19.csv
