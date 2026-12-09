#!/bin/bash
# It. 215 · t3sn_dann = receta de t3sn + DANN λ 0.1 (dominio objetivo: X de test.npz, jul–ago; autorizado por la
# organización el 7-12). Reparto en 4 máquinas (la PC es ~2.3× más rápida que las laptops):
#   pc : F2/F3 semillas 0–2 (cribado, ~1 h) y después el final de las semillas 3–4
#   l1 : F2/F3 semillas 3–4                (mauri-hp)
#   l2 : F1 semillas 0–4                   (lap-don)
#   l3 : final semillas 0–2                (maurice-hp)
# Uso: bash experiments/colas/cola_dann.sh <pc|l1|l2|l3> > experiments/logs/cola_dann_<parte>.txt 2>&1
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; [ -x "$P" ] || P=.venv/bin/python
S=experiments/m7_unet_residual.py; L=experiments/oof
export PYTHONUTF8=1
SN="--sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora --dann 0.1"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^F[123]:|^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-200 | tr '\n' ' ')"; }
case "$1" in
  pc) corre t3sn_dann        $SN --folds F2,F3 --semillas 0,1,2
      corre t3sn_dann_fin_b  $SN --folds "" --final --semillas 3,4 ;;
  l1) corre t3sn_dann_s34    $SN --folds F2,F3 --semillas 3,4 ;;
  l2) corre t3sn_dann_f1     $SN --folds F1 --semillas 0,1,2,3,4 ;;
  l3) corre t3sn_dann_fin_a  $SN --folds "" --final --semillas 0,1,2 ;;
  *) echo "parte desconocida: $1 (pc|l1|l2|l3)"; exit 1 ;;
esac
echo "$(date +%H:%M) COLA_DANN_$1_TERMINADA"
