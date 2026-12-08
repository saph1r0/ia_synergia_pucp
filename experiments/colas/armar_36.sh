#!/bin/bash
# #36 = #31 + ResNet-34 preentrenada sin relieve ni lugar (rn34_sn, it. 217) como miembro global; mismo estiramiento del viento.
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_36.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
export NUEVO_EXTRA="rn34=oof/k_rn34_sn_5s.npz:oof/k_rn34_sn_fin_test.npz"
export NUEVO_F1_EXTRA="--f1 rn34=oof/k_rn34_sn_f1.npz"
bash experiments/colas/armar_31.sh ${1:-submissions/sub_36}
