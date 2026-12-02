#!/bin/bash
# #18 = #17 con las 3 FNO en 10 semillas (mismos OOF y pesos) (pesos m10 en F2+F3) + correcciones del LB del #13f:
# RH +1.2 %, T −0.15 K y T −0.1 K/km sobre la altura media. Sin subir.
cd "$(dirname "$0")/../.." || exit 1
P=.venv/bin/python
M=$($P -c "import json;print(' '.join(json.load(open('submissions/sub_12_plan_v6.json'))['modelos']))")
$P experiments/m10_ensamble.py $M fno=oof/fno_v1.npz:oof/fno_v1_10s_test.npz fno_u2=oof/fno_u2.npz:oof/fno_u2_10s_test.npz fno_u2w=oof/fno_u2w.npz:oof/fno_u2w_10s_test.npz --csv submissions/tmp_18.csv 2>&1 | grep -E "ENSAMBLE|CSV|peso" | cut -c1-250
$P - <<'PY'
import pandas as pd, numpy as np, json
s = pd.read_csv("data/sample_submission.csv"); a = pd.read_csv("submissions/sub_12_plan_v6.csv"); b = pd.read_csv("submissions/tmp_18.csv")
import sys; sys.path.insert(0, "experiments"); import datos as D
dem = D.cargar()["dem"].astype(np.float64)
r = b.id.str[11:13].astype(int).values; c = b.id.str[14:16].astype(int).values
b["RH"] = np.clip(b.RH + 1.2, 0, 100).round(4); b["T"] = (b["T"] - 0.15 - 0.0001 * (dem[r, c] - dem.mean())).round(4)
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr. con #12:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH","T","U","V"]])
b.to_csv("submissions/sub_18_fno10s_corr.csv", index=False)
PY
mv submissions/tmp_18.json submissions/sub_18_fno10s_corr.json 2>/dev/null; rm -f submissions/tmp_18.csv
