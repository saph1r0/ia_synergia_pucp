#!/bin/bash
# It. 286: sr_le3 (3 semillas) encima de #41 + sr_edsr30 (5 semillas). Espera a que armar_42.sh una sr_edsr30_5s.
cd "$(dirname "$0")/../.." || exit 1
until grep -q "P(Δ>0)" experiments/oof/j283_sr30_5s.txt 2>/dev/null; do sleep 20; done
echo "base #42 (sr_edsr30 5s): $(tail -1 experiments/oof/j283_sr30_5s.txt | cut -c1-200)"
bash experiments/colas/juez_41.sh j286_sr30_le3.txt sr_edsr30=oof/sr_edsr30_5s.npz,oof/sr_edsr30_5s.npz sr_le3=oof/sr_le3_3s.npz,oof/sr_le3_3s.npz
echo "$(date +%H:%M) 286 listo"
