#!/bin/bash
# Sexta tanda: junta las 3 semillas de un miembro corrido con F1/F2/F3 (s0 en la PC, s1 en L1, s2 en L2; o todas en L3 con
# DONDE=l3), corre el cribado m10 encima de rn34 + rn18 y el juez completo encima del #37.
# Uso: bash experiments/colas/criba_tres.sh <nombre>   (archivos oof/<nombre>_s{0,1,2}.npz)
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; n=$1
R1=mauri-hp:Proyectos/repos/ia_synergia_pucp/experiments/oof; R2=lap-don:Documents/baba/ia_synergia_pucp/experiments/oof
R3=maurice-hp:Documentos/Hackathons/ia_synergia_pucp/experiments/oof
if [ "${DONDE:-}" = l3 ]; then for s in 0 1 2; do scp -q $R3/${n}_s$s.npz $L/ || exit 1; done
else scp -q $R1/${n}_s1.npz $L/ && scp -q $R2/${n}_s2.npz $L/ || exit 1; fi
for s in 0 1 2; do grep -hE "^F[123]:" $L/${n}_s${s}_log.txt 2>/dev/null | cut -c1-60 | tr '\n' ' '; [ -f $L/${n}_s${s}_log.txt ] && echo; done
$P experiments/unir_semillas.py oof/${n}_s0.npz oof/${n}_s1.npz oof/${n}_s01.npz > /dev/null
$P experiments/unir_semillas.py oof/${n}_s01.npz oof/${n}_s2.npz oof/${n}_3s.npz
echo "cribado m10 (base 0.5165 · 0.5035): $(bash experiments/colas/criba_m10.sh rn34=oof/k_rn34_sn.npz rn18=oof/rn18_sn.npz $n=oof/${n}_3s.npz)"
bash experiments/colas/juez_37.sh j_${n}_3s.txt $n=oof/${n}_3s.npz,oof/${n}_3s.npz
