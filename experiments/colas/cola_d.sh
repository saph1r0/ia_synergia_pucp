#!/bin/bash
# Cola D (plan v4): espera a que termine la cola C y sigue con miembros diversos para la mezcla.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
while pgrep -f "experiments/oof/cola_c.sh" > /dev/null; do sleep 30; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
RID="--ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F"
U3="--sobre gfs --static 8 --ridge-in --ridge oof/ridge_M1w_24h.npz --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre d_u2g        $RID --gfs17 16 --folds F2,F3 --semillas 0,1,2
corre d_u3e25_final $U3 --folds "" --final --semillas 0,1,2,3,4
echo "$(date +%H:%M) COLA_D_TERMINADA"
