#!/bin/bash
# It. 227: une rn18w_lc4_sn (s0 mauri-hp, s1 lap-don, s2 maurice-hp) y criba en m10 encima de rn34 + rn18 (0.5165 · 0.5035).
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
trae () { for i in 1 2 3; do timeout 300 scp -q -o ConnectTimeout=10 "$1:$2/experiments/oof/$3" $L/ && return 0; sleep 5; done; echo "no se pudo traer $3 de $1"; return 1; }
trae mauri-hp Proyectos/repos/ia_synergia_pucp rn18w_s0.npz
trae lap-don Documents/baba/ia_synergia_pucp rn18w_s1.npz
trae maurice-hp Documentos/Hackathons/ia_synergia_pucp rn18w_s2.npz
$P experiments/unir_semillas.py oof/rn18w_s0.npz oof/rn18w_s1.npz oof/rn18w_s01.npz
$P experiments/unir_semillas.py oof/rn18w_s01.npz oof/rn18w_s2.npz oof/rn18w_3s.npz
grep -hE "^F[23]:" $L/rn18w_s*_log.txt 2>/dev/null | cut -c1-100
bash experiments/colas/criba_m10.sh rn34=oof/k_rn34_sn.npz rn18=oof/rn18_sn.npz rn18w=oof/rn18w_3s.npz > $L/c227_rn18w.txt
echo "cribado 227 (base rn34 + rn18: 0.5165 · 0.5035): $(cat $L/c227_rn18w.txt)"
