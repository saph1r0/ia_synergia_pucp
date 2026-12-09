#!/bin/bash
# #31 = #30 con t3sn de 10 semillas (it. 192) [+ nhw_lc4_sn de 10 semillas si pasa la 195: NSN=10s].
# Uso: PY=.venv/Scripts/python [NSN=10s] bash experiments/colas/armar_31.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
if [ "${NSN:-5s}" = 10s ]; then N="nhw_lc4_sn=oof/nhw_lc4_sn_10s.npz:oof/nhw_lc4_sn_10s_fin_test.npz"; NF="--f1 nhw_lc4_sn=oof/nhw_lc4_sn_10s_f1.npz"
else N="nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz:oof/nhw_lc4_sn_fin_test.npz"; NF="--f1 nhw_lc4_sn=oof/nhw_lc4_sn_f1.npz"; fi
export NUEVO="lc4=oof/t3c_lc4_5s.npz:oof/t3c_lc4_fin_test.npz vesp_lc4=oof/vesp_lc4_5s_m.npz:oof/vesp_lc4_fin_test_m.npz an_lc4=oof/an_lc4_5s.npz:oof/an_lc4_fin_test.npz nh24w=oof/nh24w25.npz:oof/nh24w25_test.npz nh24vw=oof/nh24vw.npz:oof/nh24vw_test.npz nh24k6w=oof/nh24k6w.npz:oof/nh24k6w_test.npz $N t3sn=oof/t3sn_10s.npz:oof/t3sn_10s_fin_test.npz ${NUEVO_EXTRA:-}"
export NUEVO_F1="--f1 lc4=oof/t3c_lc4_5s_f1.npz --f1 vesp_lc4=oof/vesp_lc4_5s_f1_m.npz --f1 an_lc4=oof/an_lc4_5s_f1.npz --f1 nh24w=oof/nh24w25_f1.npz --f1 nh24vw=oof/nh24vw_f1.npz --f1 nh24k6w=oof/nh24k6w_f1.npz $NF --f1 t3sn=oof/t3sn_10s_f1.npz ${NUEVO_F1_EXTRA:-}"
bash experiments/colas/armar_29.sh ${1:-submissions/sub_31}
