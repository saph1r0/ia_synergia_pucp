# Nina Willay · aviso del fuego por quema agrícola

**Equipo SynergIA · Hackathon IA PUCP 2026**
Video pitch: **[POR COMPLETAR]** · Producto desplegado: **[POR COMPLETAR]** · Integrantes: **[POR COMPLETAR]**

Nina Willay avisa la tarde anterior qué distritos de **Carhuaz (Marcará)** y **Yungay** (Áncash) tendrán una tarde en la que una quema agrícola podría escaparse con facilidad. Prepara el aviso para que la municipalidad lo revise y lo apruebe, y lo puede enviar por Telegram. **Por defecto no envía mensajes a nadie**: el envío solo ocurre con un token de bot configurado y la orden `--enviar`.

El núcleo es el modelo de Kaggle: una U-Net que convierte el pronóstico global GFS (27 km) en humedad, temperatura y viento a 3 km, por hora, en el dominio de la Cordillera Blanca. Aquí corre el **miembro t3c** del ensamble #24 con sus 5 semillas (`models/f_t3c_s0..4.pt`). Ver [REPORTE_PRODUCTO.md](REPORTE_PRODUCTO.md) para cifras, límites y decisiones.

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
| `app/api.py` | Capa HTTP (FastAPI): aviso, generación en vivo, inicio de sesión del operador, aprobación e historial. Sirve la interfaz. |
| `app/almacen.py` | Guarda avisos en SQLite (por defecto) o en Supabase (con `SUPABASE_URL` y `SUPABASE_SERVICE_KEY`). |
| `app/canal_telegram.py` | Mensaje diario (F4): envía por Telegram el aviso ya aprobado, con enlace a Mi zona. Sin token solo lo muestra. |
| `front/` | Interfaz del pitch en React, servida en `/`: Ficha, Mi zona (`/mi-zona`, teléfono), Parte del día (`/parte`) y Mapa vivo (`/mapa`). Lee la misma API. |
| `prototipo/` | Las mismas cuatro vistas en HTML, servidas en `/v1/` (`index.html`, `agricultor.html`, `municipalidad.html`, `mapa.html`). |
| `output/diseno/v2/` | Maqueta IHC: `exploracion-ihc.html` (institucional) y `mi-zona.html`. La API la sirve en `/diseno/`. |
| `models/` | Pesos de las 5 semillas de t3c y el contexto congelado. |
| `supabase/migrations/` | Esquema para Supabase (Postgres). **Aún no aplicado.** |
| `tests/` | Pruebas de aceptación (`docs/producto/acceptance.md`). |
| `experiments/` | Entrenamiento y análisis del equipo (no lo necesita el producto). |
| `docs/` | Documentos del proyecto: plan, aceptación, análisis, registro del modelo y referencias. Índice en `docs/README.md`. |

## Ejecutar en local

Requisitos: Python 3.10 y unos 2 GB de disco (torch CPU). Desde la raíz del repositorio:

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1) Los avisos del 15 y el 29 de julio de 2024 ya vienen en app/salidas/. Para otro día (descarga el GFS de Open-Meteo, ~30 s):
python app/producto.py --fecha 2024-07-16

# 2) Compilar el front en React (Node 22). Sin este paso, / muestra la versión en HTML de prototipo/
cd front && npm ci && npm run build && cd ..

# 3) Levantar la API y la interfaz
python -m uvicorn app.api:app --port 8000
```

Abrir en el navegador:

- `http://127.0.0.1:8000/` · Ficha del producto (entrada del pitch).
- `http://127.0.0.1:8000/mi-zona` · Mi zona, vista del agricultor (teléfono).
- `http://127.0.0.1:8000/parte` · Parte del día, con el aviso y la aprobación.
- `http://127.0.0.1:8000/mapa` · Mapa vivo: GFS frente al modelo.
- `http://127.0.0.1:8000/v1/` · las mismas vistas en HTML (`prototipo/`). Las direcciones viejas (`/agricultor.html`, `/municipalidad.html`, `/mapa.html`, `/v2/…`) llevan a la vista nueva.
- `http://127.0.0.1:8000/diseno/exploracion-ihc.html` · maqueta IHC (vista institucional alternativa).

Verificar el núcleo y las pruebas:

```bash
python app/nucleo.py --verificar-congelado     # sin data/: reproduce las predicciones de la submission
python -m pytest tests/ -v -m "not lenta"      # pruebas rápidas
```

El núcleo verificado tiene diferencia máxima de 1.3·10⁻⁴ frente a las predicciones de entrenamiento (`experiments/logs/nucleo_verificar.txt`).

Mensaje por Telegram (opcional; requiere `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` en `.env`, ver `.env.example`):

```bash
python -m app.canal_telegram --fecha 2024-07-29            # muestra el mensaje del aviso aprobado; no envía
python -m app.canal_telegram --fecha 2024-07-29 --enviar   # lo envía (una sola vez por aviso)
```

## Límites que debes conocer

- **Los umbrales no están calibrados** (D2). El semáforo usa FFWI con cortes 20 y 40, tomados como ilustrativos. Con ellos hay señal elevada en 46.5 % de las lecturas de julio–agosto en Marcará (46 de 99; Carhuaz 45.5 %, Yungay 36.4 %; `experiments/logs/p5_senal_julio_agosto.txt`). Un aviso que sale casi todos los días pierde credibilidad; por eso la interfaz lo rotula como «umbrales por calibrar».
- **Solo el miembro t3c** del ensamble #24. El ensamble completo tiene 16 modelos y sus pesos no están en `models/`.
- **Julio–agosto no tiene WRF de referencia**: no se puede medir el acierto en esas fechas. La evidencia es de junio de 2024.
- **Fuera de temporada** (diciembre a abril): el modelo se entrenó con datos de febrero a junio, y el aviso lo indica.
- **Las zonas son aproximadas** (cajas de ±0.06°, ~13 km) y no son límites distritales. Las coordenadas están por verificar.
- **No da lluvia, ráfagas ni humedad del combustible.** La velocidad del viento se deriva de U y V.
- **Quechua y audio:** pendientes de validación con hablantes. No hay traducción generada.
- **Sin envío real todavía**: una aprobación queda registrada como `aprobado_simulado`. El canal de Telegram está listo, pero no ha enviado mensajes (falta el token).

## Datos y reentrenamiento

La data de la competencia **no está en el repositorio**. Solo la necesitas para reentrenar o para regenerar `models/t3c_contexto.npz`. Bájala de Kaggle (pestaña *Data*) a `data/`:

| Archivo | Contenido |
|---|---|
| `train.npz` | `X` (2935, 17, 13, 4) GFS · `Y` (2935, 70, 35, 4) WRF · `times` (18 feb a 30 jun 2024) |
| `test.npz` | `X` (792, 17, 13, 4) · `times` (2 jul a 4 ago 2024) |
| `static.npz` | `dem` (70, 35) y coordenadas de ambas grillas |

Convenciones: RH (%), T (K), U y V (m/s). GFS con fila 0 = norte; WRF y DEM con fila 0 = sur. Horas en UTC (Lima = UTC − 5). Para entrenar, instala también `requirements-entrenamiento.txt` y usa `experiments/`.

## Variables de entorno

Ninguna clave va en el código. Ver `.env.example`. Con Supabase: `SUPABASE_URL` y `SUPABASE_SERVICE_KEY` solo en el servidor.

## Estado

| Parte | Estado |
|---|---|
| Modelo t3c en local, sin `data/` | Hecho (puerta de equivalencia pasa) |
| Aviso de punta a punta desde GFS real | Hecho (`app/producto.py`) |
| Interfaz del pitch (`prototipo/`: Ficha, Mi zona, Parte del día, Mapa vivo) | Hecha y conectada a la API; verificada en 375, 390 y 1440 px y con teclado (`experiments/logs/front_pruebas_navegador.txt`, capturas en `experiments/figs/capturas_2026-12-07/`) |
| Lista de aceptación (`docs/producto/acceptance.md` §7) | 32 de 33 casos cumplen. Falta E1: prueba con personas (`docs/producto/prueba_con_personas.md`) |
| Canal de Telegram (F4) | Hecho y probado sin red (`experiments/logs/f4_telegram_prueba.txt`). **Falta el token** para la demo |
| Aprobación simulada y historial | Hechos en SQLite local |
| Supabase local | Migración aplicada, RLS activa, operador probado de punta a punta (`experiments/logs/p6_operador_supabase.txt`) |
| Supabase remoto | **Pendiente**: requiere `npx supabase login` y el *project ref* |
| Generar aviso en vivo (`POST /api/generar`) | Hecho en local; el candado evita dos descargas a la vez |
| Despliegue público | **Pendiente** (Hugging Face Spaces, requiere cuenta) |
| Quechua y audio | Pendientes de validación |
| Notebook reproducible de entrenamiento (`train/`) | Pendiente |
