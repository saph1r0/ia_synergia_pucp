#!/bin/bash
# Objetivo 0.53, iteración 55: t3c sobre la base "núcleo" (GFS interpolado como el WPS; m12_nucleo_base.py) en vez de la
# bilineal. Regla (escrita antes): etapa 1 = cribado pareado con o_t3c_tta (c6) ≥ +0.002 en F2 y en F3, o como miembro
# nuevo de la mezcla (a10/b4) ≥ +0.0005 en F2 y F3; si pasa → F1 y regla de 46 días; si además supera a t3c → versión
# núcleo de vesp y rht. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_nucleo.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_H00L0 $L/cola_h00l0.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-200; }
corre t3c_nb --sobre nucleo --ridge oof/nucleo_24h.npz --folds F2,F3 --semillas 0,1,2
$P experiments/c6_comparar.py base=oof/o_t3c_tta.npz t3c_nb=oof/t3c_nb.npz 2>&1 | grep -v Warning | tee $L/t3c_nb_cribado.txt
echo "$(date +%H:%M) FIN_COLA_NUCLEO"
