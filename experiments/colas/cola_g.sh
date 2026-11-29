#!/bin/bash
# Cola G (plan v5): 8.4 suavizado temporal sobre T3c. Espera a que la cola F termine la aceptación de T3c
# (e_t3c_s34) y corta el resto de la cola F (contexto, static 16, pesos por régimen: valor esperado bajo).
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
LOG_F="$1"                                   # archivo de salida de la cola F
until grep -q "fin e_t3c_s34" "$LOG_F" 2>/dev/null; do sleep 20; done
pkill -f "bash experiments/colas/cola_f.sh"; sleep 2; pkill -f -- "--nombre e_ctx"; sleep 5
echo "$(date +%H:%M) cola F cortada después de e_t3c_s34"
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -2)"; }
corre g_t3c_todas $G0 --pred-todas --folds F2,F3 --semillas 0,1,2
echo "$(date +%H:%M) evaluación del suavizado"
$P experiments/m_suavizado.py --cv oof/g_t3c_todas.npz 2>&1 | grep -v Warn
echo "$(date +%H:%M) COLA_G_TERMINADA"
