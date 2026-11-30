#!/bin/bash
# Cola S (I5, I6, I7 de propuestas_sub10.md) sobre la configuración de t3c, F2/F3.
#   I5 s_t3c_ncl05: PAR de U-Nets con correlación negativa (λ 0.5), 3 semillas = 6 redes → comparar con t3c_5s (5 redes).
#   I6 s_t3c_bag5 : 5 semillas, cada una deja afuera 1 de 5 grupos intercalados de semanas → comparar con t3c_5s.
#   I7 s_t3c_ps05 : t3c + horas del val pseudo-etiquetadas por la mezcla del #9 fuera de fold (peso 0.5) → vs c_t3c.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
M9="t3c=oof/t3c_5s.npz:oof/t3c_10s_test.npz b3=oof/b3_gfs17.npz:oof/b3_final_test.npz u3=oof/t3a_5s.npz:oof/t3a_final_test.npz u2=oof/unet_ema_5s_full.npz vesp=oof/f_vesp_uv5.npz:oof/vesp_10s_uv_test.npz rht=oof/rht_5s_only.npz:oof/rht_10s_only_test.npz"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^I7|^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -3)"; }
# I7: el profesor = la mezcla del #9 (OOF fuera de fold + test); CPU, minutos
$P experiments/m10_ensamble.py $M9 --guardar-npz oof/profesor_9.npz > $L/s_profesor_9_log.txt 2>&1; grep -E "ENSAMBLE|Guardado" $L/s_profesor_9_log.txt
corre s_t3c_ps05   $G0 --folds F2,F3 --semillas 0,1,2 --pseudo oof/profesor_9.npz --pseudo-peso 0.5
corre s_t3c_bag5   $G0 --folds F2,F3 --semillas 0,1,2,3,4 --bolsas-semanas 5
corre s_t3c_ncl05  $G0 --folds F2,F3 --semillas 0,1,2 --ncl 0.5
echo "$(date +%H:%M) COLA_S_TERMINADA"
