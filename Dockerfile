# Nina Willay · imagen para el host (Hugging Face Spaces con SDK Docker, puerto 7860).
# Probada en local el 7-dic-2026 (Linux, CPU): ambos fronts, la API y un aviso generado con GFS real (experiments/logs/docker_imagen_prueba.txt).
# 8-dic: React en /, prototipo/ en /v1/, cálculo automático, WhatsApp/SMS y quechua; probado en Docker en la laptop de Angelo (experiments/logs/docker_imagen_prueba.txt).
# Etapa 1: compila el front en React (front/ → front/dist), servido en / desde el 8-dic. Usa los mismos datos que prototipo/.
FROM node:22-slim AS front
WORKDIR /src
COPY front/package.json front/package-lock.json front/
RUN cd front && npm ci --no-audit --no-fund
COPY front/ front/
COPY prototipo/datos/ prototipo/datos/
RUN cd front && npm run build

# Etapa 2: la imagen que corre (Python + modelo + API)
FROM python:3.10-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
# torch de CPU (la imagen con CUDA pesa varios GB; el host gratuito no tiene GPU)
RUN pip install --index-url https://download.pytorch.org/whl/cpu --no-deps torch==2.2.0 \
 && pip install filelock typing-extensions sympy networkx jinja2 fsspec
COPY requirements.txt .
RUN grep -v -E "^torch|^playwright|^pytest" requirements.txt > req-runtime.txt && pip install -r req-runtime.txt
COPY app/ app/
COPY experiments/datos.py experiments/m7_unet_residual.py experiments/fase2_validacion.py experiments/
COPY models/f_rht_s0.pt models/f_rht_s1.pt models/f_rht_s2.pt models/f_rht_s3.pt models/f_rht_s4.pt \
     models/f_vesp_s0.pt models/f_vesp_s1.pt models/f_vesp_s2.pt models/f_vesp_s3.pt models/f_vesp_s4.pt models/t3c_contexto.npz models/
COPY app/salidas/aviso_2024-07-15.json app/salidas/aviso_2024-07-29.json app/salidas/
# Versión en HTML (prototipo/) en /v1/ y maqueta IHC en /diseno/ (app/api.py)
COPY prototipo/ prototipo/
COPY output/diseno/v2/ output/diseno/v2/
# Front del pitch en React, en / (solo el resultado compilado; ni Node ni node_modules llegan a esta imagen)
COPY --from=front /src/front/dist/ front/dist/
# Hugging Face ejecuta el contenedor con un usuario sin privilegios: la BD local y los avisos necesitan escritura
RUN mkdir -p app/salidas && chmod -R 777 app/salidas
# Puerto interno: 7860 por defecto (Hugging Face). En local, `-e PORT=8000 -p 8000:8000` hace que el enlace del log sea el correcto
ENV PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "exec python -m uvicorn app.api:app --host 0.0.0.0 --port ${PORT}"]
