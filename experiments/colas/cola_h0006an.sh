#!/bin/bash
# Objetivo 0.53, iteración 45: especialista 00–06 UTC sobre los análogos (receta u_an: residuo sobre analogos_v2_24h, con
# los análogos como entrada) → base distinta a h0006 (residuo sobre el GFS). Los análogos son lo mejor cerca del reinicio
# (0.871 a las 00 UTC). Regla (escrita antes): S = promedio(h0006, h0006an) en el esquema α a las 03 UTC; acumulable si
# mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds; enviable si el acumulado llega a ≥ +0.001 sobre el #21.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16"
B="--sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T $B "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre h0006an --horas-ent 0-6 --epocas 120 --cada 40 --folds F2,F3 --semillas 0,1,2
corre h0006an_f1 --horas-ent 0-6 --epocas 120 --cada 40 --folds F1 --semillas 0,1,2
$P - <<'PY'
import numpy as np
for a, b, o in (("k_h0006_t3c", "h0006an", "h0006_an"), ("k_h0006_t3c_f1", "h0006an_f1", "h0006_an_f1")):
    A, B = np.load(f"experiments/oof/{a}.npz"), np.load(f"experiments/oof/{b}.npz")
    pb = {k: i for i, k in enumerate(B["oof_idx"].tolist())}
    np.savez_compressed(f"experiments/oof/{o}.npz", oof_idx=A["oof_idx"], oof_P=(A["oof_P"] + B["oof_P"][[pb[k] for k in A["oof_idx"].tolist()]]) / 2)
PY
$P experiments/b7_especialistas_hora.py 3=oof/h0006_an.npz,oof/h0006_an_f1.npz --solo-alfa 2>&1 | grep -v Warning
$P experiments/b7_especialistas_hora.py 3=oof/h0006an.npz,oof/h0006an_f1.npz --solo-alfa 2>&1 | grep -v Warning
echo "$(date +%H:%M) FIN_COLA_H0006AN"
