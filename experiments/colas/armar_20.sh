#!/bin/bash
# #20 = mezcla global del #18 + fno_an (FNO sobre análogos, 5 semillas; pesos m10 en F2+F3) + correcciones del #13f
#       + mezcla propia a las 00 UTC (como el #19) con el especialista h00 como candidato extra.
# Validación: iteración 18 del objetivo 0.53 (b4_hora00.py --nuevo fno_an5 --mas h00): 46 días +0.00231 vs +0.00131 del #19.
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_20.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}
M=$($P -c "import json;print(' '.join(json.load(open('submissions/sub_18_fno10s_corr.json'))['modelos']))")
$P experiments/m10_ensamble.py $M fno_an=oof/fno_an5.npz:oof/fno_an_fin_test.npz --csv submissions/tmp_20.csv 2>&1 | grep -E "ENSAMBLE|CSV|peso|folds usados" | cut -c1-250
$P - <<'PY'
import pandas as pd, numpy as np, sys
s = pd.read_csv("data/sample_submission.csv"); a = pd.read_csv("submissions/sub_18_fno10s_corr.csv"); b = pd.read_csv("submissions/tmp_20.csv")
sys.path.insert(0, "experiments"); import datos as D
dem = D.cargar()["dem"].astype(np.float64)
r = b.id.str[11:13].astype(int).values; c = b.id.str[14:16].astype(int).values
b["RH"] = np.clip(b.RH + 1.2, 0, 100).round(4); b["T"] = (b["T"] - 0.15 - 0.0001 * (dem[r, c] - dem.mean())).round(4)
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD global", "OK" if ok else "FALLA", "| corr. con #18:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 5) for v in ["RH","T","U","V"]])
b.to_csv("submissions/sub_20_global.csv", index=False)
PY
mv submissions/tmp_20.json submissions/sub_20_global.json; rm -f submissions/tmp_20.csv
$P experiments/armar_19_h00.py --base submissions/sub_20_global --salida submissions/sub_20_fnoan_h00 \
  --f1 fno_an=oof/fno_an5_f1.npz --mas h00=oof/h00.npz,oof/h00_f1.npz,oof/h00_fin_test.npz 2>&1 | grep -v Warning
