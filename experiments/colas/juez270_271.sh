#!/bin/bash
# It. 270 y 271: juez de los miembros con semillas mixtas (sin y con recencia) cuando terminan sus semillas.
cd "$(dirname "$0")/../.." || exit 1
P=../.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; G=experiments/logs
esperar() { for n in "$@"; do until grep -q "COLA_[A-Z]*_${n}_TERMINADA" $G/*.txt 2>/dev/null; do sleep 30; done; done; }
esperar t3snrec_s3 t3snrec_s4 t3snrec_s5 t3snrec_s6 t3snrec_s7
bash experiments/colas/traer.sh t3snrec_s3 t3snrec_s4 t3snrec_s5 t3snrec_s6 t3snrec_s7
cd experiments
$P unir_semillas.py oof/t3snrec_3s.npz oof/t3snrec_s3.npz oof/t3snrec_4s.npz > /dev/null
$P unir_semillas.py oof/t3snrec_4s.npz oof/t3snrec_s4.npz oof/t3snrec_5s.npz > /dev/null
$P unir_semillas.py oof/t3snrec_5s.npz oof/t3snrec_s5.npz oof/t3snrec_6s.npz > /dev/null
$P unir_semillas.py oof/t3snrec_6s.npz oof/t3snrec_s6.npz oof/t3snrec_7s.npz > /dev/null
$P unir_semillas.py oof/t3snrec_7s.npz oof/t3snrec_s7.npz oof/t3snrec_8s.npz
$P promediar_miembros.py oof/t3snmix8_val.npz oof/t3sn_10s.npz:10 oof/t3snrec_8s.npz:8
$P promediar_miembros.py oof/t3snmix8_f1.npz oof/t3sn_10s_f1.npz:10 oof/t3snrec_8s.npz:8
cd ..
T3SN=oof/t3snmix8_val.npz,oof/t3snmix8_f1.npz bash experiments/colas/juez_37.sh j270_t3snmix8.txt
echo "$(date +%H:%M) 270 listo"
esperar nhwrec_s0 nhwrec_s1 nhwrec_s2
bash experiments/colas/traer.sh nhwrec_s0 nhwrec_s1 nhwrec_s2
cd experiments
$P unir_semillas.py oof/nhwrec_s0.npz oof/nhwrec_s1.npz oof/nhwrec_s01.npz > /dev/null
$P unir_semillas.py oof/nhwrec_s01.npz oof/nhwrec_s2.npz oof/nhwrec_3s.npz
$P promediar_miembros.py oof/nhwmix_val.npz oof/nhw_lc4_sn_5s.npz:5 oof/nhwrec_3s.npz:3
$P promediar_miembros.py oof/nhwmix_f1.npz oof/nhw_lc4_sn_f1.npz:5 oof/nhwrec_3s.npz:3
cd ..
for s in 0 1 2; do grep -hE "^F[123]:" experiments/oof/nhwrec_s${s}_log.txt | grep -oE "^F[123]|U-Net [0-9.]+" | tr '\n' ' '; echo; done
NHWSN=oof/nhwmix_val.npz,oof/nhwmix_f1.npz bash experiments/colas/juez_37.sh j271_nhwmix.txt
bash experiments/colas/juez_37.sh j271_nhwrec_extra.txt nhwrec=oof/nhwrec_3s.npz,oof/nhwrec_3s.npz
echo "$(date +%H:%M) 271 listo"
