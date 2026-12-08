#!/bin/bash
# It. 275: sr_edsr con 8 semillas (s0–s7) frente a 5 en el juez encima del #37 (base con 5: +0.009437).
cd "$(dirname "$0")/../.." || exit 1
P=$(pwd)/.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; G=experiments/logs
for s in 5 6 7; do until grep -q "COLA_[A-Z]*_sr_edsr_s${s}_TERMINADA" $G/trabajador_*.txt 2>/dev/null; do sleep 20; done; done
bash experiments/colas/traer.sh sr_edsr_s5 sr_edsr_s6 sr_edsr_s7
cd experiments
$P unir_semillas.py oof/sr_edsr_5s.npz oof/sr_edsr_s5.npz oof/sr_edsr_6s.npz > /dev/null
$P unir_semillas.py oof/sr_edsr_6s.npz oof/sr_edsr_s6.npz oof/sr_edsr_7s.npz > /dev/null
$P unir_semillas.py oof/sr_edsr_7s.npz oof/sr_edsr_s7.npz oof/sr_edsr_8s.npz
cd ..
for s in 5 6 7; do grep -hE "^F[123]:" experiments/oof/sr_edsr_s${s}_log.txt | grep -oE "^F[123]|U-Net [0-9.]+" | tr '\n' ' '; echo; done
bash experiments/colas/juez_37.sh j275_sr_edsr_8s.txt sr_edsr=oof/sr_edsr_8s.npz,oof/sr_edsr_8s.npz
echo "$(date +%H:%M) 275 listo"
