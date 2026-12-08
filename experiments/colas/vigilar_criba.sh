#!/bin/bash
# Espera a que terminen las semillas 0-2 de cada miembro (marcadores COLA_*_<nombre>_s<k>_TERMINADA en los logs) y corre
# criba_tres.sh; salida en experiments/logs/criba_<nombre>.txt. Uso: bash experiments/colas/vigilar_criba.sh n1 [n2 ...]
cd "$(dirname "$0")/../.." || exit 1
for n in "$@"; do
  for s in 0 1 2; do until grep -q "COLA_[A-Z]*_${n}_s${s}_TERMINADA" experiments/logs/*.txt 2>/dev/null; do sleep 30; done; done
  bash experiments/colas/criba_tres.sh $n > experiments/logs/criba_$n.txt 2>&1
  echo "$(date +%H:%M) $n: $(grep -h 'cribado' experiments/logs/criba_$n.txt | grep -oE 'folds \[[0-9., ]+\]') | $(grep -h '^juez' experiments/logs/criba_$n.txt | grep -oE 'Δ F1.*P\(Δ>0\)')"
done
