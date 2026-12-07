#!/bin/bash
# It. 187 · cribado sin relieve ni lugar de los miembros pesados del #29 (F2,F3, 3 semillas): rht (RH,T), vesp (U,V),
# fno (FNO sobre GFS) y fno_u2w (FNO sobre ridge_M1w). Reparto (7-12): PC rht · L1 vesp · L2 fno · L3 fno_u2w.
cd "$(dirname "$0")/../.."
export PYTHONUTF8=1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
T3SN="--sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
CV="--folds F2,F3 --semillas 0,1,2"
case $1 in
  rht)     corre rht_sn $T3SN --vars RH,T $CV;;
  vesp)    corre vesp_sn $T3SN --vars U,V $CV;;
  fno)     corre fno_sn --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --fno 32,12,10,4 --feats gfs_ventana,hora $CV;;
  fno_u2w) corre fno_u2w_sn --sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 --fno 32,12,10,4 --feats gfs_ventana,hora $CV;;
esac
