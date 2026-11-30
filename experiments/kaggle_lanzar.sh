#!/bin/bash
# Lanza un kernel de GPU en Kaggle desde la terminal, espera y descarga la salida (sin navegador).
# Uso:  experiments/kaggle_lanzar.sh <id-corto> <trabajo1,trabajo2,...> [rama]
#   ej: experiments/kaggle_lanzar.sh crib-a k_base,k_pglob feat/soph3
# Requisitos: `kaggle` configurado; la cuenta con el teléfono verificado (si no, Kaggle no da GPU ni internet).
# La salida (npz + logs) queda en experiments/oof/ ; el log del kernel en experiments/oof/kaggle_<id>.log
set -euo pipefail
ID=$1; TRAB=$2; RAMA=${3:-feat/soph3}
AQUI=$(cd "$(dirname "$0")" && pwd); RAIZ=$(dirname "$AQUI")
USUARIO=$(kaggle config view 2>/dev/null | awk -F': ' '/username/ {print $2}')
USUARIO=${USUARIO:-sophiaesteba}
TMP=$(mktemp -d); SAL=$(mktemp -d)
sed -e "s|__TRABAJOS__|$TRAB|" -e "s|__RAMA__|$RAMA|" "$RAIZ/train/kaggle_trabajo.py" > "$TMP/trabajo.py"
cat > "$TMP/kernel-metadata.json" <<EOF
{"id": "$USUARIO/synergia-$ID", "title": "synergia-$ID", "code_file": "trabajo.py", "language": "python",
 "kernel_type": "script", "is_private": true, "enable_gpu": true, "enable_internet": true,
 "competition_sources": ["hackathon-ia-pucp-2026"], "dataset_sources": [], "kernel_sources": []}
EOF
kaggle kernels push -p "$TMP"
echo "$(date +%T) lanzado $USUARIO/synergia-$ID ($TRAB, rama $RAMA)"
until s=$(kaggle kernels status "$USUARIO/synergia-$ID" 2>&1); echo "$s" | grep -qiE "COMPLETE|ERROR|CANCEL"; do sleep 60; done
echo "$(date +%T) $s"
kaggle kernels output "$USUARIO/synergia-$ID" -p "$SAL" >/dev/null
cp "$SAL"/*.npz "$SAL"/*_log.txt "$RAIZ/experiments/oof/" 2>/dev/null || true
mkdir -p "$RAIZ/models"; cp "$SAL"/*.pt "$RAIZ/models/" 2>/dev/null || true
cp "$SAL"/*.log "$RAIZ/experiments/oof/kaggle_$ID.log" 2>/dev/null || true
python3 - "$RAIZ/experiments/oof/kaggle_$ID.log" <<'EOF' || true
import json, sys
try:
    t = "".join(e.get("data", "") for e in json.load(open(sys.argv[1])))
except Exception:
    t = open(sys.argv[1]).read()
print("\n".join(l for l in t.splitlines() if l.startswith(("s0:", "s1:", "s2:", "s3:", "s4:", "==", "Tesla", "name", "NVIDIA", "Traceback", "FIN")) or "Error" in l)[-3000:])
EOF
ls -1 "$SAL"
