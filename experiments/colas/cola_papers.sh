#!/bin/bash
# Pendientes de papers_2026.md (sección D): D.3 FiLM con la hora y D.1 DANN con el GFS del test. Un entrenamiento a la vez.
# Cribado como reemplazo de t3c (configuración de t3c, F2/F3, semillas 0–2, pareado con o_t3c_tta) + juez doble (a10)
# con t3c reemplazado en la mezcla del #17. Reglas escritas antes de correr en docs/modelo/registor.md.
# Uso: PY=.venv/Scripts/python bash experiments/colas/cola_papers.sh [film|dann|todo]   (Windows: PY=.venv/Scripts/python)
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
QUE=${1:-todo}
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --sobre gfs --folds F2,F3 --semillas 0,1,2"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "DANN|^F[23]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
juzga () {
  $P experiments/c6_comparar.py base=oof/o_t3c_tta.npz $1=oof/$1.npz 2>&1 | grep -v Warning | tail -6
  $P experiments/a10_juez_doble.py t3c=oof/$1.npz --ref t3c=oof/o_t3c_tta.npz --sub submissions/sub_17_fno_u2w_corr.json 2>&1 | grep -v Warning
}
if [[ $QUE == film || $QUE == todo ]]; then corre pd_t3c_film --film-hora; juzga pd_t3c_film; fi
if [[ $QUE == dann || $QUE == todo ]]; then
  corre pd_t3c_dann01 --dann 0.1; juzga pd_t3c_dann01
  corre pd_t3c_dann03 --dann 0.3; juzga pd_t3c_dann03
fi
echo "$(date +%H:%M) FIN_COLA_PAPERS"
