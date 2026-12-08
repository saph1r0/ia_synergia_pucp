#!/bin/bash
# L3 tras eff_sn_s2: it. 242 (rn34 especialista de viento, U,V), semillas 0–2 en serie.
cd "$(dirname "$0")/../.." || exit 1
L=experiments/logs
until grep -q COLA_ENC_eff_sn_s2_TERMINADA $L/cola_eff_s12_l3.txt 2>/dev/null; do sleep 20; done
ssh maurice-hp 'cd ~/Documentos/Hackathons/ia_synergia_pucp && for s in 0 1 2; do EXTRA="--vars U,V" bash experiments/colas/cola_rn.sh 34 F2,F3 $s rn34_uv_s$s; done' > $L/cola_rn34uv_l3.txt 2>&1
