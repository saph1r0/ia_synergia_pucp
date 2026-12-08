#!/bin/bash
# It. 223: trae rw_lc4_sn s0 (mauri-hp) y s1 (lap-don), une con s2 (PC) y corre el juez como miembro extra del #31;
# si no pasa sola, una sola prueba del par rw_lc4_sn + nhvw_lc4_sn (regla escrita antes en registor.md).
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
trae () { for i in 1 2 3; do timeout 300 scp -q -o ConnectTimeout=10 "$1:$2/experiments/oof/$3" $L/ && return 0; sleep 5; done; echo "no se pudo traer $3 de $1"; return 1; }
trae mauri-hp Proyectos/repos/ia_synergia_pucp rw_lc4_sn_s0.npz
trae lap-don Documents/baba/ia_synergia_pucp rw_lc4_sn_s1.npz
$P experiments/unir_semillas.py oof/rw_lc4_sn_s0.npz oof/rw_lc4_sn_s1.npz oof/rw_lc4_sn_s01.npz
$P experiments/unir_semillas.py oof/rw_lc4_sn_s01.npz oof/rw_lc4_sn_s2.npz oof/rw_lc4_sn_3s.npz
source experiments/colas/paquete_24.inc
VIG="--nuevo nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz --nuevo t3sn=oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz"
$P experiments/b7_especialistas_hora.py $B24 $VIG --nuevo rw_lc4_sn=oof/rw_lc4_sn_3s.npz,oof/rw_lc4_sn_3s.npz > $L/j223_rw.txt 2>&1
echo "sola: $(tail -1 $L/j223_rw.txt | cut -c1-200)"
$P experiments/b7_especialistas_hora.py $B24 $VIG --nuevo rw_lc4_sn=oof/rw_lc4_sn_3s.npz,oof/rw_lc4_sn_3s.npz --nuevo nhvw_lc4_sn=oof/nhvw_lc4_sn.npz,oof/nhvw_lc4_sn.npz > $L/j223_par.txt 2>&1
echo "par:  $(tail -1 $L/j223_par.txt | cut -c1-200)"
