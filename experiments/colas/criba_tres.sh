#!/bin/bash
# Sexta tanda: junta las 3 semillas de un miembro corrido con F1/F2/F3 (s0 en la PC, s1 en L1, s2 en L2; o todas en L3 con
# DONDE=l3), corre el cribado m10 encima de rn34 + rn18 + sr_edsr + sr_edsr30 + sr_le330 + sr_le340 + sr_le330dem y el juez completo encima del #45 (desde la it. 298).
# Uso: bash experiments/colas/criba_tres.sh <nombre>   (archivos oof/<nombre>_s{0,1,2}.npz; traer.sh los busca)
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; n=$1
R1=mauri-hp:Proyectos/repos/ia_synergia_pucp/experiments/oof; R2=lap-don:Documents/baba/ia_synergia_pucp/experiments/oof
R3=maurice-hp:Documentos/Hackathons/ia_synergia_pucp/experiments/oof
bash experiments/colas/traer.sh ${n}_s0 ${n}_s1 ${n}_s2
for s in 0 1 2; do grep -hE "^F[123]:" $L/${n}_s${s}_log.txt 2>/dev/null | cut -c1-60 | tr '\n' ' '; [ -f $L/${n}_s${s}_log.txt ] && echo; done
$P experiments/unir_semillas.py oof/${n}_s0.npz oof/${n}_s1.npz oof/${n}_s01.npz > /dev/null
$P experiments/unir_semillas.py oof/${n}_s01.npz oof/${n}_s2.npz oof/${n}_3s.npz
echo "cribado m10 (base #45 0.5197 · 0.5057): $(bash experiments/colas/criba_m10.sh rn34=oof/k_rn34_sn.npz rn18=oof/rn18_sn.npz sr_edsr=oof/sr_edsr_5s.npz sr_edsr30=oof/sr_edsr30_5s.npz sr_le330=oof/sr_le330_5s.npz sr_le340=oof/sr_le340_5s.npz sr_le330dem=oof/sr_le330dem_5s.npz $n=oof/${n}_3s.npz)"
bash experiments/colas/juez_45.sh j_${n}_3s.txt $n=oof/${n}_3s.npz,oof/${n}_3s.npz
