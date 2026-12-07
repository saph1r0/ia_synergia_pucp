# CONTEXTO DEL PROYECTO · Equipo SynergIA · Hackathon IA PUCP 2026

> **Para la IA que lea esto:** este documento resume todo lo que el equipo sabe hasta el **domingo 29 de noviembre de 2026, 03:43** (submission #5). El detalle experimental más reciente está siempre en `docs/modelo/registor.md`, y las mejoras pendientes del modelo en `docs/modelo/mejoras_bibliografia.md`. Úsalo como contexto base antes de responder. Las reglas de la sección 3 son **obligatorias**: si una sugerencia las rompe, el equipo queda descalificado. Si algo aquí contradice a las bases oficiales, **prevalecen las bases**. Los números de las secciones 7 y 8 son resultados reales medidos por el equipo; no los reemplaces por estimaciones.

---

## Índice
1. [Equipo y cuentas](#1-equipo-y-cuentas)
2. [El evento](#2-el-evento)
3. [Reglas obligatorias](#3-reglas-obligatorias-bases-v13)
4. [La competencia en Kaggle](#4-la-competencia-en-kaggle)
5. [La data](#5-la-data)
6. [Repositorios de GitHub](#6-repositorios-de-github)
7. [Avances: hallazgos sobre la data](#7-avances-hallazgos-sobre-la-data)
8. [Avances: modelos y submissions](#8-avances-modelos-y-submissions)
9. [Decisiones de método ya tomadas](#9-decisiones-de-método-ya-tomadas)
10. [Plan de trabajo vigente](#10-plan-de-trabajo-vigente)
11. [Producto (fase siguiente)](#11-producto-fase-siguiente)
12. [Papers de referencia](#12-papers-de-referencia)
13. [Pendientes y dudas abiertas](#13-pendientes-y-dudas-abiertas)
14. [Glosario](#14-glosario)

---

## 1. Equipo y cuentas

| Integrante | Rol | GitHub | Kaggle | Entorno |
|---|---|---|---|---|
| Sophia | Modelado (tabulares: ridge, LightGBM) | `saph1r0` (dueña del repo) | `saph1r0` (líder del equipo en Kaggle) | Mac M4 (PyTorch con backend MPS) |
| Angelo | Modelado (red neuronal: U-Net, ensamble) | `Angel-Cs2004` | `angeloquispesuarez` | Arch Linux, Python 3.14 en venv; Kaggle T4 para entrenar |
| Mauricio | Datos (eje tiempo) | `CoralMau` | `CoralMau` | Windows 11 |
| Jesús | Datos (eje espacio) | — | — | — |

- **Nombre del equipo:** `SynergIA` (Kaggle y formulario deben coincidir exactamente).
- Todos están inscritos individualmente en Luma ("¡Estás dentro!").
- Angelo ya está unido a la competencia en Kaggle y aceptó la invitación al equipo SynergIA.

---

## 2. El evento

- **Organizan:** Developer Student Club PUCP (DSC PUCP) y Grupo de Inteligencia Artificial PUCP (IA-PUCP). Organizador: Daniel Malca (daniel.malca@pucp.edu.pe). Contacto: dsc.pucp@gmail.com.
- **Inscripción:** <https://luma.com/rdg0awcq>
- **Kaggle:** <https://www.kaggle.com/competitions/hackathon-ia-pucp-2026> (privada, solo por invitación).
- **Formato:** equipos de 2 a 4. Gratis. Estudiantes de pregrado o posgrado de cualquier universidad, o egresados 2026-1.

### El reto en una frase
> Entrenar una IA que convierta el pronóstico global del clima **GFS (~27 km)** en mapas de alta resolución **(3 km)** de humedad, temperatura y viento para la **Cordillera Blanca (Áncash)**, imitando lo que calcularía el modelo físico regional **WRF**, y llevar ese modelo a un **producto** útil para un usuario concreto.

### Por qué importa
- En los Andes puede haber más de 20 °C de diferencia, a la misma hora, entre un valle y un nevado.
- **GFS**: gratis, se actualiza cada 6 h, pero da un solo número por celda de 27 km.
- **WRF**: ve el relieve real a 3 km, pero tarda horas de cómputo y requiere especialistas.
- Pregunta del reto: *¿puede una IA dar el detalle de 3 km en una fracción de segundo?*
- Usuarios ejemplo: agricultores (heladas), andinistas y guías (viento y frío en ruta), municipalidades (eventos extremos por distrito), turismo.

### Dos componentes, un mismo modelo
1. **Modelo:** se entrena con la data oficial y compite en el leaderboard de Kaggle.
2. **Producto:** una app que usa **ese mismo modelo** ya entrenado, recibe el GFS **actual** de Open-Meteo y entrega algo útil a un usuario concreto.

### Fechas (hora de Lima)

| Fecha | Hito |
|---|---|
| Lun 23 nov, 19:00 | Kickoff virtual (grabado) |
| 24 nov – 8 dic | Mentorías opcionales (citas de 20–30 min, reservar con 6 h de anticipación) |
| **Lun 7 dic, 23:59** | Cierre de inscripciones y del **formulario de registro de equipos** |
| **Mar 8 dic, 23:59** | Cierre de Kaggle y del **formulario de entregables** |
| Jue 10 dic | Anuncio de finalistas (6 a 8 equipos) por correo |
| **Sáb 12 dic, 14:00–17:00** | Final presencial, auditorio de FACI (PUCP). Basta con que asista un integrante. |

### Inscripción en dos pasos
1. Cada integrante se inscribe en Luma.
2. **El líder registra al equipo** en el formulario de registro de equipos: <https://forms.gle/Km8GFezhHfAJZvpEA>. Después llega el correo de confirmación con el grupo oficial de WhatsApp, el repositorio oficial y la invitación a Kaggle. **Los equipos son fijos** una vez registrados.

### Premios
- 1.º puesto: pase directo al Summer Camp en IA de IA-PUCP y certificado.
- Finalistas: certificado de reconocimiento.
- Equipos que completen los 4 entregables: certificado de participación.

### Mentores
José Luis Corcuera (modelado, ML, IA explicable), Ney Flores (estrategia y métricas), Laura Rodríguez (prototipado y propuesta de valor), Héctor Vásquez (full stack y despliegue), Juan Carrasco (del modelo al MVP), Martín Grandez (producto y gestión con IA), Brenda Hidalgo (pitch y modelo de negocio). Las dudas sobre data o reglas van al grupo de participantes, no a los mentores.

---

## 3. Reglas obligatorias (bases v1.3)

### Uso de datos (incumplir = descalificación)
- **Para entrenar y para la submission de Kaggle solo se usa la data oficial de la competencia.** Prohibido cualquier otro dataset. La submission debe poder reproducirse solo con esa data.
- **En el producto**, el núcleo es **el mismo modelo** de Kaggle, alimentado con el GFS de la **API de Open-Meteo** (`app/gfs_forecast.py`). Ese GFS es **entrada** del modelo, **no** data para reentrenarlo.
- Alrededor del núcleo se puede integrar cualquier dato, API, LLM, traducción (p. ej. quechua), alertas, mapas, etc.
- No vale un producto sin el modelo, ni un modelo decorativo. Una interfaz que solo muestra la salida sobre datos de test **no es producto**.

### Otras reglas
- Se permite cualquier modelo de IA público y cualquier herramienta asistida por IA.
- **Prohibido compartir código o predicciones entre equipos.**
- El nombre del equipo en Kaggle debe ser **idéntico** al del formulario; si no, sus submissions no cuentan.
- La organización puede pedir a los finalistas que reproduzcan su resultado desde el repo.
- No hace falta GPU de pago (Colab o notebooks de Kaggle bastan). El producto puede correr en local.

### Entregables (los 4 obligatorios, hasta el mar 8 dic, 23:59)

| | Entregable | Detalle |
|---|---|---|
| **A** | Kaggle | Las **2 submissions finales** marcadas en la pestaña *Submissions*. |
| **B** | Repositorio | GitHub **público**, creado desde la plantilla oficial, con el notebook reproducible, los pesos y el reporte. |
| **C** | Producto | Link a la app desplegada **o** README para correrla en local en pocos pasos. Debe funcionar con datos actuales. |
| **D** | Video pitch | Máximo **5 minutos**, menos diapositivas y más demo. |

**Filtro previo a la preselección:** 4 entregables a tiempo · score privado > 0 · el producto usa el modelo · repo y video accesibles.

### Rúbrica de preselección (100 puntos)

| Puntos | Criterio |
|---|---|
| **35** | Modelo en Kaggle: proporcional al score privado frente al mejor equipo |
| **20** | Valor para el usuario: un usuario concreto y una decisión real |
| **15** | Uso del modelo y funcionamiento de punta a punta |
| **10** | Originalidad de la idea |
| **10** | Reproducibilidad |
| **10** | Video pitch |

La final (12 dic) tiene su propia rúbrica, que se comunica solo a los finalistas.

---

## 4. La competencia en Kaggle

### Métrica: skill score contra la climatología

$$\text{score} = 1 - \frac{1}{4}\left(\frac{RMSE_{RH}}{25.360} + \frac{RMSE_T}{2.0652} + \frac{RMSE_U}{2.6776} + \frac{RMSE_V}{2.0876}\right)$$

- RMSE de cada variable sobre **todos los píxeles y horas evaluadas**, dividido entre el RMSE de la climatología (las constantes).
- **0** = igual que la climatología (predecir el promedio histórico de cada píxel a cada hora del día). **1** = perfecto. Negativo = peor que la climatología. Mayor es mejor.
- Las 4 variables pesan igual. Peso efectivo de una unidad de error (1/c<sub>v</sub>): **1 K de T = 0.48**, **1 m/s de V = 0.48**, **1 m/s de U = 0.37**, **1 % de RH = 0.04**.
- **Horas evaluadas:** solo 00, 03, 06, 09, 12, 15, 18 y 21 UTC del test (2 jul – 4 ago 2024) → 264 horas × 2,450 píxeles = **646,800 filas**.
- **Leaderboard público:** ~30% de los días del test. **Privado:** ~70% restante, se revela al cierre y es el resultado final.

### Submissions
- **Límite: 10 por día por equipo** (confirmado con la API de Kaggle el 30-11: `max_daily_submissions = 10`). El cupo se reinicia a las 00:00 UTC (19:00 de Lima).
- Al cierre se eligen **2 finales**; cuenta la mejor de esas dos en el **privado**. Las submissions **no se acumulan**: solo cuenta el score.
- **Formato CSV** (~30 MB, se puede subir en .zip):

```
id,RH,T,U,V
2024070200_00_00,82.66,293.21,-0.21,3.44
```
- `id = YYYYMMDDHH_fila_columna`, hora en UTC. Fila 00 = **sur**, columna 00 = **oeste** (igual que `Y`). Unidades: RH en %, T en K, U y V en m/s. Usar `sample_submission.csv` como plantilla (mismo orden de ids).

### Referencias de score

| Modelo | Score (test completo) |
|---|---|
| Climatología (`sample_submission.csv`) | 0.000 |
| Baseline del starter notebook | ~0.40 |
| Predicción perfecta | 1.000 |

### Leaderboard público (25–26 nov)
Top: 1.º wslm 0.50677 · 2.º NoTeX 0.50556 · 3.º SciTeX 0.50286 · 4.º AAATeX 0.49669 · 5.º ShadowBytes 0.49619 · … · 10.º Deep Thinkers 0.47743 · **SynergIA 0.42943 (puesto 11–12)**. Al 25 nov había ~19 equipos y 137 inscritos.

**29 nov, 03:35:** SynergIA **0.49564 (puesto 23)** con la submission #5. El leaderboard creció mucho; falta registrar el top actual para medir la brecha.

---

## 5. La data

Se descarga de la pestaña *Data* o con la API (no está en GitHub; licencia CC BY-NC-SA 4.0, prohibido redistribuir):

```bash
pip install -U kaggle
# Token nuevo (formato KGAT_...): guardar en ~/.kaggle/access_token (chmod 600)
# o exportar KAGGLE_API_TOKEN. NUNCA subirlo al repo ni pegarlo en chats.
kaggle competitions download -c hackathon-ia-pucp-2026
unzip hackathon-ia-pucp-2026.zip -d data/
```

| Archivo | Tamaño | Contenido |
|---|---|---|
| `train.npz` | ~110 MB | `X (2935,17,13,4)` GFS · `Y (2935,70,35,4)` WRF · `times (2935,)` — 18 feb a 30 jun 2024, horario con huecos |
| `test.npz` | ~1.4 MB | `X (792,17,13,4)` · `times (792,)` — 2 jul a 4 ago 2024, **sin Y** |
| `static.npz` | ~10 KB | `dem (70,35)` en m · `wrf_lats (70,)`, `wrf_lons (35,)`, `gfs_lats (17,)`, `gfs_lons (13,)`, `vars` |
| `sample_submission.csv` | ~26 MB | Formato exacto, lleno con la climatología |

```python
import numpy as np
tr = np.load('train.npz'); X_train, Y_train, t_train = tr['X'], tr['Y'], tr['times']
te = np.load('test.npz');  X_test, t_test = te['X'], te['times']
st = np.load('static.npz'); dem = st['dem']
```

### Variables (último eje, siempre en este orden)

| Índice | Variable | Unidad | Rango típico en Y (p1–p99) |
|---|---|---|---|
| 0 | RH: humedad relativa a 2 m | % | 17 – 100 |
| 1 | T: temperatura a 2 m | K | 272 – 296 |
| 2 | U: viento a 10 m, oeste → este | m/s | −8.5 a 6.8 |
| 3 | V: viento a 10 m, sur → norte | m/s | −7.5 a 6.1 |

### Grillas

| | Input GFS (`X`) | Target WRF (`Y`) y DEM |
|---|---|---|
| Tamaño | 17 filas × 13 columnas | 70 filas × 35 columnas |
| Resolución | 0.25° (~27 km) | 3 km |
| Latitud | −7.25 a −11.25 | −10.26 a −8.40 |
| Longitud | −79.00 a −76.00 | −78.03 a −77.10 |
| **Fila 0** | **Norte** | **Sur** |
| Columna 0 | Oeste | Oeste |

- **Atención:** la orientación de filas es opuesta entre `X` y `Y`/DEM. Para graficar `Y` o DEM con el norte arriba: `np.flipud`.
- La grilla GFS incluye ~1° de margen alrededor del dominio WRF (costa y Amazonía).
- DEM: ~115 m a ~5,780 m (SRTM de NASA promediado a 3 km).

### Tiempo
- Todo en **UTC** (Lima = UTC − 5). Ciclo diario fuerte: mínima de T ~11 UTC (6 a. m.), máxima ~19 UTC (2 p. m.).
- **Huecos:** días sin ninguna hora en train: 21–25 mar, 24–27 abr, 31 may, 22 jun; el 1 jul no existe (queda entre train y test) y en test falta el 31 jul. 9 días con horas parciales. Revisar `times` antes de asumir que dos filas consecutivas están a 1 h.
- Sugerencia oficial: usar GFS de t−2, t−1 y t para predecir WRF en t; si falta una hora, repetir la más cercana.
- `test.npz` trae **todas** las horas (792), aunque solo se evalúan 264: las demás sirven como contexto (t±1, t±2). Usar t+1 y t+2 del GFS **no es leakage** (es input oficial, no target).
- **Validación:** corte temporal (p. ej. últimas 2 semanas de junio), **nunca** split aleatorio.

### Fuentes
- Target: WRF v4.5 del proyecto AIRE-ANDINO (PUCP), dominio de 3 km. La organización eliminó 7 horas duplicadas.
- Input: GFS de NOAA vía Open-Meteo.
- La data fue **reprocesada para el reto**: no comparar con las métricas del paper.

---

## 6. Repositorios de GitHub

### Plantilla oficial (estructura)
El repo del equipo se crea con *Use this template*. Debe ser **público**.

```
├── README.md               ← guía oficial; al final se reescribe para el producto
├── REPORTE_PRODUCTO.md     ← 6 preguntas que completa el equipo
├── requirements.txt
├── data/                   ← la data de Kaggle (NO se sube)
├── train/
│   └── starter_notebook.ipynb   ← de la data al submission.csv (score ≈ 0.40); CNN chica con el relieve
├── models/                 ← pesos del modelo final
└── app/
    ├── gfs_forecast.py     ← descarga el GFS actual de Open-Meteo en formato (horas,17,13,4)
    └── ejemplo_producto.py ← ejemplo GFS → predecir() → alerta de heladas (eliminado el 6-dic-2026)
```

Uso de `gfs_forecast.py` en el producto:
```python
from gfs_forecast import get_gfs_forecast, make_windows
X, times = get_gfs_forecast(forecast_hours=48, cache_path="gfs_cache.npz")  # (horas,17,13,4), UTC
Xw, tw = make_windows(X, times)   # (horas, 3, 17, 13, 4) = [t-2, t-1, t]
# Fechas pasadas (solo producto): get_gfs_forecast(start_date="2026-07-01", end_date="2026-07-07")
```
- **Usar caché:** cada descarga de la grilla completa cuesta ~221 llamadas del plan gratis de Open-Meteo (5,000/h). Refrescar cada 1–6 h.

### Contenido obligatorio del repo al entregar
1. `README.md` reescrito: qué hace y para quién, instalación y ejecución en pocos pasos, link al video, integrantes.
2. **`train/submission_notebook.ipynb`**: corrido de principio a fin **solo con la data oficial**, entrena el modelo y genera el `submission.csv` final. Semillas fijas, rutas relativas, salidas guardadas. Debe correr en Kaggle o Colab.
3. Pesos en `models/` (solo pesos, sin estado del optimizador). Si pasan de 100 MB: Drive o Hugging Face con link público en el README.
4. Código del producto en `app/`, cargando **esos mismos pesos**.
5. `requirements.txt` con versiones.
6. Ninguna clave de API en el código (variables de entorno).
7. `REPORTE_PRODUCTO.md` con: (1) modelo o arquitectura; (2) para quién y qué problema resuelve; (3) propuesta de valor; (4) por qué es diferente; (5) cómo usa la salida del modelo; (6) limitaciones y próximos pasos.

### Repo del equipo: <https://github.com/saph1r0/ia_synergia_pucp>
- Dueña: `saph1r0` (Sophia). Público. Creado desde la plantilla.
- **Ramas (al 29 nov):**
  - `main`: plantilla sin cambios (solo *Initial commit*).
  - `dev`: rama de integración, **todavía vacía** (solo *Initial commit*). Nada se ha integrado por PR.
  - `feat/soph`: submission #1 y 2 commits del 29 nov hechos sobre una versión vieja de `feat/angelo` (`32caf87`). Traen la Tanda E y el Plan v2 de Sophia: `--amp`, Optuna para la U-Net (`m5_optuna_unet.py`), `--perdida-viento vel_dir`, `--peso-viento` (DenseLoss), `m10 --grupos` y `--recal-viento`, explicabilidad (`x1_explicabilidad.py`) e `investigacion_papers.md`. **No están integrados en `feat/angelo`** (el merge da conflictos en m7, m10 y registro) y sus resultados no están registrados. Ver `docs/modelo/plan_sub7.md`, sección 2.
  - `feat/angelo`: **aquí está todo el trabajo del modelo** (D1–D12, M1–M11, submissions #2–#5). Angelo subió también el trabajo de datos de Mauricio y Jesús y el tabular de Sophia.
  - `feat/mauricio`: `feat/angelo` + documentos de Mauricio (este archivo, `docs/planificacion/plan_trabajo_synergia.pdf`, `docs/referencias/climate_model_emulator.pdf` y `docs/modelo/mejoras_bibliografia.md`). Se mantiene al día con merges desde `feat/angelo`.
- **Contenido principal de `feat/angelo`:**
```
experiments/
├── datos.py                 ← juez único: cargar, gfs_interp, ventana, secuencia_dia, folds, pedir, score, catálogos, descriptores del DEM
├── fase1_auditoria.py, fase2_validacion.py, sub1_moslin.py   ← trabajo inicial de Sophia
├── m1_ridge_grid.py, m2_ridge_oof.py      ← ridge afinado y sus predicciones cross-fit (formato .npz por contexto)
├── m3_lgbm_residual.py, m4_optuna_lgbm.py ← LightGBM residual
├── m7_unet_residual.py      ← U-Net (flags: --sobre gfs|ridge, --gfs17, --static, --ridge-in, --vida-media, …)
├── m10_ensamble.py          ← mezcla por variable sobre OOF
├── c6_comparar.py           ← comparación pareada por semilla (cribado)
├── a1_analisis_sub3.py      ← análisis de vulnerabilidades V1–V6
├── d10_errores_viento.py, informe_D10_viento.md, informe_D10_tablas.md
├── registor.md              ← registro de experimentos y planes v3.1/v4 (FUENTE DE VERDAD)
├── mejoras_bibliografia.md  ← (solo en feat/mauricio) backlog de mejoras para agentes
└── figs/dem/, figs/d10/, fase1_figs/
models/t3a_final_s{0..4}.pt  ← pesos de la sub #3 (los de B3 y T3c aún no están subidos)
submissions/sub_0{2,2b,3,5}*.json ← configuración de cada submission (miembros y pesos)
train/submission_notebook.ipynb   ← notebook reproducible del ensamble (hay que pasarlo a la mezcla final)
```
- `experiments/oof/` (predicciones fuera de fold) y `data/` están en `.gitignore`: solo existen en la máquina de Angelo.
- El producto (`app/`) y el `README.md` todavía son los de la plantilla.
- Funciones reutilizables de `fase2_validacion.py`: `find`, `hour`, `rmse`, `bilinear_weights`, `interp`, `lag_index`, `fit_clim`, `fit_bias`, `fit_mos`, `pred_mos`; constantes `VARS`, `CONST = [25.360, 2.0652, 2.6776, 2.0876]`, `EVAL_H = [0,3,...,21]`, `FOLDS`, `EMBARGO_H = 24`.
- Angelo corrió `fase2_validacion.py` en su máquina y **reprodujo exactamente** los números de Sophia (sección 8).

---

## 7. Avances: hallazgos sobre la data

Medidos con los scripts de Sophia (`fase1_auditoria.py`, `fase2_validacion.py`):

1. **Data limpia:** sin NaN/Inf, RH siempre en [0,100], todas las horas evaluadas están en `test.npz`.
2. **Ejes correctos:** correlación espacial DEM vs. T media del WRF = **−0.93** (con DEM volteado: −0.10).
3. **Climatología oficial = promedio por (hora del día, píxel) de TODO el train** (diferencia máxima con el sample: 0.005, redondeo). No varía entre días.
4. **Reinicio diario del WRF a las 00 UTC (confirmado):**
   - A las 00 UTC el WRF salta 2.1–3.5 veces más que en otras horas (ratio vs. mediana: RH 2.57, T 3.47, U 2.13, V 2.50), mientras el GFS no salta.
   - A las 00 UTC el WRF ≈ GFS interpolado: RMSE de U = **0.36 m/s** vs. ~2.3 en el resto del día; RMSE de T = 2.38 vs. ~3.4.
   - El error crece con las horas desde el reinicio. **Implicancia:** cada día es una simulación aparte; el WRF de las 15 UTC depende de todo el GFS del día desde las 00 UTC.
5. **Gradiente térmico con la altura en el WRF:** **−4.0 a −4.3 K/km** (R² ≈ 0.88), no 6.5 K/km. A las 00 UTC cae a −3.1 K/km.
6. **El test será más seco:** RH media del WRF por mes en train: abr 80.8 %, may 71.6 %, jun 61.1 %. El GFS baja menos (82 → 74 → ~70 en jul–ago). La predicción de Sophia para el test: **jul 53.2 %, ago 57.5 %**. Por eso la constante de RH (25.36) es tan grande: la climatología arrastra un sesgo húmedo al test.
   - **Implicancia:** conviene predecir la corrección sobre el GFS (que sí "ve" la estación seca), no anomalías respecto a la climatología.
7. **Embargo de 24 h** es suficiente: la autocorrelación del residuo cae a ~0.1–0.2 a las 12 h; repunta a 24 h por el ciclo diario.
8. **Peores horas** (RMSE del mejor modelo): madrugada 09–12 UTC para RH (~12.9) y T (~1.28); 21 UTC para el viento (U 2.08, V 2.07). Las 00 UTC son casi perfectas (RH 5.4, T 0.28, U 0.26, V 0.19).
9. **El viento manda:** WRF alcanza vientos de hasta ~27 m/s en zonas altas mientras el GFS no pasa de ~10 m/s. U y V son **~61 % de la pérdida**.

---

## 8. Avances: modelos y submissions

### Validación cruzada temporal (el "juez")
- 3 bloques: **F1** 17–31 may, **F2** 1–15 jun, **F3** 16–30 jun. Ventana expansiva (cada bloque se entrena con todo lo anterior), **embargo de 24 h**.
- Solo horas 00, 03, …, 21 UTC. Score con las **constantes oficiales** (`score_oficial`) y con la climatología del propio fold (`score_local`). **Usar `score_oficial`**; el `local_score` del starter no es comparable con el leaderboard.

### Resultados (promedio de los 3 bloques)

| Modelo | RMSE RH | RMSE T | RMSE U | RMSE V | Score oficial | F3 | std |
|---|---|---|---|---|---|---|---|
| Climatología | 21.95 | 1.881 | 2.127 | 1.795 | 0.1424 | 0.1524 | 0.075 |
| GFS interpolado + sesgo (píxel, hora) | 13.58 | 1.281 | 1.926 | 1.747 | 0.3221 | 0.3159 | 0.011 |
| Ridge por (hora, píxel), GFS(t), λ=1 | 10.98 | 1.054 | 1.798 | 1.618 | 0.4025 | 0.3953 | 0.024 |
| **Ridge por (hora, píxel), GFS(t−1,t,t+1), λ=5** | **10.72** | **1.031** | **1.784** | **1.613** | **0.4098** | **0.4035** | **0.021** |

Por bloque, el mejor modelo: F1 0.4336 · F2 0.3923 · F3 0.4035.

**Pérdida por variable del mejor modelo (RMSE/c<sub>v</sub>):** RH 0.423 · T 0.499 · **U 0.666 · V 0.772** · promedio 0.590.

Otros intentos medidos: corrección fija de lapse rate 6.5 K/km sobre GFS interpolado casi no ayuda (T 3.67 → 3.62 K).

### Submission #1 (Sophia, `sub1_moslin.py`) → **LB público 0.4294**
- **Modelo:** "MOS lineal" = regresión **ridge** independiente por (hora evaluada, píxel), 8 × 2,450 = 19,600 regresiones, cada una con salida para las 4 variables.
- **Entradas por píxel:** GFS interpolado bilinealmente a 70×35 en t−1, t, t+1 → 12 features estandarizadas. **No usa el DEM** explícitamente (el intercepto por píxel lo absorbe). Usa `static.npz` solo por las coordenadas.
- **Entrenamiento:** todo el train, solo las horas 00, 03, …, 21 UTC (~980 horas); las demás horas solo como contexto t±1. λ = 5.
- **Post-proceso:** RH recortada a [0,100]; T, U, V recortadas al rango observado del WRF en train (se recortaron T 13, U 49, V 73 valores; había U hasta −25.3 y V hasta −22.2 m/s por extrapolación).
- **Chequeos:** 646,800 filas, mismo orden que el sample, sin NaN. Shift medio vs. climatología: RH −19.87, T −0.78, U −0.82, V −0.27.
- **Calibración:** CV 0.410 (F3 0.404) → LB 0.429. La CV con constantes oficiales **predice bien el leaderboard** (el LB sale ~0.02 por encima, en la dirección esperada por el test más seco).

### Submissions #2 a #5 (Angelo, 27–29 nov; detalle en `docs/modelo/registor.md`)

| # | Modelo | CV | LB público |
|---|---|---|---|
| 2 | U-Net residual sobre el ridge (EMA, 5 semillas) + LightGBM | 0.4672 (F1–F3) | 0.46977 |
| 3 | `t3a`: U-Net sobre el **GFS(t) interpolado**, ridge con recencia como entrada, mapa aprendido de 8 canales, 5 semillas | 0.477 (F2/F3) | 0.48164 |
| 4 | Mezcla por variable #3 + #2 | 0.4809 | 0.48684 |
| 5 | Mezcla por variable B3 + #3 + #2 | 0.4890 | 0.49564 (puesto 23) |
| **6** | **Mezcla por variable T3c + B3 + #3 + #2** | **0.4977** | **0.50479 (puesto 14)** |

**Primer puesto: 0.525** (anotado por Sophia el 29 nov ~01:40; 12 equipos sobre 0.505). **Brecha ≈ +0.020.** El plan para cerrarla está en `docs/modelo/plan_sub7.md`.

**Referencia vigente: T3c** = U-Net sobre GFS + **codificador del GFS completo 17×13** (`--gfs17 16`), **sin el ridge como entrada**, 25 épocas: F2 0.4920, F3 0.4924. RMSE en F3: RH 8.85, T 0.828, U 1.543, V 1.471. La mejor mezcla en CV (T3c + B3 + #3 + #2) da **0.4977**; aún no se envió.

**Lecciones clave del modelado:**
1. **La U-Net le gana al ridge** porque ve el patrón espacial completo (D10). En el ensamble del #2 pesaba ~70 %.
2. **Base GFS mejor que base ridge** (T1: +0.015): corregir el GFS actual extrapola mejor al test seco.
3. **Ver el GFS fuera del dominio** (B3) mejora la RH: capta la humedad que entra al dominio.
4. **Quitar el ridge como entrada** (T3c, +0.011 en F3): un predictor ajustado con el pasado frena la extrapolación. Coincide con Doury et al. (2023).
5. **La diversidad de bases rinde más en el test que en la CV** (sub #4).
6. Con la sub #5, el LB subió lo mismo que la CV: **el juez F2/F3 está calibrado**.

**Debilidades medidas (análisis de la sub #3, V1–V6):** más viento fuerte en el test (53 % de las horas contra 33 % en F2/F3); viento fuerte subestimado (−2 a −3.5 m/s), que no se corrige recalibrando; sesgo de RH por episodios; la vertiente oeste y las 21 UTC son lo peor; el notebook debe reproducir la mezcla final. **V es hoy el cuello de botella** (RMSE/c 0.705, 35 % de la pérdida).

### Brecha
Al 25 nov el primer puesto tenía 0.507. Con 0.49564 estamos en el puesto 23, así que el leaderboard subió: **falta registrar el top actual**. El backlog de mejoras está en `docs/modelo/mejoras_bibliografia.md`.

---

## 9. Decisiones de método ya tomadas

1. **Primero un juez confiable, después optimizar.** El leaderboard **no** se usa para elegir hiperparámetros; solo para confirmar la calibración CV ↔ LB.
2. **Mejora < 0.005 en CV = ruido.** A igualdad, gana el más simple.
3. **Early stopping nunca con el bloque evaluado**; usar los últimos ~5 días del train de ese bloque.
4. **Normalización** con media y desviación **solo del train** de cada fold.
5. **Alineación con la métrica:**
   - Modelo separado por variable (ridge, LightGBM por variable): minimizar MSE por variable ya maximiza el score.
   - Modelo único con 4 salidas (red neuronal): usar como pérdida **Σ<sub>v</sub> RMSE<sub>v</sub>(batch)/c<sub>v</sub>**. El gradiente correcto pondera el MSE de cada variable por 1/(c<sub>v</sub>·R<sub>v</sub>), no por 1/c<sub>v</sub>². El starter (MSE sobre anomalías normalizadas) **no** está alineado.
6. **Predecir residuos:** la U-Net predice la **corrección sobre el GFS(t) interpolado** (`--sobre gfs`, desde el T1), no el WRF directo. Al principio la base era el ridge; se cambió porque el GFS sigue mejor la estación seca del test, y en T3c se quitó también el ridge como entrada. Los árboles (LightGBM) ya no entran en la mezcla vigente.
6b. **Protocolo de aceptación (Plan v3.1):** cribado con 3 semillas (media pareada ≥ +0.002 y positiva en F2 y en F3); aceptación con 5 semillas (≥ +0.003); miembro de la mezcla si suma ≥ +0.001 en F2 y en F3. El juez usa solo F2 y F3.
7. **Isolation Forest descartado:** es detección de anomalías sin target; los extremos del WRF son física real y pesan mucho en el RMSE. **Random Forest:** no prioritario (mismo problema de extrapolación que el boosting, más lento).
8. **Hiperparámetros:** grilla para 1–2 parámetros (λ del ridge); **Optuna (TPE)** con 40–80 pruebas para GBDT o la red. Decisiones estructurales (nuevas features) por **ablación**, de a una.
9. **Ideas de features priorizadas:** hora desde el reinicio (00 UTC) en sen/cos; secuencia del GFS del día desde las 00 UTC; ventana t−2..t+2; DEM y derivadas (pendiente, orientación sen/cos, curvatura, TPI valle/cresta, desnivel sub-celda respecto a la celda GFS de 27 km); interacción viento–relieve (U·∂z/∂x + V·∂z/∂y); la predicción del ridge como input.
10. **Selección final de submissions:** (a) la mejor en CV; (b) la más robusta (menor desviación entre folds o mejor en F3).

---

## 10. Plan de trabajo vigente

Documento completo: `docs/planificacion/plan_trabajo_synergia.pdf` (versión 2, 27 nov). **Está superado** por los planes v3.1 y v4 escritos en `docs/modelo/registor.md` (protocolo pareado, base GFS, juez ponderado, colas de experimentos B, C, D y E).

**Estado de las tareas al 29 nov:** D1–D6 (Mauricio) y D8–D12 (Jesús) hechas; las subió Angelo. **D7 hecha**: análisis de Doury et al. (2023) con el PDF completo (`docs/referencias/climate_model_emulator.pdf`), cuyas conclusiones están en `docs/modelo/mejoras_bibliografia.md`. M1–M10 hechas. M11 (congelar) en curso: falta pasar el notebook a la mezcla final y subir los pesos de B3 y T3c.

Resumen del plan v2 original:

- **Meta:** subir de 0.4294 hacia el top 5 (~0.49–0.51) atacando el viento, y **congelar el modelo el domingo 29 nov, 23:59**. Desde el lunes 30: producto y pitch.
- **Roles:**
  - **Datos** — Mauricio (eje tiempo) y Jesús (eje espacio): preparar, **analizar y catalogar** la data; entregar `experiments/datos.py`.
  - **Modelado** — Sophia (ridge afinado + LightGBM residual) y Angelo (U-Net residual + ensamble).
  - **Investigación** — cada uno lee un paper y escribe 5 líneas aplicables.
- **Contrato de `experiments/datos.py`:** `cargar()`, `gfs_interp()`, `ventana(lags=(-2..2))`, `secuencia_dia()`, `descriptores_dem()`, `catalogo_horas()`, `catalogo_pixeles()`, `folds()`, `pedir(conjunto, fold, horas, pixeles, features, solo_eval, normalizar) -> (X, Y, meta)`, `score(P, Y)`. El modelado pide datos por criterios, p. ej. `pedir(fold="F3", horas="viento_fuerte", pixeles="zona == 'cordillera'")`.
- **Catálogo por hora:** hora UTC/Lima, `h_desde_reinicio`, mes, fold, evaluada, huecos, velocidad/dirección media del GFS, régimen de viento (terciles), sector, régimen de humedad, error del ridge.
- **Catálogo por píxel:** ubicación, altura y banda, zona (costa/cordillera/selva ≈ R1/R2/R3 del paper), pendiente, orientación, curvatura, TPI, tipo de relieve (valle/ladera/cresta), desnivel sub-celda, error del ridge.
- **Tareas clave:** D1 `datos.py` v0 (vie 27) · D2 `pedir()` v0 (sáb 10:00) · D8 descriptores del DEM (sáb 12:00) · **M2 predicciones fuera de fold del ridge (sáb 12:00)** · **D10 informe de dónde y cuándo falla el viento (sáb 20:00)** · M7 U-Net v0 (sáb 18:00) · M3 LightGBM residual (dom 12:00) · M10 ensamble (dom 21:00) · M11 congelar (dom 23:59).
- **Checkpoints:** sáb 28, 20:00 · dom 29, 14:00.
- **Reglas de trabajo:** ramas `feat/<nombre>` desde `dev`, integrar por PR; nunca subir data, CSV ni tokens; un solo juez; todo experimento en `docs/modelo/registor.md`; avisar en el grupo antes de cada submission. Sophia no estará conectada buena parte del sábado.

---

## 11. Producto (fase siguiente)

- Estructura obligatoria: GFS actual de Open-Meteo (`gfs_forecast.py`, con caché) → **modelo congelado** (mismos pesos de Kaggle) → algo útil para **un usuario concreto y una decisión real**.
- Ideas mencionadas: alertas de heladas por zona para agricultores (p. ej. Huaraz); viento y frío por ruta para andinistas; reportes de riesgo por distrito para municipios; mejores horas por atractivo turístico. Extras posibles: LLM, quechua, mapas, alertas por WhatsApp.
- Usar el informe D10 (dónde falla o acierta el viento) como argumento de valor.
- Postura del equipo: pasado cierto punto, el modelo mejora poco y **el valor agregado del producto es lo que vende** (65 de los 100 puntos).

---

## 12. Papers de referencia

| # | Referencia | Idea aplicable |
|---|---|---|
| 1 | Carhuancho et al. (2025), *AI in Geosciences* 6, 100143. doi:10.1016/j.aiig.2025.100143 | **Paper base del reto.** WRF 3 km sobre la Cordillera Blanca (dominio D2 de 36×71 en el paper). Modelo de dos ramas: ConvLSTM2D para GFS (t−2,t−1,t) con upsampling progresivo + CNN para el DEM, concatenación y Conv3D. Mejor grupo de features: G2 (T, RH, U, V). Zonas R1 costa, R2 cordillera, R3 selva; R2 es la peor en viento. |
| 2 | Höhlein et al. (2020), *Meteorological Applications*, doi:10.1002/met.1961 · arXiv:2008.12257 | Downscaling de viento 31→9 km en los Alpes con relieve; compara regresión lineal → CNN y propone **DeepRU (U-Net)**. Base de la U-Net. |
| 3 | Dupuy, Durand, Hedde (2023), *Nonlinear Processes in Geophysics* 30, 553 | CNN baja viento WRF 9→1 km; reproduce aceleración en crestas, frenado a sotavento, resguardo en valles; pérdida MSE adaptada al viento. |
| 4 | Le Toumelin et al. (2023), DEVINE, *AI for the Earth Systems* | CNN que emula la adaptación del viento al terreno complejo. |
| 5 | Le Toumelin et al. (2024), *NPG* 31, 75 | Estrategia en dos pasos: corregir el viento grueso y después bajarlo de escala (análogo a ridge + residuo). |
| 6 | Dujardin & Lehning, Wind-Topo (EPFL) | CNN multirresolución con descriptores topográficos; sustenta pendiente, orientación, curvatura y TPI. |
| 7 | Lian et al. (2024), TerraWind, *GRL* | Factores topográficos multiescala mejoran el viento frente a interpolación y otros modelos DL. |
| 8 | Mardani et al. (2025), CorrDiff, *Communications Earth & Environment* · arXiv:2309.15214 | Dos pasos: U-Net predice la media + difusión corrige el residuo (25→2 km, Taiwán). Sustenta predecir residuos. |
| 9 | Doury et al. (2023), *Climate Dynamics*, doi:10.1007/s00382-022-06343-9 (PDF en `docs/referencias/climate_model_emulator.pdf`, CC BY 4.0; código en github.com/antoinedoury/RCM-Emulator) | **Leído completo (D7).** U-Net (~25 M parámetros) que emula un modelo regional a 12 km: error de 0.80–0.86 °C, supera a la regresión lineal por punto y a CDFt. Entrena en ~2 h en una GPU GTX 1080 Ti y predice en < 1 min (contra semanas de supercomputador). Entrenado solo con el pasado capta el 30 % del calentamiento: hay que cubrir el régimen que se va a predecir. Respalda la base GFS y T3c. |
| 10 | Vandal et al. (2017), DeepSD, arXiv:1703.03126 | Downscaling como super-resolución de imágenes; supera a métodos celda por celda. |

**Bibliografía adicional** (Veldkamp 2021, Delle Monache 2013, Caruana 2004, Sha 2020, Baño-Medina 2020 y 2021, Sugiyama 2007, Quesada-Chacón 2022, Lopez-Gomez 2023 y otros): fichas con la idea aplicable, el comando y el criterio de aceptación en `docs/modelo/mejoras_bibliografia.md`.

Cita obligatoria de la data (si se usa fuera de la competencia): Carhuancho, C., Villanueva, E., Yarlequé, C., Principe, R. E., & Castromonte, M. (2025). *Artificial Intelligence in Geosciences*, 6, 100143.

---

## 13. Pendientes y dudas abiertas

- [ ] **El líder debe enviar el formulario de registro del equipo** (<https://forms.gle/Km8GFezhHfAJZvpEA>) antes del lun 7 dic, 23:59, con el nombre exacto **SynergIA**. Verificar si ya se envió.
- [ ] Confirmar que **todos** los integrantes están en el equipo de Kaggle (pestaña *Team*; máximo 4).
- [ ] Agregar a Angelo (`Angel-Cs2004`) y a los demás como **colaboradores** del repo.
- [ ] Confirmar el **límite diario de submissions** (Kaggle dice 5; diapositivas decían 10).
- [ ] Confirmar si el cierre de Kaggle del 8 dic a las 23:59 es hora de Lima o UTC.
- [ ] Revisar la *Guía del participante* (mencionada en las bases; no la tenemos) por detalles extra del repo o la rúbrica.
- [ ] Verificar páginas y volúmenes de las citas antes de ponerlas en el reporte final.
- [ ] Revocar el token de Kaggle de Angelo que se expuso en un chat y generar uno nuevo.
- [ ] **Registrar el top actual del leaderboard** (al 29 nov estamos en el puesto 23 con 0.49564) para medir la brecha real.
- [ ] Congelar el modelo: elegir la mezcla final (candidata: T3c + B3 + #3 + #2, CV 0.4977), subir los pesos de B3 y T3c a `models/`, pasar `train/submission_notebook.ipynb` a esa mezcla y actualizar `models/README.md` (todavía describe la #3).
- [ ] Integrar el trabajo en `dev` por PR: hoy todo vive en `feat/angelo` y `feat/mauricio`.
- [ ] Producto: elegir el usuario. La propuesta de Mauricio es una "ventana de cumbre" para andinistas y guías de Huaraz; las alternativas son riesgo de quemas para municipios y heladas para agricultores. Implementar `app/modelo.py` con el `predecir()` real y probar que reproduce el CSV de la submission.
- [ ] Ojo para el producto: el modelo se entrenó con febrero a junio y en diciembre (época de lluvias) extrapola. Para el demo, mostrar también una fecha de julio con `--desde`.

---

## 14. Glosario

| Término | Significado |
|---|---|
| GFS | Global Forecast System (NOAA). Pronóstico global ~27 km, cada 6 h. Entrada del modelo. |
| WRF | Weather Research and Forecasting. Modelo físico regional a 3 km. Es el target. |
| DEM | Digital Elevation Model: altura del terreno (70×35). |
| Downscaling | Pasar de baja a alta resolución. |
| Climatología | Promedio histórico de cada píxel a cada hora del día. Referencia del score 0. |
| MOS | Model Output Statistics: corrección estadística de la salida de un modelo físico (lo que hizo Sophia con ridge). |
| Ridge | Regresión lineal con penalización L2: min ‖y − Xβ‖² + λ‖β‖². |
| Residuo | Y − predicción del modelo base; lo que aprenden LightGBM y la U-Net. |
| OOF | Out-of-fold: predicciones de validación cruzada sobre datos no vistos; base para ensambles. |
| Embargo | Separación temporal (24 h) entre train y validación para evitar fuga. |
| U-Net | Red convolucional encoder–decoder con skip connections; estándar para mapa → mapa. |
| ConvLSTM | Capa recurrente con convoluciones para secuencias de mapas (usada en el paper base). |
| TPI | Topographic Position Index: altura menos la media de su vecindad (valle < 0 < cresta). |
| Lapse rate | Gradiente térmico vertical (en este WRF: ~−4 K/km). |
| UTC | Hora universal. Lima = UTC − 5. |
