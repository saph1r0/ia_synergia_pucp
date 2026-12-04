#!/bin/bash
# Objetivo 0.53, iteración 30: h03 (especialista 01–05 UTC) con 5 semillas (3 y 4 nuevas) → h03x5; α solo a las 03 UTC.
# Regla (escrita antes de correr): b7 esquema α, 46 días Δ ≥ +0.001 sobre el #20 e IC90 > 0. Espera a cola_horas.sh.
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q "FIN_COLA_HORAS" $L/cola_horas_run.txt 2>/dev/null; do read -t 60 < /dev/zero 2>/dev/null || sleep 60; done
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --sobre gfs"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $T "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-150; }
corre h03_s34 --horas-ent 1-5 --epocas 120 --cada 40 --folds F2,F3 --semillas 3,4
corre h03_s34_f1 --horas-ent 1-5 --epocas 120 --cada 40 --folds F1 --semillas 3,4
$P - <<'PY'
import numpy as np
for a, b, o in (("h03", "h03_s34", "h03x5"), ("h03_f1", "h03_s34_f1", "h03x5_f1")):
    A, B = np.load(f"experiments/oof/{a}.npz"), np.load(f"experiments/oof/{b}.npz")
    assert (A["oof_idx"] == B["oof_idx"]).all()
    s = {k: A[k] for k in A.files if k.startswith("oof_P_s")}; s.update({k: B[k] for k in B.files if k.startswith("oof_P_s")})
    np.savez_compressed(f"experiments/oof/{o}.npz", oof_idx=A["oof_idx"], oof_P=np.mean(list(s.values()), 0), **s)
    print(o, sorted(s))
PY
$P experiments/b7_especialistas_hora.py 3=oof/h03x5.npz,oof/h03x5_f1.npz 2>&1 | grep -v Warning | tee $L/h03x5_regla.txt
echo "$(date +%H:%M) FIN_COLA_H03_S34"
