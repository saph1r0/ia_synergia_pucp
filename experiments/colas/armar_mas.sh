#!/bin/bash
# Sexta tanda (desde la it. 287): versión general de armar_42.sh. Espera las semillas 3–4 y los finales s0–4 del miembro N,
# los une, corre el juez con 5 semillas (JUEZ) y arma SUB = configuración vigente + N (no lo envía).
# Uso: N=sr_le330 SUB=sub_43 PREV=sub_42 JUEZ=juez_42.sh \
#      BASE_MAS="sr_edsr=oof/sr_edsr_5s.npz:oof/sr_edsr_fin_test.npz sr_edsr30=oof/sr_edsr30_5s.npz:oof/sr_edsr30_fin_test.npz" \
#      BASE_F1="--f1 sr_edsr=oof/sr_edsr_5s.npz --f1 sr_edsr30=oof/sr_edsr30_5s.npz" bash experiments/colas/armar_mas.sh
cd "$(dirname "$0")/../.." || exit 1
P=$(pwd)/.venv/Scripts/python.exe; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8; G=experiments/logs
: "${N:?}" "${SUB:?}" "${PREV:?}" "${JUEZ:?}"
for n in ${N}_s3 ${N}_s4 ${N}_fin_s0 ${N}_fin_s1 ${N}_fin_s2 ${N}_fin_s3 ${N}_fin_s4; do
  until grep -q "COLA_[A-Z]*_${n}_TERMINADA" $G/trabajador_*.txt 2>/dev/null; do sleep 20; done; done
bash experiments/colas/traer.sh ${N}_s3 ${N}_s4
for s in 0 1 2 3 4; do m=$(grep -l "COLA_[A-Z]*_${N}_fin_s${s}_TERMINADA" $G/trabajador_*.txt | head -1)
  case "$m" in *_l1.txt) R=mauri-hp:Proyectos/repos/ia_synergia_pucp ;; *_l2.txt) R=lap-don:Documents/baba/ia_synergia_pucp ;;
    *_l3.txt) R=maurice-hp:Documentos/Hackathons/ia_synergia_pucp ;; *) R="" ;; esac
  [ -n "$R" ] && scp -q $R/experiments/oof/${N}_fin_s${s}_test.npz $R/experiments/oof/${N}_fin_s${s}_log.txt experiments/oof/
  [ -f experiments/oof/${N}_fin_s${s}_test.npz ] || echo "FALTA ${N}_fin_s${s}_test.npz"; done
cd experiments
$P unir_semillas.py oof/${N}_3s.npz oof/${N}_s3.npz oof/${N}_4s.npz > /dev/null
$P unir_semillas.py oof/${N}_4s.npz oof/${N}_s4.npz oof/${N}_5s.npz
$P unir_finales.py oof/${N}_fin_test.npz $(for s in 0 1 2 3 4; do echo -n "oof/${N}_fin_s${s}_test.npz:1 "; done)
cd ..
for s in 3 4; do grep -hE "^F[123]:" experiments/oof/${N}_s${s}_log.txt | grep -oE "^F[123]|U-Net [0-9.]+" | tr '\n' ' '; echo; done
bash experiments/colas/$JUEZ j_${N}_5s.txt $N=oof/${N}_5s.npz,oof/${N}_5s.npz
PY=.venv/Scripts/python MAS="${BASE_MAS} $N=oof/${N}_5s.npz:oof/${N}_fin_test.npz" MAS_F1="${BASE_F1} --f1 $N=oof/${N}_5s.npz" \
  bash experiments/colas/armar_sexta.sh submissions/$SUB > $G/armar_${SUB}.txt 2>&1
tail -2 $G/armar_${SUB}.txt
$P - "$SUB" "$PREV" "$N" <<'PY'
import sys, json, numpy as np, pandas as pd
sub, prev, n = sys.argv[1:4]
a = pd.read_csv(f"submissions/{prev}.csv"); b = pd.read_csv(f"submissions/{sub}.csv"); s = pd.read_csv("data/sample_submission.csv")
ok = len(b) == len(s) and (b.id.values == s.id.values).all() and not b.isna().any().any() and b.RH.between(0, 100).all()
print(f"{sub} SANIDAD", "OK" if ok else "FALLA", "| filas", len(b), f"| RMS de la diferencia con {prev}:",
      {v: round(float(np.sqrt(((a[v] - b[v]) ** 2).mean())), 4) for v in ["RH", "T", "U", "V"]})
j = json.load(open(f"submissions/{sub}_mezcla_global.json", encoding="utf-8"))["pesos"]
print(f"peso de {n}:", {v: round(j[v].get(n, 0), 3) for v in j})
PY
echo "ARMAR_${SUB}_TERMINADO"
