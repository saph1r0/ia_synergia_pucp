#!/bin/bash
# Etapa 2 de DANN (registor 4-12): especialista U,V con DANN λ 0.1, 5 semillas (como f_vesp_uv5). El de RH,T corre en Kaggle.
# Espera a que termine cola_papers.sh. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_dann2.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q "FIN_COLA_PAPERS" $L/cola_papers_run.txt 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || sleep 30; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --sobre gfs"
echo "$(date +%H:%M) inicia vesp_dann01"
$P $S $T --vars U,V --dann 0.1 --folds F2,F3 --semillas 0,1,2,3,4 --nombre vesp_dann01 > $L/vesp_dann01_log.txt 2>&1
grep -E "^F[23]|Error|Traceback|Guardado" $L/vesp_dann01_log.txt | cut -c1-150
echo "$(date +%H:%M) FIN_COLA_DANN2"
