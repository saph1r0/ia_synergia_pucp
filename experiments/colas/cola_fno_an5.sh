#!/bin/bash
# Objetivo 0.53, iteración 18: fno_an con 5 semillas (3 y 4 nuevas) → oof/fno_an5.npz y oof/fno_an5_f1.npz; paquete con b4.
# Regla (escrita antes de correr): b4 --nuevo fno_an5 --mas h00, "00 propio + extras" 46 días ≥ +0.0023 e IC90 > 0.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --fno 32,12,10,4 --coords --wd 0.05 --drop 0.3 --ema 0.999"
B="--sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz --epocas 30"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $F $B "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre fno_an_s34 --folds F2,F3 --semillas 3,4
corre fno_an_s34_f1 --folds F1 --semillas 3,4
$P - <<'PY'
import numpy as np
for a, b, o in (("fno_an", "fno_an_s34", "fno_an5"), ("fno_an_f1", "fno_an_s34_f1", "fno_an5_f1")):
    A, B = np.load(f"experiments/oof/{a}.npz"), np.load(f"experiments/oof/{b}.npz")
    assert (A["oof_idx"] == B["oof_idx"]).all()
    s = {k: A[k] for k in A.files if k.startswith("oof_P_s")}; s.update({k: B[k] for k in B.files if k.startswith("oof_P_s")})
    np.savez_compressed(f"experiments/oof/{o}.npz", oof_idx=A["oof_idx"], oof_P=np.mean(list(s.values()), 0), **s)
    print(o, sorted(s))
PY
$P experiments/b4_hora00.py --nuevo fno_an5=oof/fno_an5.npz,oof/fno_an5_f1.npz --mas h00=oof/h00.npz,oof/h00_f1.npz 2>&1 | grep -E "días|nuevos" | tee $L/fno_an5_regla.txt
echo "$(date +%H:%M) FIN_COLA_FNO_AN5"
