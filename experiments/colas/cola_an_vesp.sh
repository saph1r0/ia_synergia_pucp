#!/bin/bash
# Iteración 101: especialista de viento + lc4 sobre la base de análogos (miembro extra). Regla en el registor.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_NHW_LC4 $L/cola_nhw_lc4.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz --epocas 25 --lc 4 --vars U,V"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
corre an_vesp_lc4 --folds F2,F3 --semillas 0,1,2
corre an_vesp_lc4_f1 --folds F1 --semillas 0,1,2
$P experiments/hacer_uv.py oof/an_vesp_lc4.npz oof/t3c_5s.npz oof/an_vesp_lc4_m.npz
$P experiments/hacer_uv.py oof/an_vesp_lc4_f1.npz oof/s_t3c_f1.npz oof/an_vesp_lc4_f1_m.npz
B="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz --nuevo vesp_lc4=oof/k_vesp_lc4_m.npz,oof/k_vesp_lc4_f1_m.npz --nuevo an_lc4=oof/an_lc4.npz,oof/an_lc4_f1.npz --nuevo nh24w=oof/nh24w25.npz,oof/nh24w25_f1.npz --nuevo nh24vw=oof/nh24vw.npz,oof/nh24vw_f1.npz --nuevo nh24k6w=oof/nh24k6w.npz,oof/nh24k6w_f1.npz"
$P experiments/b7_especialistas_hora.py $B --nuevo an_vesp=oof/an_vesp_lc4_m.npz,oof/an_vesp_lc4_f1_m.npz 2>&1 | grep -v Warning | tee $L/an_vesp_regla.txt
echo "$(date +%H:%M) FIN_COLA_AN_VESP"
