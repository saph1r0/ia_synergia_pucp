#!/bin/bash
# Fase B (plan v4): cola nocturna. Referencia GFS = t4_e25 (25 ép.); referencia ridge = t1_base (30 ép.).
# Un trabajo pesado a la vez. Cada línea "fin" queda en el log de la cola.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
GFS0="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 $F"
GFS="$GFS0 --ridge-in --ridge oof/ridge_M1w_24h.npz"
RID="--ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F"
CV="--folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S ${@:2} --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Error|Traceback' $L/$1_log.txt | head -2)"; }
echo "$(date +%H:%M) pruebas de humo"
for x in "--gfs17 16" "--contexto" "--peso-regimen 0.5"; do
  $P $S $GFS $x --folds F3 --semillas 0 --epocas 1 --cada 1 --nombre humo > $L/humo_log.txt 2>&1 \
    && echo "  humo OK [$x]: $(grep -oE '^F3: .*\| por semilla' $L/humo_log.txt)" || { echo "  HUMO FALLÓ [$x]"; tail -5 $L/humo_log.txt; }
done
rm -f $L/humo.npz
corre b3_gfs17   $GFS --gfs17 16 $CV
corre b_ridgew   $RID --ridge oof/ridge_M1w_24h.npz $CV
corre b_t3c      $GFS0 $CV
corre b2_ctx     $GFS --contexto $CV
corre b1_pr05    $GFS --peso-regimen 0.5 $CV
corre b4_s16     $GFS --static 16 $CV
echo "$(date +%H:%M) COLA_B_TERMINADA"
