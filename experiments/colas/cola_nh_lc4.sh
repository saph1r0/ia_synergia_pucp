#!/bin/bash
# Iteración 80: U-Net t3c + lc4 sobre la base núcleo por hora (oof/nh_24h.npz, m12_nucleo_horas24.py), miembro global
# nuevo. Regla (escrita antes): acumulable si el paquete de la 74 mejora en ≥ +0.0002 en los 46 días sin empeorar folds.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_nh_lc4.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_AN_LC4_FIN $L/cola_an_lc4_fin.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre ridge --ridge-in --ridge oof/nh_24h.npz --epocas 25 --lc 4"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
corre nh_lc4 --folds F2,F3 --semillas 0,1,2
corre nh_lc4_f1 --folds F1 --semillas 0,1,2
B="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz --nuevo vesp_lc4=oof/k_vesp_lc4_m.npz,oof/k_vesp_lc4_f1_m.npz --nuevo nh24=oof/nh24.npz,oof/nh24_f1.npz --nuevo an_lc4=oof/an_lc4.npz,oof/an_lc4_f1.npz"
$P experiments/b7_especialistas_hora.py $B --nuevo nh_lc4=oof/nh_lc4.npz,oof/nh_lc4_f1.npz 2>&1 | grep -v Warning | tee $L/nh_lc4_regla.txt
echo "$(date +%H:%M) FIN_COLA_NH_LC4"
