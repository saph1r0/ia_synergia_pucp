#!/bin/bash
# #29 = #24 + nhw_lc4 global (P2, it. 183) + t3sn (t3c sin relieve ni lugar, it. 182), sin α común; 03 UTC con h0006x3 (como el #24)
#       + estiramiento del viento P1 (it. 181): U λ = 0.7·λ* = −0.037, V λ = −0.034 (λ* de las sondas #27/#28).
# Validación (b7, configuración tipo #24, 46 días): #24 +0.006388 → P2 +0.007115 → + t3sn +0.007615.
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_29.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}
SAL=${1:-submissions/sub_29}
export NUEVO=${NUEVO:-lc4=oof/t3c_lc4_5s.npz:oof/t3c_lc4_fin_test.npz vesp_lc4=oof/vesp_lc4_5s_m.npz:oof/vesp_lc4_fin_test_m.npz an_lc4=oof/an_lc4_5s.npz:oof/an_lc4_fin_test.npz nh24w=oof/nh24w25.npz:oof/nh24w25_test.npz nh24vw=oof/nh24vw.npz:oof/nh24vw_test.npz nh24k6w=oof/nh24k6w.npz:oof/nh24k6w_test.npz nhw_lc4=oof/nhw_lc4_5s.npz:oof/k_nhw_lc4_fin_test.npz t3sn=oof/t3sn_5s.npz:oof/t3sn_fin_test.npz}
export NUEVO_F1=${NUEVO_F1:---f1 lc4=oof/t3c_lc4_5s_f1.npz --f1 vesp_lc4=oof/vesp_lc4_5s_f1_m.npz --f1 an_lc4=oof/an_lc4_5s_f1.npz --f1 nh24w=oof/nh24w25_f1.npz --f1 nh24vw=oof/nh24vw_f1.npz --f1 nh24k6w=oof/nh24k6w_f1.npz --f1 nhw_lc4=oof/nhw_lc4_5s_f1.npz --f1 t3sn=oof/t3sn_f1.npz}
PY=$P bash experiments/colas/armar_24.sh ${SAL}_mezcla
LAM=${LAM:-U=-0.037,V=-0.034}
$P experiments/p1_estirar_viento.py aplica --base ${SAL}_mezcla.csv --lam $LAM --salida ${SAL}.csv
