#!/bin/bash
# It. 253: DenseNet-121 (F1/F2/F3), semilla 0 en la PC, 1 en L1, 2 en L2, cada una al terminar su cola 248-250.
cd "$(dirname "$0")/../.." || exit 1
esperar() { until grep -q "COLA_RN_$1_TERMINADA" "$2" 2>/dev/null; do sleep 30; done; }
( esperar rn34gl_s0 experiments/logs/cola_248_pc.txt; bash experiments/colas/cola_rn.sh 121 F1,F2,F3 0 dn121_s0 ) > experiments/logs/cola_253_pc.txt 2>&1 &
( esperar rn34gl_s1 experiments/logs/cola_248_l1.txt
  ssh mauri-hp "cd /c/Users/mauri/Proyectos/repos/ia_synergia_pucp && bash experiments/colas/cola_rn.sh 121 F1,F2,F3 1 dn121_s1" ) > experiments/logs/cola_253_l1.txt 2>&1 &
( esperar rn34gl_s2 experiments/logs/cola_248_l2.txt
  ssh lap-don "cd /c/Users/mario/Documents/baba/ia_synergia_pucp && bash experiments/colas/cola_rn.sh 121 F1,F2,F3 2 dn121_s2" ) > experiments/logs/cola_253_l2.txt 2>&1 &
wait
