#!/bin/bash
# Cola Q (29-11, plan v5.1): I1 · U-Net + ConvGRU que recorre el día desde el reinicio de las 00 UTC (m7 --recurrente).
# Misma configuración que t3c; lote = 2 días (48 horas). Primero una prueba de 1 época; luego 3 semillas en F2/F3.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_P="$1"
until grep -q "COLA_P_TERMINADA" "$LOG_P" 2>/dev/null; do sleep 20; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --gfs17 16 $F --recurrente --lote-dias 2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[23]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -4)"; }
corre zz_gru_prueba $G0 --epocas 1 --cada 1 --folds F3 --semillas 0
grep -q Guardado $L/zz_gru_prueba_log.txt || { echo "PRUEBA FALLÓ"; echo "$(date +%H:%M) COLA_Q_TERMINADA"; exit 1; }
rm -f $L/zz_gru_prueba.npz
corre q_gru_e30 $G0 --epocas 30 --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) COLA_Q_TERMINADA"
