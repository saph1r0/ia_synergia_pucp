#!/bin/bash
# #22 = mezcla global del #20 (sub_20_global, con las correcciones del #13f) + mezcla propia de las 00 UTC con h00 Y el
#       núcleo lineal del arranque n00 (iteración 54) + especialista del reinicio a las 03 UTC con α (como el #21).
# Variables: H03 = especialista de las 03 UTC (oof23,oof1,test), EXTRA00 = candidatos extra de las 00 UTC (--mas ...).
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_22.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}
SAL=${1:-submissions/sub_22}
H03=${H03:-oof/k_h0006_t3c.npz,oof/k_h0006_t3c_f1.npz,oof/h0006_fin_test.npz}
EXTRA00=${EXTRA00:---mas n00=oof/n00.npz,oof/n00_f1.npz,oof/n00_test.npz}
$P experiments/armar_19_h00.py --base submissions/sub_20_global --salida ${SAL}_00 \
  --f1 fno_an=oof/fno_an5_f1.npz --mas h00=oof/h00.npz,oof/h00_f1.npz,oof/h00_fin_test.npz $EXTRA00 2>&1 | grep -v Warning
$P experiments/armar_21_horas.py 3=$H03 --base ${SAL}_00 --salida $SAL 2>&1 | grep -v Warning
