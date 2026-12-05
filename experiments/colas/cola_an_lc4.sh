#!/bin/bash
# Iteración 74: U-Net t3c + cabeza lineal local sobre la base de análogos (como fno_an: --sobre ridge --ridge-in con
# oof/analogos_v2_24h.npz) → miembro global nuevo con otra base (diversidad). Regla (escrita antes): acumulable si el
# paquete del #22 mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_an_lc4.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz --epocas 25 --lc 4"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
corre an_lc4 --folds F2,F3 --semillas 0,1,2
corre an_lc4_f1 --folds F1 --semillas 0,1,2
B="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz --nuevo vesp_lc4=oof/k_vesp_lc4_m.npz,oof/k_vesp_lc4_f1_m.npz"
$P experiments/b7_especialistas_hora.py $B --nuevo an_lc4=oof/an_lc4.npz,oof/an_lc4_f1.npz 2>&1 | grep -v Warning | tee $L/an_lc4_regla.txt
echo "$(date +%H:%M) FIN_COLA_AN_LC4"
