#!/bin/bash
# Noche del 29 al 30-11 (plan v6): A y G como candidatos; E (semillas 5–9 de b3, u3, u2); mezcla final → CSV #12.
# Criterios en registor.md ("Plan v6 · noche"). Cada paso deja su resultado en este log.
P=.venv/bin/python; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
B="--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 $F"
G0="$B --epocas 25 --gfs17 16"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; echo "$(date +%H:%M) fin $1: $(grep -E '^CV|Guardado|Error|Traceback' $L/$1_log.txt | cut -c1-140 | head -2)"; }
pasa_miembro () {   # $1 = archivo OOF F2/F3 → 0 si suma +0.001 en F2 y F3 a la mezcla del #9
  local R; R=$($P experiments/a4_miembro_nuevo.py nuevo=$1 --iw 0 2>&1 | grep "Δ F2"); echo "$(date +%H:%M) junio $1: $R"
  $P -c "import re,sys; m=re.search(r'Δ F2 ([+-][0-9.]+) Δ F3 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0.001 and float(m[2])>=0.001 else 1)" "$R"
}
pasa_f1 () {        # $1 = OOF F2/F3, $2 = OOF F1 → 0 si no pierde en F1
  local R; R=$($P experiments/a5_control_f1.py --nuevo nuevo=$1,$2 2>&1 | grep -E "^  #9 \+ nuevo  "); echo "$(date +%H:%M) F1 $1: $R"
  $P -c "import re,sys; m=re.search(r'Δ vs #9 ([+-][0-9.]+)', sys.argv[1]); sys.exit(0 if m and float(m[1])>=0 else 1)" "$R"
}
NUEVOS=""
# ---------- A y G: cribado → F1 → final
corre a6_aux   $G0 --aux-t 0.5 --aux-relieve 0.1 --folds F2,F3 --semillas 0,1,2
corre g6_estab $G0 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,estabilidad --folds F2,F3 --semillas 0,1,2
for c in "a6_aux|--aux-t 0.5 --aux-relieve 0.1" "g6_estab|--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo,estabilidad"; do
  n=${c%%|*}; extra=${c#*|}
  [ -f $L/$n.npz ] || { echo "$(date +%H:%M) $n sin resultado"; continue; }
  if pasa_miembro oof/$n.npz; then
    echo "$(date +%H:%M) $n PASA junio → F1"
    corre ${n}_f1 $G0 $extra --folds F1 --semillas 0,1,2
    if pasa_f1 oof/$n.npz oof/${n}_f1.npz; then
      echo "$(date +%H:%M) $n PASA F1 → final 5 semillas"
      corre ${n}_fin $G0 $extra --folds "" --final --semillas 0,1,2,3,4
      [ -f $L/${n}_fin_test.npz ] && NUEVOS="$NUEVOS $n=oof/$n.npz:oof/${n}_fin_test.npz"
    else echo "$(date +%H:%M) $n NO PASA F1"; fi
  else echo "$(date +%H:%M) $n NO PASA junio"; fi
done
# ---------- E: semillas 5–9 de b3, u3 y u2 (configuración del notebook)
corre e_b3_s59 $G0 --ridge-in --ridge oof/ridge_M1w_24h.npz --folds "" --final --semillas 5,6,7,8,9
corre e_u3_s59 $B --epocas 30 --ridge-in --ridge oof/ridge_M1w_24h.npz --folds "" --final --semillas 5,6,7,8,9
corre e_u2_s59 --ridge-in --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 $F --folds "" --final --semillas 5,6,7,8,9
$P - <<'PY'
import numpy as np
L = "experiments/oof/"
for viejo, nuevo, sal in [("b3_final_test", "e_b3_s59_test", "b3_10s_test"), ("t3a_final_test", "e_u3_s59_test", "u3_10s_test"),
                          ("unet_ema_5s_full", "e_u2_s59_test", "u2_10s_test")]:
    a, b = np.load(L + viejo + ".npz"), np.load(L + nuevo + ".npz")
    pos = {k: i for i, k in enumerate(b["test_idx"].tolist())}
    B = b["test_P"][[pos[k] for k in a["test_idx"].tolist()]]
    c = [round(float(np.corrcoef(a["test_P"][..., k].ravel(), B[..., k].ravel())[0, 1]), 4) for k in range(4)]
    ok = min(c) >= 0.99
    print(f"E {sal}: corr semillas 0–4 vs 5–9 {c} -> {'OK' if ok else 'NO (se usa solo 0–4)'}")
    np.savez_compressed(L + sal + ".npz", test_idx=a["test_idx"], test_P=((a["test_P"] + B) / 2) if ok else a["test_P"])
PY
# ---------- mezcla final y CSV #12
M="t3c=oof/t3c_5s.npz:oof/t3c_10s_test.npz b3=oof/b3_gfs17.npz:oof/b3_10s_test.npz u3=oof/t3a_5s.npz:oof/u3_10s_test.npz u2=oof/unet_ema_5s_full.npz:oof/u2_10s_test.npz vesp=oof/f_vesp_uv5.npz:oof/vesp_10s_uv_test.npz rht=oof/rht_5s_only.npz:oof/rht_10s_only_test.npz"
echo "$(date +%H:%M) mezcla: #9 + E +${NUEVOS:- (sin miembros nuevos)}"
$P experiments/m10_ensamble.py $M $NUEVOS --csv submissions/sub_12_plan_v6.csv 2>&1 | grep -E "ENSAMBLE|CSV|pesos finales" | cut -c1-400
$P - <<'PY'
import pandas as pd, numpy as np
a = pd.read_csv("submissions/sub_09_8_con_10_semillas.csv"); b = pd.read_csv("submissions/sub_12_plan_v6.csv")
s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == 646800 and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("SANIDAD", "OK" if ok else "FALLA", "| corr con #9:", [round(float(np.corrcoef(a[v], b[v])[0, 1]), 4) for v in ["RH", "T", "U", "V"]],
      "| dif RMS con #9:", [round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 3) for v in ["RH", "T", "U", "V"]],
      "| p99 viento %.2f" % np.percentile(np.hypot(b.U, b.V), 99))
PY
echo "$(date +%H:%M) CSV #12 LISTO: submissions/sub_12_plan_v6.csv"
echo "CADENA_NOCHE_TERMINADA"
