#!/bin/bash
# It. 184 · miembros con cabeza local sin relieve ni lugar (cribado F2,F3, 3 semillas). Reparto (7-12):
#   L1 nhw_lc4_sn · L2 an_lc4_sn · L3 t3c_lc4_sn · PC vesp_lc4_sn. Uso: bash cola_sn.sh <id>
cd "$(dirname "$0")/../.."
export PYTHONUTF8=1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
SN="--wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --lc 4 --feats gfs_ventana,hora"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
case $1 in
  nhw)  corre nhw_lc4_sn $SN --sobre ridge --ridge-in --ridge oof/nhw25_24h.npz --folds F2,F3 --semillas 0,1,2;;
  an)   corre an_lc4_sn $SN --sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz --folds F2,F3 --semillas 0,1,2;;
  t3c)  corre t3c_lc4_sn $SN --sobre gfs --folds F2,F3 --semillas 0,1,2;;
  vesp) corre vesp_lc4_sn $SN --sobre gfs --vars U,V --folds F2,F3 --semillas 0,1,2;;
esac
