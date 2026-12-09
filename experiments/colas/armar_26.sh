#!/bin/bash
# #26 = #25 + ventanas centradas en el α común (it. 151): 09 UTC ← h0612nhw (06–12) y 18 UTC ← h1521nhw (15–21; OOF de Kaggle
#       k_h1521nhw, final local h1521nhw_fin); 12 y 21 UTC siguen con h0914nhw y h1823nhw. Validación (b7, 46 días): +0.008020
#       sobre el #20 (#25: +0.007816). Paquete en experiments/colas/paquete_151.inc. Resto igual que el #25:
# #25 = #24 + nhw_lc4 (U-Net t3c + lc4 sobre la base núcleo con recencia; it. 94) [+ miembros que pasen después]
#       α a las 03 UTC con el promedio 0.6·h0006x3 + 0.2·h0006nhw + 0.2·h0006nhw_e40 (it. 133, 135).
#       OOF de las U-Net con 5 semillas (escala justa de la it. 117-118), como las juzgó b7.
#       + correcciones del #13f + mezcla propia de las 00 UTC con h00 y el núcleo lineal del arranque n00 (it. 54) + α a las 03 UTC con el
#       promedio de 3 especialistas 00–06 UTC (h0006x3, it. 64).
#       + α común (un α por variable) a las 09, 12, 18 y 21 UTC con los especialistas sobre la base núcleo h0914nhw y h1823nhw (it. 146).
# Validación (b7, 46 días): ver registor (#24: +0.00656; it. 94: +0.00725).
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_26.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}
SAL=${1:-submissions/sub_26}
NUEVO=${NUEVO:-lc4=oof/t3c_lc4_5s.npz:oof/t3c_lc4_fin_test.npz vesp_lc4=oof/vesp_lc4_5s_m.npz:oof/vesp_lc4_fin_test_m.npz an_lc4=oof/an_lc4_5s.npz:oof/an_lc4_fin_test.npz nh24w=oof/nh24w25.npz:oof/nh24w25_test.npz nh24vw=oof/nh24vw.npz:oof/nh24vw_test.npz nh24k6w=oof/nh24k6w.npz:oof/nh24k6w_test.npz nhw_lc4=oof/nhw_lc4_5s.npz:oof/k_nhw_lc4_fin_test.npz}
NUEVO_F1=${NUEVO_F1:---f1 lc4=oof/t3c_lc4_5s_f1.npz --f1 vesp_lc4=oof/vesp_lc4_5s_f1_m.npz --f1 an_lc4=oof/an_lc4_5s_f1.npz --f1 nh24w=oof/nh24w25_f1.npz --f1 nh24vw=oof/nh24vw_f1.npz --f1 nh24k6w=oof/nh24k6w_f1.npz --f1 nhw_lc4=oof/nhw_lc4_5s_f1.npz}
H03=${H03:-oof/h0006x5nhw5s.npz,oof/h0006x5nhw5s_f1.npz,oof/h0006x5nhw_fin_test.npz}
ESP=${ESP:-9=oof/h0612nhw.npz,oof/h0612nhw_f1.npz,oof/h0612nhw_fin_test.npz 12=oof/h0914nhw.npz,oof/h0914nhw_f1.npz,oof/h0914nhw_fin_test.npz 18=oof/k_h1521nhw.npz,oof/k_h1521nhw_f1.npz,oof/h1521nhw_fin_test.npz 21=oof/h1823nhw_l.npz,oof/h1823nhw_l_f1.npz,oof/h1823nhw_fin_test.npz}
COMUN=${COMUN:---alfa-comun 9,12,18,21}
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
$P experiments/armar_21_horas.py 3=$H03 $ESP $COMUN --base ${SAL}_00 --glob ${SAL}_global $NUEVO_F1 --salida $SAL 2>&1 | grep -v Warning
