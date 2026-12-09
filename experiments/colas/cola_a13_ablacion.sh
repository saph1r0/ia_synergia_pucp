#!/bin/bash
# A13 · ablación del relieve y del lugar (ver docs/modelo/registor.md, sección A13). GPU local, un trabajo a la vez.
cd "$(dirname "$0")/../.."
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
BASE="--sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16"
REL="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
SINREL="--feats gfs_ventana,hora"
LUGAR="--static 8 --coords"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre ab_sinrel   $BASE $SINREL $LUGAR $CV
corre ab_sinlugar $BASE $REL $CV
corre ab_ref      $BASE $REL $LUGAR $CV
corre ab_sinnada  $BASE $SINREL $CV
echo "$(date +%H:%M) COLA_A13_TERMINADA"
