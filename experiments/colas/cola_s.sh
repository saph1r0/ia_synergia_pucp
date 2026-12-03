#!/bin/bash
# Cola S (29-11, revisión de Sophia): miembros de la mezcla del #9 en F1 (control nunca visto), 3 semillas.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_Q2="$1"
until grep -q "COLA_Q2_TERMINADA" "$LOG_Q2" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
B="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 $F"
G0="$B --epocas 25 --gfs17 16"
RW="--ridge-in --ridge oof/ridge_M1w_24h.npz"
F1="--folds F1 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre s_t3c_f1  $G0 $F1
corre s_vesp_f1 $G0 --vars U,V $F1
corre s_rht_f1  $G0 --vars RH,T $F1
corre s_b3_f1   $G0 $RW $F1
corre s_u3_f1   $B --epocas 30 $RW $F1
echo "$(date +%H:%M) COLA_S_TERMINADA"
