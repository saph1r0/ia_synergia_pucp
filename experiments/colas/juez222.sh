#!/bin/bash
# It. 222: une vesp_dannv (s0 de maurice-hp + s1,2 de la PC), compara U y V con f_vesp (semillas 0–2) y criba en m10.
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; L=experiments/oof; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
for i in 1 2 3; do timeout 300 scp -q -o ConnectTimeout=10 maurice-hp:Documentos/Hackathons/ia_synergia_pucp/experiments/oof/vesp_dannv_s0.npz $L/ && break; sleep 5; done
$P experiments/unir_semillas.py oof/vesp_dannv_s0.npz oof/vesp_dannv_s12.npz oof/vesp_dannv_3s.npz
$P - <<'PY'
import sys; sys.path.insert(0, "experiments"); import numpy as np, datos as D
d = D.cargar(); Y = d["Ytr"]; f = {x["nombre"]: x for x in D.folds()}
def viento(n):
    z = np.load(f"experiments/oof/{n}.npz"); pos = {k: i for i, k in enumerate(z["oof_idx"])}; r = []
    for k in ("F2", "F3"):
        e = f[k]["val_eval"]; Pk = z["oof_P"][[pos[i] for i in e]]; Yk = Y[e]
        ru, rv = [float(np.sqrt(np.nanmean((Pk[..., j] - Yk[..., j]) ** 2))) for j in (2, 3)]
        r.append((ru, rv, 0.5 * (ru / 2.6776 + rv / 2.0876)))
    return r
a, b = viento("f_vesp"), viento("vesp_dannv_3s")
for k, x, y in zip(("F2", "F3"), a, b):
    print(f"cribado 222 {k}: vesp_dannv U {y[0]:.4f} V {y[1]:.4f} (viento {y[2]:.4f}) | f_vesp U {x[0]:.4f} V {x[1]:.4f} (viento {x[2]:.4f}) | Δ {y[2]-x[2]:+.4f}")
PY
$P experiments/hacer_uv.py oof/vesp_dannv_3s.npz oof/t3c_5s.npz oof/vesp_dannv_uv.npz
echo "m10 con vesp_dannv en lugar de vesp (informativo; la regla pide primero mejorar U y V en los dos folds):"
QUITAR=vesp bash experiments/colas/criba_m10.sh vesp=oof/vesp_dannv_uv.npz
