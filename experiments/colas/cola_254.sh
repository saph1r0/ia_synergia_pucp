#!/bin/bash
# It. 254 (PC): especialista 00-06 UTC con ResNet-34, F1/F2/F3, semillas 0-2, después de dn121_s0 (253).
cd "$(dirname "$0")/../.." || exit 1
until grep -q "COLA_RN_dn121_s0_TERMINADA" experiments/logs/cola_253_pc.txt 2>/dev/null; do sleep 30; done
for s in 0 1 2; do EPOCAS=80 EXTRA="--horas-ent 0-6 --cada 20" bash experiments/colas/cola_rn.sh 34 F1,F2,F3 $s h0006rn34_s$s; done
