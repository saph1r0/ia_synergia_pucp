#!/bin/bash
# Cola dinámica: ejecuta en orden los trabajos *.sh de una carpeta (se pueden agregar o reordenar mientras corre).
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_spool.sh <carpeta> [marcador_a_esperar archivo]
cd "$(dirname "$0")/../.." || exit 1
DIR=$1
if [ -n "$2" ]; then until grep -q "$2" "$3" 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done; fi
while [ ! -f "$DIR/PARAR" ]; do
  J=$(ls "$DIR"/*.sh 2>/dev/null | sort | head -1)
  if [ -z "$J" ]; then read -t 60 < /dev/zero 2>/dev/null || true; continue; fi
  mv "$J" "$DIR/hechos/"; echo "$(date +%H:%M) trabajo $(basename "$J")"
  bash "$DIR/hechos/$(basename "$J")"
done
echo "$(date +%H:%M) FIN_SPOOL"
