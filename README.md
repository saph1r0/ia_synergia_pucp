# Nina Willay · aviso del fuego por quema agrícola

**Equipo SynergIA · Hackathon IA PUCP 2026**
Integrantes: Angelo Josue Quispe Suarez · Mauricio Andres Cornejo Alvarez · Jesús Alberto Alfaro Buiza · Sophia Alejandra Esteba Feria

Video pitch: **[POR COMPLETAR: enlace]** · Producto: **se ejecuta en local**, con Docker o con Python ([Inicio rápido](#inicio-rápido)); no hay despliegue público · Reporte: [REPORTE_PRODUCTO.md](REPORTE_PRODUCTO.md)

Nina Willay avisa la tarde anterior qué distritos de **Carhuaz (Marcará)** y **Yungay** (Áncash) tendrán una tarde en la que una quema agrícola podría escaparse con facilidad. El servidor **calcula solo** el pronóstico al arrancar y cada día a las 5 p. m. de Lima, con el GFS real de Open-Meteo. Prepara el aviso para que la municipalidad lo revise y lo firme. Al firmar, el aviso **sale por Telegram** si hay un bot configurado, y queda listo para que la oficina lo mande **por WhatsApp o SMS desde su propio teléfono** con un toque. Sin token de bot no se envía ningún mensaje.

El núcleo es el modelo de Kaggle: una U-Net que convierte el pronóstico global GFS (27 km) en humedad, temperatura y viento a 3 km, por hora, en el dominio de la Cordillera Blanca. Aquí corre el **miembro t3c** del ensamble #24 con sus 5 semillas (`models/f_t3c_s0..4.pt`). Ver [REPORTE_PRODUCTO.md](REPORTE_PRODUCTO.md) para cifras, límites y decisiones.

## Inicio rápido

Para el pronóstico de mañana hace falta internet: el servidor lo descarga de Open-Meteo al arrancar. Sin internet, la app abre igual con los avisos de julio de 2024 que vienen en el repositorio. El clon pesa unos 300 MB, porque incluye los pesos del modelo.

```bash
git clone https://github.com/saph1r0/ia_synergia_pucp.git
cd ia_synergia_pucp
```

### Opción A · Docker (recomendada)

No depende de tu versión de Python ni de Node.

```bash
docker build -t nina-willay .
docker run --rm -p 8000:7860 nina-willay
```

Abre `http://127.0.0.1:8000`. La primera construcción tarda unos minutos, porque descarga torch para CPU y compila el front.

### Opción B · Python 3.10 y Node 22

Las versiones fijadas en `requirements.txt` (torch 2.2.0, numpy 1.26) **no se instalan en Python 3.13 o posterior**. Si tu sistema trae otro Python, crea el entorno con [uv](https://docs.astral.sh/uv/): `uv venv --python 3.10 .venv`.

```bash
python3.10 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install torch==2.2.0 --index-url https://download.pytorch.org/whl/cpu   # torch solo para CPU (evita bajar CUDA)
pip install -r requirements.txt
cd front && npm ci && npm run build && cd ..                # sin este paso, / muestra la versión en HTML
python -m uvicorn app.api:app --port 8000
```

Abre `http://127.0.0.1:8000`.

### Qué probar en tres minutos

1. **Ficha** (`/`): el problema, la evidencia (el pronóstico global frente al modelo) y el producto.
2. **Parte del día** (`/parte`), la vista de la municipalidad: elige un día, revisa el texto propuesto y pulsa «Firmar y enviar». Sin token de Telegram no sale ningún mensaje; el parte queda firmado en el registro y listo para WhatsApp o SMS. Si escribes «puedes quemar» en el texto, el servidor no deja firmar.
3. **Mi zona** (`/mi-zona`), la vista del agricultor en el teléfono (mejor con la vista de dispositivo del navegador, a 375 px): las horas de peligro, qué hacer en lugar de quemar y por qué.
4. **Mapa vivo** (`/mapa`): arrastra la cortina para comparar el pronóstico global (27 km) con el modelo (3 km), el mismo día y hora.

Para ver el día de la demo: `/parte?fecha=2024-07-29` y `/mi-zona?zona=Marcar%C3%A1&fecha=2024-07-29`.

## Qué hay en este repositorio

| Ruta | Qué es |
|---|---|
| `app/nucleo.py` | Inferencia del modelo. `predecir_t3c_congelado()` corre sin la carpeta `data/`. |
| `app/congelar_contexto.py` | Genera `models/t3c_contexto.npz` (medias, desviaciones y límites del train; 0.01 MB). Se corre una vez, con `data/`. |
| `app/producto.py` | GFS → modelo → nivel por zona → aviso del día. |
| `app/semaforo.py` | Índice FFWI, cortes de nivel (D2) y zonas piloto. Única fuente; los experimentos la importan de aquí. |
| `app/reglas.py` | Reglas A2 (solo distritos con señal) y A3 (sin «puedes quemar»). Única fuente para API, producto y pruebas. |
| `app/avisos.py` | Servicio de avisos sin HTTP: cargar, resumir y aprobar. La API solo traduce errores a códigos. |
| `app/gfs_forecast.py` | Descarga el GFS de Open-Meteo (solo entrada, nunca para entrenar). |
| `app/api.py` | Capa HTTP (FastAPI): aviso, generación en vivo, cálculo automático (al arrancar y cada tarde), inicio de sesión del operador, firma, envío por Telegram, textos de WhatsApp y SMS, e historial. Sirve la interfaz. |
| `app/almacen.py` | Guarda avisos en SQLite (por defecto) o en Supabase (con `SUPABASE_URL` y `SUPABASE_SERVICE_KEY`). |
| `app/canal_telegram.py` | Mensaje diario (F4): envía por Telegram el aviso ya firmado, con enlace a Mi zona. Sin token solo lo muestra. |
| `app/canal_manual.py` | WhatsApp y SMS: arma los textos del aviso firmado (revalida A2 y A3) y anota lo que la persona confirma que envió desde su teléfono. |
| `front/` | Interfaz del pitch en React, servida en `/`: Ficha, Mi zona (`/mi-zona`, teléfono), Parte del día (`/parte`) y Mapa vivo (`/mapa`). Lee la misma API. |
| `prototipo/` | Las mismas cuatro vistas en HTML, servidas en `/v1/` (`index.html`, `agricultor.html`, `municipalidad.html`, `mapa.html`). |
| `output/diseno/v2/` | Maqueta IHC: `exploracion-ihc.html` (institucional) y `mi-zona.html`. La API la sirve en `/diseno/`. |
| `models/` | Pesos de las 5 semillas de t3c y el contexto congelado. |
| `supabase/migrations/` | Esquema opcional para Supabase (Postgres), probado en Supabase local. Sin Supabase, la app usa SQLite. |
| `tests/` | Pruebas de aceptación (`docs/producto/acceptance.md`). |
| `experiments/` | Entrenamiento y análisis del equipo (no lo necesita el producto). |
| `docs/` | Documentos del proyecto: plan, aceptación, análisis, registro del modelo y referencias. Índice en `docs/README.md`. |

## Ejecutar en local: detalles

Requisitos de la opción B: Python 3.10, Node 22 y unos 2 GB de disco (torch CPU). Los avisos de julio de 2024 ya vienen en `app/salidas/`. Para generar otro día pasado (descarga el GFS de Open-Meteo):

```bash
python app/producto.py --fecha 2024-07-16
```

**El pronóstico de mañana se calcula solo.** Al arrancar, si no hay un pronóstico en vivo de menos de 6 h, el servidor descarga el GFS de Open-Meteo y corre el modelo en segundo plano (necesita internet; en la prueba del 8-dic tardó 2.9 s la descarga y 0.9 s el modelo, `experiments/logs/auto_whatsapp_sms_prueba.txt`). Después lo repite cada día a las 17:00 de Lima, una hora antes del parte de las 18:00. Mi zona y el Parte del día abren en el pronóstico más nuevo, sin apretar ningún botón. `GET /api/salud` dice si está calculando y cuándo toca el próximo. Para apagarlo: `NINA_AUTO=0`.

Abrir en el navegador:

- `http://127.0.0.1:8000/` · Ficha del producto (entrada del pitch).
- `http://127.0.0.1:8000/mi-zona` · Mi zona, vista del agricultor (teléfono).
- `http://127.0.0.1:8000/parte` · Parte del día, con el aviso y la aprobación.
- `http://127.0.0.1:8000/mapa` · Mapa vivo: GFS frente al modelo.
- `http://127.0.0.1:8000/v1/` · las mismas vistas en HTML (`prototipo/`). Las direcciones viejas (`/agricultor.html`, `/municipalidad.html`, `/mapa.html`, `/v2/…`) llevan a la vista nueva.
- `http://127.0.0.1:8000/diseno/exploracion-ihc.html` · maqueta IHC (vista institucional alternativa).

Verificar el núcleo y las pruebas:

```bash
python -m pytest tests/ -v -m "not lenta"      # pruebas rápidas: 28 pasan desde un clon limpio
```

El núcleo del producto corre sin la carpeta `data/`: usa el contexto congelado `models/t3c_contexto.npz`. Su equivalencia con las predicciones de la submission se comprobó con `python app/nucleo.py --verificar-congelado`: la diferencia máxima es 1.3·10⁻⁴ en las 5 semillas (`experiments/logs/nucleo_verificar_congelado_refactor.txt`). Para repetir esa comprobación hacen falta `data/test.npz` de Kaggle y las predicciones de referencia `experiments/oof/f_t3c_s*.npz`, que no están en el repositorio.

### Canales del aviso

| Canal | Cómo sale | Costo |
|---|---|---|
| **Telegram** | Solo, al firmar en el Parte del día. Una vez por aviso; revalida las reglas A2 y A3 antes de enviar | Gratis |
| **WhatsApp** | La app redacta y la oficina envía: «Abrir en WhatsApp» abre WhatsApp (teléfono o WhatsApp Web) con el aviso y los enlaces a Mi zona ya escritos; la persona elige el grupo y pulsa «Enviar». Usa los enlaces `wa.me`, una función oficial de WhatsApp | Gratis |
| **SMS** | Igual: en el teléfono, «Abrir en Mensajes» con el texto corto ya escrito (160 caracteres = 1 SMS); en la laptop, «Copiar el SMS» | El SMS del plan del teléfono |
| App y perifoneo | Simulados | — |

El servidor no ve los envíos por WhatsApp o SMS: solo los anota como enviados cuando la persona pulsa «Ya lo envié» (`app/salidas/envios_manuales.jsonl`). El envío automático por WhatsApp (Cloud API de Meta, con plantillas) y por SMS cobra por mensaje; ese costo lo pagaría la municipalidad a escala (`docs/producto/plan_integracion_react.md` §2 y §5).

Configurar Telegram: crea un bot con @BotFather (`/newbot`), agrégalo a un grupo, escribe `/start@<usuario_del_bot>` en el grupo y copia el `chat.id` que aparece en `https://api.telegram.org/bot<token>/getUpdates`. Pon `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` en `.env` (ver `.env.example`) y reinicia el servidor. Desde la terminal:

```bash
python -m app.canal_telegram --fecha 2024-07-29            # muestra el mensaje del aviso firmado; no envía
python -m app.canal_telegram --fecha 2024-07-29 --enviar   # lo envía (una sola vez por aviso)
```

Los enlaces a Mi zona usan `NINA_ENLACE`. Sin ella apuntan a la dirección del servidor, así que desde `127.0.0.1` solo abren en la misma computadora.

## Límites que debes conocer

- **Los umbrales no están calibrados** (D2). El semáforo usa FFWI con cortes 20 y 40, tomados como ilustrativos. Con ellos hay señal elevada en 46.5 % de las lecturas de julio–agosto en Marcará (46 de 99; Carhuaz 45.5 %, Yungay 36.4 %; `experiments/logs/p5_senal_julio_agosto.txt`). Un aviso que sale casi todos los días pierde credibilidad; por eso la interfaz lo rotula como «umbrales por calibrar».
- **Solo el miembro t3c** del ensamble #24. El ensamble completo tiene 16 modelos y sus pesos no están en `models/`.
- **Julio–agosto no tiene WRF de referencia**: no se puede medir el acierto en esas fechas. La evidencia es de junio de 2024.
- **Fuera de temporada** (diciembre a abril): el modelo se entrenó con datos de febrero a junio, y el aviso lo indica.
- **Las zonas son aproximadas** (cajas de ±0.06°, ~13 km) y no son límites distritales. Las coordenadas están por verificar.
- **No da lluvia, ráfagas ni humedad del combustible.** La velocidad del viento se deriva de U y V.
- **Quechua:** el mecanismo está listo, pero sin frases. En Mi zona, el botón «Quechua» está al lado de «Escuchar el aviso» y agrega el aviso en quechua **debajo** del castellano, que sigue siendo el principal. Las frases fijas viven en `app/plantillas/runasimi.json`, y un hablante de quechua de Áncash las llena desde el Parte del día con «Reglas del quechua». Mientras falte una frase o el nombre de quien validó, la app dice «pronto». No hay traducción automática. El audio en quechua espera las grabaciones del hablante.
- **Envíos:** Telegram envía de verdad (probado el 8-dic con el bot de la demo). WhatsApp y SMS los envía la persona desde su teléfono; la app no los manda sola. La app y el perifoneo siguen simulados. En la base, la firma sigue con el estado `aprobado_simulado`.

## Datos y reentrenamiento

La data de la competencia **no está en el repositorio**. Solo la necesitas para reentrenar o para regenerar `models/t3c_contexto.npz`. Bájala de Kaggle (pestaña *Data*) a `data/`:

| Archivo | Contenido |
|---|---|
| `train.npz` | `X` (2935, 17, 13, 4) GFS · `Y` (2935, 70, 35, 4) WRF · `times` (18 feb a 30 jun 2024) |
| `test.npz` | `X` (792, 17, 13, 4) · `times` (2 jul a 4 ago 2024) |
| `static.npz` | `dem` (70, 35) y coordenadas de ambas grillas |

Convenciones: RH (%), T (K), U y V (m/s). GFS con fila 0 = norte; WRF y DEM con fila 0 = sur. Horas en UTC (Lima = UTC − 5). Para entrenar, instala también `requirements-entrenamiento.txt` y usa `experiments/`.

## Variables de entorno

Ninguna clave va en el código; todo va en `.env` (no se sube) o en los secretos del servidor. Ver `.env.example`:

| Variable | Para qué |
|---|---|
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Envío real por Telegram |
| `NINA_ENLACE` | Dirección pública de la app para los enlaces a Mi zona |
| `NINA_AUTO`, `NINA_AUTO_HORA` | Cálculo automático (por defecto activo, a las 17 h de Lima) |
| `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` | Opcional: Supabase en lugar de SQLite, solo en el servidor |

## Estado

| Parte | Estado |
|---|---|
| Modelo t3c en local, sin `data/` | Hecho (puerta de equivalencia pasa) |
| Instrucciones de este README desde un clon limpio | Probadas el 8-dic con Docker y con Python 3.10: todas las vistas responden y las pruebas pasan (`experiments/logs/entrega_clon_limpio.txt`) |
| Aviso de punta a punta desde GFS real | Hecho (`app/producto.py`) |
| Interfaz del pitch en React (`front/`: Ficha, Mi zona, Parte del día, Mapa vivo) | Hecha y conectada a la API: recarga de avisos, cálculo con GFS real, firma completa en el servidor (`experiments/logs/integracion_back_react.txt`) |
| Mapas fieles a la salida del modelo | 0 de 80 850 cuadros distintos al regenerarlos (`experiments/logs/fidelidad_mapas.txt`) |
| Versión en HTML (`prototipo/`, en `/v1/`) | Verificada en 375, 390 y 1440 px y con teclado (`experiments/logs/front_pruebas_navegador.txt`) |
| Lista de aceptación (`docs/producto/acceptance.md` §7) | 32 de 33 casos cumplen. Falta E1: prueba con personas (`docs/producto/prueba_con_personas.md`) |
| Canal de Telegram (F4) | Hecho y **enviando de verdad** con el bot de la demo (8-dic, `experiments/logs/auto_whatsapp_sms_prueba.txt`) |
| WhatsApp y SMS | La app redacta y la persona envía desde su teléfono; «Ya lo envié» queda en el historial (mismo log) |
| Cálculo automático del pronóstico | Al arrancar y cada día a las 17:00 de Lima (mismo log) |
| Aprobación simulada y historial | Hechos en SQLite local |
| Supabase local | Migración aplicada, RLS activa, operador probado de punta a punta (`experiments/logs/p6_operador_supabase.txt`) |
| Supabase remoto | **Pendiente**: requiere `npx supabase login` y el *project ref* |
| Generar aviso en vivo (`POST /api/generar`) | Hecho en local; el candado evita dos descargas a la vez (también con el cálculo automático) |
| Despliegue público | **No se hace** (8-dic): Hugging Face exige PRO para Spaces con Docker (respuesta 402 al crearlo). El producto se entrega para ejecutarse en local o con Docker (`experiments/logs/docker_imagen_prueba.txt`); `deploy/construir_space.sh` queda listo por si el equipo contrata un host |
| Quechua | Mecanismo listo (plantillas, botón en Mi zona, enlace `&idioma=qu`, «Reglas del quechua» en el Parte). **Faltan las frases del hablante** y los audios |
| Notebook reproducible de entrenamiento | `train/submission_notebook.ipynb`: entrena con solo la data oficial y genera `submission.csv`. **[POR COMPLETAR: actualizarlo a la submission final de Kaggle]** |
