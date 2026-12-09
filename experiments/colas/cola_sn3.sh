#!/bin/bash
# It. 188-189 · más miembros globales sin relieve ni lugar (cribado F2,F3, 3 semillas, PC):
#   t3sn_vm60: t3sn con la pérdida ponderada por recencia (vida media 60 d; lo global con recencia es lo que se traslada al LB)
#   nhw_sn: U-Net sin relieve ni lugar y SIN cabeza local sobre la base núcleo con recencia (nhw25_24h)
cd "$(dirname "$0")/../.."
export PYTHONUTF8=1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
T3SN="--sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
CV="--folds F2,F3 --semillas 0,1,2"
corre t3sn_vm60 $T3SN --vida-media 60 $CV
corre nhw_sn --sobre ridge --ridge-in --ridge oof/nhw25_24h.npz --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora $CV
# It. 190 · t3sn sin el codificador del GFS grueso 17×13 (--gfs17 0): ¿también sobreajusta, como el relieve?
corre t3sn_g0 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 0 --feats gfs_ventana,hora $CV
# It. 192 · finales de t3sn con las semillas 5-9 (PC)
corre t3sn_fin_s59 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora --folds "" --final --semillas 5,6,7,8,9
# It. 193 · capacidad y regularización de t3sn (cribado F2,F3, 3 semillas): ancho 64 (PC), ancho 32 (L3), dropout 0.45 (L2)
corre t3sn_b64 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora --base 64 $CV
# It. 194 · t3sn con 32 canales en el codificador del GFS grueso (la 190 mostró que esa rama vale ~+0.012)
corre t3sn_g32 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 32 --feats gfs_ventana,hora $CV
# It. 196 · receta de nhw_lc4_sn sobre la base núcleo de viento cruzado (nhvw25_24h), F1,F2,F3 con 3 semillas, para el juez directo
corre nhvw_lc4_sn --sobre ridge --ridge-in --ridge oof/nhvw25_24h.npz --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --lc 4 --feats gfs_ventana,hora --folds F1,F2,F3 --semillas 0,1,2
# It. 200 · final de t3sn con las semillas 10-14
corre t3sn_fin_s1014 --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora --folds "" --final --semillas 10,11,12,13,14
