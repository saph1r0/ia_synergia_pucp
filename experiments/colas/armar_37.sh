#!/bin/bash
# #37 = #36 + ResNet-18 preentrenada sin relieve ni lugar (rn18_sn, it. 225); mismo estiramiento del viento.
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_37.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
export NUEVO_EXTRA="rn34=oof/${RN34:-rn34_sn_s59}.npz:oof/${RN34T:-k_rn34_sn_fin_test}.npz rn18=oof/rn18_sn_5s.npz:oof/rn18_sn_fin_test.npz"
export NUEVO_F1_EXTRA="--f1 rn34=oof/${RN34F1:-rn34_sn_f1_s59}.npz --f1 rn18=oof/rn18_sn_f1.npz"
bash experiments/colas/armar_31.sh ${1:-submissions/sub_37}
