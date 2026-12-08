#!/bin/bash
# Trae oof/<nombre>.npz y su log desde la máquina que lo corrió (según los logs de las colas); en la PC no hace nada.
# Uso: bash experiments/colas/traer.sh <nombre> [<nombre2> ...]
cd "$(dirname "$0")/../.." || exit 1
L=experiments/oof; G=experiments/logs
R1=mauri-hp:Proyectos/repos/ia_synergia_pucp/experiments/oof; R2=lap-don:Documents/baba/ia_synergia_pucp/experiments/oof
R3=maurice-hp:Documentos/Hackathons/ia_synergia_pucp/experiments/oof
for n in "$@"; do
  m=$(grep -l "COLA_[A-Z]*_${n}_TERMINADA" $G/*.txt 2>/dev/null | head -1)
  case "$m" in
    *_l1.txt) R=$R1 ;; *_l2.txt) R=$R2 ;; *_l3.txt) R=$R3 ;; *) R="" ;;
  esac
  [ -n "$R" ] && { scp -q $R/$n.npz $R/${n}_log.txt $L/ || echo "FALLA traer $n de $R"; }
  [ -f $L/$n.npz ] || echo "FALTA $L/$n.npz (log: ${m:-ninguno})"
done
