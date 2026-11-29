#!/bin/bash
# OJO (29-11, 18:25): I3 ya se corrió con la versión de Angelo (colas/cola_o.sh, o_t3c_tta) y NO pasa (⅛: F3 −0.0028; ¼: F3 −0.0102).
# Cola P (I3 de propuestas_sub10.md): TTA con el GFS desplazado ±δ celdas al N/S y al E/O (5 versiones promediadas).
# Un solo entrenamiento por miembro: el mismo .npz trae oof_P_sintta (pareado exacto), oof_P_tta0.25 y oof_P_tta0.125;
# oof_P = el primer δ. Misma configuración y semillas que c_t3c / f_vesp / j_esp_rht.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 $F"
CV="--folds F2,F3 --semillas 0,1,2 --tta 0.25,0.125"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | head -4)"; }
corre p_t3c_tta  $G0 $CV
corre p_vesp_tta $G0 --vars U,V $CV
corre p_rht_tta  $G0 --vars RH,T $CV
echo "$(date +%H:%M) COLA_P_TERMINADA"
