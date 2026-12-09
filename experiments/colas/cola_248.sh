#!/bin/bash
# It. 248-250: ResNet con pesos preentrenados de otras recetas (timm), F1/F2/F3 por semilla, repartidas en PC, L1 y L2.
# Cada máquina espera a que termine su VGG (241) y corre rn34a1, rn18sw y rn34gl con su semilla.
# Uso: bash experiments/colas/cola_248.sh   (desde la PC; logs en experiments/logs/cola_248_{pc,l1,l2}.txt)
cd "$(dirname "$0")/../.." || exit 1
REC='EXTRA="--rn-pesos a1" bash experiments/colas/cola_rn.sh 34 F1,F2,F3 S rn34a1_sS; EXTRA="--rn-pesos swsl" bash experiments/colas/cola_rn.sh 18 F1,F2,F3 S rn18sw_sS; EXTRA="--rn-pesos gluon" bash experiments/colas/cola_rn.sh 34 F1,F2,F3 S rn34gl_sS'
esperar() { until grep -q "COLA_ENC_$1_TERMINADA" "$2" 2>/dev/null; do sleep 30; done; }
( esperar vgg_sn_s0 experiments/logs/cola_vgg_s0_pc.txt; bash -c "${REC//S/0}" ) > experiments/logs/cola_248_pc.txt 2>&1 &
( esperar vgg_sn_s1 experiments/logs/cola_vgg_s1_l1.txt
  ssh mauri-hp "cd /c/Users/mauri/Proyectos/repos/ia_synergia_pucp && ${REC//S/1}" ) > experiments/logs/cola_248_l1.txt 2>&1 &
( esperar vgg_sn_s2 experiments/logs/cola_vgg_s2_l2.txt
  ssh lap-don "cd /c/Users/mario/Documents/baba/ia_synergia_pucp && ${REC//S/2}" ) > experiments/logs/cola_248_l2.txt 2>&1 &
wait
