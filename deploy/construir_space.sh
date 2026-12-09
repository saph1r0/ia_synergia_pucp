#!/usr/bin/env bash
# Arma una carpeta limpia para un Hugging Face Space (SDK Docker) con solo lo que usa el producto.
# Uso:  bash deploy/construir_space.sh [carpeta_destino]     (por defecto: ../nina-willay-space)
# No sube nada: solo prepara la carpeta. Subirla es un paso aparte que confirma el equipo.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:-$RAIZ/../nina-willay-space}"
rm -rf "$DEST" && mkdir -p "$DEST"
cd "$RAIZ"

# Código del producto y lo que el núcleo importa de experiments/
cp -r app "$DEST/"
rm -rf "$DEST/app/salidas" "$DEST/app/__pycache__"
mkdir -p "$DEST/app/salidas" && cp app/salidas/aviso_2024-07-15.json app/salidas/aviso_2024-07-29.json "$DEST/app/salidas/"
mkdir -p "$DEST/experiments"
cp experiments/datos.py experiments/m7_unet_residual.py experiments/fase2_validacion.py \
   "$DEST/experiments/"
# Pesos (5 semillas, ~72 MB) y contexto congelado (~0.01 MB)
mkdir -p "$DEST/models" && cp models/f_rht_s?.pt models/f_vesp_s?.pt models/t3c_contexto.npz "$DEST/models/"
# Interfaz: front del pitch en React (front/, en /), su versión en HTML (prototipo/, en /v1/) y la maqueta IHC (output/diseno/v2/)
# front/ va sin node_modules ni dist: la primera etapa del Dockerfile los instala y compila (npm ci && npm run build).
mkdir -p "$DEST/front" && tar -C front --exclude=./node_modules --exclude=./dist -cf - . | tar -C "$DEST/front" -xf -
cp -r prototipo "$DEST/"
cp -r output/diseno/v2 "$DEST/output_diseno_v2_tmp" && mkdir -p "$DEST/output/diseno" && mv "$DEST/output_diseno_v2_tmp" "$DEST/output/diseno/v2"
cp Dockerfile .dockerignore requirements.txt "$DEST/"

# El Dockerfile copia de experiments/, front/ y output/: se valida que existan todos sus orígenes
for f in datos.py m7_unet_residual.py; do test -f "$DEST/experiments/$f"; done
for f in package.json package-lock.json vite.config.js index.html; do test -f "$DEST/front/$f"; done
test -f "$DEST/prototipo/datos/semaforo.json"   # el front en React lo importa al compilar
if [ -d "$DEST/front/node_modules" ] || [ -d "$DEST/front/dist" ]; then echo "ERROR: front/ lleva node_modules o dist" >&2; exit 1; fi

# README de Space: encabezado YAML obligatorio y texto del producto
{
  printf -- "---\ntitle: Nina Willay\nemoji: 🔥\ncolorFrom: yellow\ncolorTo: red\nsdk: docker\napp_port: 7860\npinned: false\nlicense: mit\n---\n\n"
  cat README.md
} > "$DEST/README.md"

# Comprobación: ningún dato de entrenamiento ni secreto entra al Space
if find "$DEST" -name "*.npz" ! -name "t3c_contexto.npz" | grep -q .; then echo "ERROR: hay .npz de datos en el Space" >&2; exit 1; fi
if find "$DEST" -name ".env" | grep -q .; then echo "ERROR: hay un .env en el Space" >&2; exit 1; fi
echo "Space preparado en: $DEST"
du -sh "$DEST"
