#!/bin/bash
# Objetivo 0.53, iteración 10: FNO sobre análogos (variante (b) de P1 pendiente). Misma receta que fno_u2 pero la base
# y la entrada son los análogos residuales cross-fit (oof/analogos_v2_24h.npz, con F1) en vez del ridge.
# Regla (escrita antes de correr): miembro nuevo del #17 → a7 (46 días, IC90 > 0) "-> PASA" y a10/b2 con
# Δ normal ≥ +0.001 en F2 y F3 → recién ahí se entrena el final y se arma el #19.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_analogos.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --fno 32,12,10,4 --coords --wd 0.05 --drop 0.3 --ema 0.999"
B="--sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz --epocas 30"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $F $B "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre fno_an --folds F2,F3 --semillas 0,1,2
$P experiments/c6_comparar.py base=oof/fno_u2.npz fno_an=oof/fno_an.npz 2>&1 | grep -v Warning | tail -6
corre fno_an_f1 --folds F1 --semillas 0,1,2
$P experiments/a7_regla_combinada.py fno_an=oof/fno_an.npz,oof/fno_an_f1.npz --sub submissions/sub_17_fno_u2w_corr.json \
  --extra fno=oof/fno_v1.npz,oof/fno_v1_f1.npz --extra fno_u2=oof/fno_u2.npz,oof/fno_u2_f1.npz \
  --extra fno_u2w=oof/fno_u2w.npz,oof/fno_u2w_f1.npz 2>&1 | grep -v Warning | tee $L/fno_an_regla.txt
echo "$(date +%H:%M) FIN_COLA_ANALOGOS"
