#!/bin/bash
# It. 252 en L3: espera a rn18_x3 (247) y corre rn34 + lc4, F1/F2/F3, semillas 0-2.
cd "$(dirname "$0")/../.." || exit 1
until grep -q "COLA_RN_rn18_x3_s2_TERMINADA" experiments/logs/cola_rn18x3_l3.txt 2>/dev/null; do sleep 30; done
ssh maurice-hp 'cd ~/Documentos/Hackathons/ia_synergia_pucp && for s in 0 1 2; do EXTRA="--lc 4" bash experiments/colas/cola_rn.sh 34 F1,F2,F3 $s rn34lc_s$s; done'
