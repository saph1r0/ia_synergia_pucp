#!/bin/bash
# Sexta tanda: #37 (#31 + rn34 + rn18) + miembros globales nuevos que pasaron el juez (juez_37.sh); mismo estiramiento del viento.
# Uso: PY=.venv/Scripts/python MAS="x=oof/x_val.npz:oof/x_test.npz" MAS_F1="--f1 x=oof/x_f1.npz" \
#        bash experiments/colas/armar_sexta.sh submissions/sub_40
cd "$(dirname "$0")/../.." || exit 1
export NUEVO_EXTRA="rn34=oof/rn34_sn_s59.npz:oof/k_rn34_sn_fin_test.npz rn18=${RN18A:-oof/rn18_sn_5s.npz:oof/rn18_sn_fin_test.npz} ${MAS:-}"
export NUEVO_F1_EXTRA="--f1 rn34=oof/rn34_sn_f1_s59.npz --f1 rn18=${RN18F1:-oof/rn18_sn_f1.npz} ${MAS_F1:-}"
bash experiments/colas/armar_31.sh ${1:?falta la salida}
