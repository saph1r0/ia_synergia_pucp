#!/bin/bash
# Sexta tanda: cada máquina, al terminar su cola fija, toma la siguiente línea de experiments/colas/tareas.txt (un comando
# a correr en la raíz del repo de esa máquina) y la corre; si la lista está vacía, espera tareas nuevas.
# Uso: bash experiments/colas/despachador.sh   (logs en experiments/logs/trabajador_{pc,l1,l2,l3}.txt)
cd "$(dirname "$0")/../.." || exit 1
T=experiments/colas/tareas.txt; touch $T
sacar() { until mkdir experiments/colas/.cerrojo 2>/dev/null; do sleep 1; done
  local t; t=$(head -1 $T); [ -n "$t" ] && sed -i 1d $T
  rmdir experiments/colas/.cerrojo; echo "$t"; }
correr() {   # $1 máquina, $2 comando
  case $1 in
    pc) bash -c "$2" ;;
    l1) ssh mauri-hp "cd /c/Users/mauri/Proyectos/repos/ia_synergia_pucp && $2" ;;
    l2) ssh lap-don "cd /c/Users/mario/Documents/baba/ia_synergia_pucp && $2" ;;
    l3) ssh maurice-hp "cd ~/Documentos/Hackathons/ia_synergia_pucp && $2" ;;
  esac; }
trabajador() {   # $1 máquina, $2 marcador que indica el fin de su cola fija, $3 archivo donde aparece
  until grep -q "$2" "$3" 2>/dev/null; do sleep 30; done
  while [ ! -f experiments/colas/.parar ]; do
    t=$(sacar); if [ -z "$t" ]; then sleep 60; continue; fi
    echo "$(date +%H:%M) $1 toma: $t"; correr $1 "$t"
  done; }
trabajador pc COLA_RN_h0006rn34_s2_TERMINADA experiments/logs/cola_254_pc.txt > experiments/logs/trabajador_pc.txt 2>&1 &
trabajador l1 COLA_RN_dn121_s1_TERMINADA experiments/logs/cola_253_l1.txt > experiments/logs/trabajador_l1.txt 2>&1 &
trabajador l2 COLA_RN_dn121_s2_TERMINADA experiments/logs/cola_253_l2.txt > experiments/logs/trabajador_l2.txt 2>&1 &
trabajador l3 COLA_RN_rn34lc_s2_TERMINADA experiments/logs/cola_rn34lc_l3.txt > experiments/logs/trabajador_l3.txt 2>&1 &
wait
