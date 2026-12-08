#!/bin/bash
# It. 272: une las 5 semillas de sr_edsr (validación F1/F2/F3 y final), corre el juez con 5 semillas encima del #37 y
# arma el candidato #41 = #37 + sr_edsr (no lo envía). Uso: bash experiments/colas/armar_41.sh
cd "$(dirname "$0")/../.." || exit 1
P=$(pwd)/.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; G=experiments/logs
for n in sr_edsr_s3 sr_edsr_s4 sr_edsr_fin_s0 sr_edsr_fin_s1 sr_edsr_fin_s2 sr_edsr_fin_s3 sr_edsr_fin_s4; do
  until grep -q "COLA_[A-Z]*_${n}_TERMINADA" $G/trabajador_*.txt 2>/dev/null; do sleep 20; done; done
bash experiments/colas/traer.sh sr_edsr_s3 sr_edsr_s4
for s in 0 1 2 3 4; do m=$(grep -l "COLA_ENC_sr_edsr_fin_s${s}_TERMINADA" $G/trabajador_*.txt | head -1)
  case "$m" in *_l1.txt) R=mauri-hp:Proyectos/repos/ia_synergia_pucp ;; *_l2.txt) R=lap-don:Documents/baba/ia_synergia_pucp ;;
    *_l3.txt) R=maurice-hp:Documentos/Hackathons/ia_synergia_pucp ;; *) R="" ;; esac
  [ -n "$R" ] && scp -q $R/experiments/oof/sr_edsr_fin_s${s}_test.npz $R/experiments/oof/sr_edsr_fin_s${s}_log.txt experiments/oof/
  [ -f experiments/oof/sr_edsr_fin_s${s}_test.npz ] || echo "FALTA sr_edsr_fin_s${s}_test.npz"; done
cd experiments
$P unir_semillas.py oof/sr_edsr_3s.npz oof/sr_edsr_s3.npz oof/sr_edsr_4s.npz > /dev/null
$P unir_semillas.py oof/sr_edsr_4s.npz oof/sr_edsr_s4.npz oof/sr_edsr_5s.npz
$P unir_finales.py oof/sr_edsr_fin_test.npz oof/sr_edsr_fin_s0_test.npz:1 oof/sr_edsr_fin_s1_test.npz:1 oof/sr_edsr_fin_s2_test.npz:1 oof/sr_edsr_fin_s3_test.npz:1 oof/sr_edsr_fin_s4_test.npz:1
cd ..
for s in 3 4; do grep -hE "^F[123]:" experiments/oof/sr_edsr_s${s}_log.txt | grep -oE "^F[123]|U-Net [0-9.]+" | tr '\n' ' '; echo; done
bash experiments/colas/juez_37.sh j272_sr_edsr_5s.txt sr_edsr=oof/sr_edsr_5s.npz,oof/sr_edsr_5s.npz
PY=.venv/Scripts/python MAS="sr_edsr=oof/sr_edsr_5s.npz:oof/sr_edsr_fin_test.npz" MAS_F1="--f1 sr_edsr=oof/sr_edsr_5s.npz" \
  bash experiments/colas/armar_sexta.sh submissions/sub_41 > $G/armar_41.txt 2>&1
tail -2 $G/armar_41.txt
$P - <<'PY'
import pandas as pd, numpy as np, json
a = pd.read_csv("submissions/sub_37.csv"); b = pd.read_csv("submissions/sub_41.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == len(s) and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print("sub_41 SANIDAD", "OK" if ok else "FALLA", "| RMS de la diferencia con el #37:",
      {v: round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 4) for v in ["RH", "T", "U", "V"]})
j = json.load(open("submissions/sub_41_mezcla_global.json", encoding="utf-8"))["pesos"]
print("peso de sr_edsr:", {v: round(j[v].get("sr_edsr", 0), 3) for v in j})
PY
echo ARMAR41_TERMINADO
