#!/bin/bash
# It. 282: sr_edsr40 con 5 semillas en el juez encima del #41 (base +0.009437).
cd "$(dirname "$0")/../.." || exit 1
P=$(pwd)/.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; G=experiments/logs
for s in 3 4; do until grep -q "COLA_[A-Z]*_sr_edsr40_s${s}_TERMINADA" $G/trabajador_*.txt 2>/dev/null; do sleep 20; done; done
bash experiments/colas/traer.sh sr_edsr40_s3 sr_edsr40_s4
cd experiments
$P unir_semillas.py oof/sr_edsr40_3s.npz oof/sr_edsr40_s3.npz oof/sr_edsr40_4s.npz > /dev/null
$P unir_semillas.py oof/sr_edsr40_4s.npz oof/sr_edsr40_s4.npz oof/sr_edsr40_5s.npz
cd ..
for s in 3 4; do grep -hE "^F[123]:" experiments/oof/sr_edsr40_s${s}_log.txt | grep -oE "^F[123]|U-Net [0-9.]+" | tr '\n' ' '; echo; done
bash experiments/colas/juez_41.sh j282_sr40_5s.txt sr_edsr40=oof/sr_edsr40_5s.npz,oof/sr_edsr40_5s.npz
echo "$(date +%H:%M) 282 listo"
