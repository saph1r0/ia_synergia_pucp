#!/bin/bash
# Cribado con la mezcla global m10 fuera de fold (F2 · F3; base de la quinta tanda 0.5148 · 0.5031).
# Uso: QUITAR=vesp bash experiments/colas/criba_m10.sh vesp=oof/vesp_dannv_uv.npz   (reemplazo)
#      bash experiments/colas/criba_m10.sh nuevo=oof/x.npz                           (miembro extra)
cd "$(dirname "$0")/../.." || exit 1
P=.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
BASE="t3c=oof/t3c_5s.npz b3=oof/b3_gfs17.npz u3=oof/t3a_5s.npz u2=oof/unet_ema_5s_full.npz vesp=oof/f_vesp_uv5.npz rht=oof/rht_5s_only.npz fno=oof/fno_v1.npz fno_u2=oof/fno_u2.npz fno_u2w=oof/fno_u2w.npz fno_an=oof/fno_an5.npz lc4=oof/t3c_lc4_5s.npz vesp_lc4=oof/vesp_lc4_5s_m.npz an_lc4=oof/an_lc4_5s.npz nh24w=oof/nh24w25.npz nh24vw=oof/nh24vw.npz nh24k6w=oof/nh24k6w.npz nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz t3sn=oof/t3sn_10s.npz"
M=""; for m in $BASE; do [ -n "$QUITAR" ] && [ "${m%%=*}" = "$QUITAR" ] && continue; M="$M $m"; done
$P experiments/m10_ensamble.py $M "$@" 2>&1 | grep -E "ENSAMBLE" | cut -c1-200
