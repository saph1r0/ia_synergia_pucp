#!/bin/bash
# #32 = #31 con la validación de vesp (especialista de viento) de 10 semillas (it. 203): cambian los pesos de la mezcla;
#       el test de vesp ya tenía 10 semillas. Validación (b7, configuración tipo #24): +0.008384 vs +0.008265 del #31.
# Uso: PY=.venv/Scripts/python bash experiments/colas/armar_32.sh [salida]
cd "$(dirname "$0")/../.." || exit 1
export M_SUST="s#vesp=oof/f_vesp_uv5.npz#vesp=oof/f_vesp_uv10.npz#"
bash experiments/colas/armar_31.sh ${1:-submissions/sub_32}
