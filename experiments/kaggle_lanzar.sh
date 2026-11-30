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
TMP=$(mktemp -d); SAL=$(mktemp -d); COD=$(mktemp -d)
# 1) código de la rama -> dataset privado synergia-codigo (el repo de GitHub es privado: el kernel no puede clonarlo)
git -C "$RAIZ" fetch -q origin "$RAMA" 2>/dev/null || true
REV=$(git -C "$RAIZ" rev-parse --short "origin/$RAMA" 2>/dev/null || git -C "$RAIZ" rev-parse --short HEAD)
git -C "$RAIZ" archive "$REV" experiments | tar -x -C "$COD" --include='experiments/*.py' --strip-components=1 2>/dev/null \
  || git -C "$RAIZ" archive "$REV" experiments | tar -x -C "$COD" --strip-components=1
find "$COD" -mindepth 1 ! -name '*.py' -exec rm -rf {} + 2>/dev/null || true
echo "$RAMA $REV" > "$COD/VERSION.txt"
echo '{"title": "synergia-codigo", "id": "'"$USUARIO"'/synergia-codigo", "licenses": [{"name": "other"}]}' > "$COD/dataset-metadata.json"
if kaggle datasets status "$USUARIO/synergia-codigo" >/dev/null 2>&1; then
  kaggle datasets version -p "$COD" -m "$RAMA $REV" -q >/dev/null
else
  kaggle datasets create -p "$COD" -q >/dev/null
fi
until kaggle datasets status "$USUARIO/synergia-codigo" 2>&1 | grep -qi ready; do sleep 10; done
echo "$(date +%T) código $RAMA $REV subido a $USUARIO/synergia-codigo"
sed -e "s|__TRABAJOS__|$TRAB|" -e "s|__RAMA__|$RAMA|" "$RAIZ/train/kaggle_trabajo.py" > "$TMP/trabajo.py"
cat > "$TMP/kernel-metadata.json" <<EOF
{"id": "$USUARIO/synergia-$ID", "title": "synergia-$ID", "code_file": "trabajo.py", "language": "python",
 "kernel_type": "script", "is_private": true, "enable_gpu": true, "enable_internet": true,
 "competition_sources": ["hackathon-ia-pucp-2026"], "dataset_sources": ["$USUARIO/synergia-codigo"], "kernel_sources": []}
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
