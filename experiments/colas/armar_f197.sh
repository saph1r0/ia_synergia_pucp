#!/bin/bash
# Candidata a final B (it. 197): configuración del paquete 151 (α por hora a las 03, 09, 12, 18 y 21 UTC, α común) con los
# miembros del #31 (nhw_lc4_sn de 5 semillas, t3sn de 10 semillas) + estiramiento del viento del #29 (U −0.037, V −0.034).
# Validación (b7, 46 días): +0.008874 (`oof/j197_p151sn.txt`) frente a +0.008265 de la configuración del #31.
# Los α por hora no se trasladaron al LB público (#25, #26): es una cobertura para el privado, no una mejora esperada.
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_f197.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}
SAL=${1:-submissions/sub_f197}
export NUEVO="lc4=oof/t3c_lc4_5s.npz:oof/t3c_lc4_fin_test.npz vesp_lc4=oof/vesp_lc4_5s_m.npz:oof/vesp_lc4_fin_test_m.npz an_lc4=oof/an_lc4_5s.npz:oof/an_lc4_fin_test.npz nh24w=oof/nh24w25.npz:oof/nh24w25_test.npz nh24vw=oof/nh24vw.npz:oof/nh24vw_test.npz nh24k6w=oof/nh24k6w.npz:oof/nh24k6w_test.npz nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz:oof/nhw_lc4_sn_fin_test.npz t3sn=oof/t3sn_10s.npz:oof/t3sn_10s_fin_test.npz ${NUEVO_EXTRA:-}"
export NUEVO_F1="--f1 lc4=oof/t3c_lc4_5s_f1.npz --f1 vesp_lc4=oof/vesp_lc4_5s_f1_m.npz --f1 an_lc4=oof/an_lc4_5s_f1.npz --f1 nh24w=oof/nh24w25_f1.npz --f1 nh24vw=oof/nh24vw_f1.npz --f1 nh24k6w=oof/nh24k6w_f1.npz --f1 nhw_lc4_sn=oof/nhw_lc4_sn_f1.npz --f1 t3sn=oof/t3sn_10s_f1.npz ${NUEVO_F1_EXTRA:-}"
PY=$P bash experiments/colas/armar_26.sh ${SAL}_mezcla
$P experiments/p1_estirar_viento.py aplica --base ${SAL}_mezcla.csv --lam ${LAM:-U=-0.037,V=-0.034} --salida ${SAL}.csv
