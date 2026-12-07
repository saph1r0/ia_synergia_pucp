# Mejoras del modelo a partir de bibliografía · SynergIA

> **Para el agente de IA que lea esto.** Este archivo es un *backlog* de mejoras del modelo, cada una
> respaldada por un artículo que **no** estaba en el plan de trabajo (v2) ni en `docs/producto/CONTEXTO_SYNERGIA.md`.
> Léelo completo antes de tocar código. Orden de trabajo:
> 1. Lee las **reglas** (sección 1) y el **protocolo de aceptación** (sección 3). Son obligatorios.
> 2. Revisa `docs/modelo/registor.md` (al final) por si el estado cambió después de la fecha de este archivo.
> 3. Elige la primera ficha pendiente de la sección 6 (en orden de prioridad), implementa lo que dice la
>    ficha, corre el experimento indicado y anota el resultado en `docs/modelo/registor.md`.
> 4. No reportes una mejora que no haya pasado el protocolo. Si una idea no pasa, anótala como descartada.
>
> Escrito el 29-11-2026 (Mauricio, con ayuda de Claude). **Actualizado al estado de `feat/angelo` en `6df2e22`
> (submission #5, LB 0.49564; nueva referencia T3c).**

---

## 1. Reglas que no se pueden romper (bases v1.3)

- **Solo la data oficial** (`data/train.npz`, `test.npz`, `static.npz`) para entrenar y para la submission.
  Ningún dataset externo, ni preentrenado con datos meteorológicos externos. Los artículos de este archivo
  aportan **ideas y métodos**, nunca datos.
- La submission debe ser **reproducible** desde `train/submission_notebook.ipynb` (semillas fijas, rutas
  relativas). Cada idea que entre al modelo final debe poder correrse desde ese notebook.
- No subir `data/`, `*.npz` de data, CSV de submissions ni tokens al repo.
- El leaderboard (LB) **no** se usa para elegir hiperparámetros: decide la validación cruzada (CV).
- Máximo 5 submissions por día, avisadas en el grupo antes de enviar.

## 2. Estado del modelo al 29-11, 03:43 (ver `registor.md` para lo más reciente)

### Historial de submissions

| # | Modelo | CV F2/F3 | LB público |
|---|---|---|---|
| 1 | Ridge por (hora, píxel), GFS t−1..t+1 | 0.410 (3 folds) | 0.4294 |
| 2 | U-Net sobre ridge + LightGBM | 0.4672 (3 folds) | 0.46977 |
| 3 | `t3a`: U-Net sobre GFS + ridge como entrada, 5 semillas | 0.477 | 0.48164 |
| 4 | Mezcla #3 + #2 por variable | 0.4809 | 0.48684 |
| **5** | **Mezcla B3 + #3 + #2 por variable** (`submissions/sub_05_mezcla_b3_u3_u2.json`) | **0.4890** | **0.49564 (puesto 23)** |

### Modelos de referencia

| Id | Qué es | F2 | F3 |
|---|---|---|---|
| B3 (`b3_gfs17`) | `t3a` con 25 épocas + **codificador del GFS completo 17×13** (`--gfs17 16`) | 0.4865 | 0.4809 |
| **T3c (`c_t3c`)** | **B3 sin el ridge como entrada** → **referencia vigente** | **0.4920** | **0.4924** |
| Mejor mezcla | T3c + B3 + #3 + #2 (pesos cruzados F2↔F3) | 0.5009 | 0.4944 (media 0.4977) |

Comando de T3c **inferido del registro** (t3a → 25 épocas → `--gfs17 16` → sin `--ridge-in`). Confirmar con
Angelo o con `oof/cola_e.sh`, que no está en el repo:
```bash
python experiments/m7_unet_residual.py --sobre gfs --static 8 --gfs17 16 --coords \
    --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 \
    --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo \
    --folds F2,F3 --semillas 0,1,2 --nombre <id>
```

| | |
|---|---|
| Validación | F2 (1–15 jun) y F3 (16–30 jun), ventana expansiva, embargo 24 h, solo horas 00, 03, …, 21 UTC |
| Score | `datos.score()` con las constantes oficiales `[25.360, 2.0652, 2.6776, 2.0876]` |
| Pérdida de la red | `m7_unet_residual.perdida()`: Σ_v RMSE_v / c_v (alineada con la métrica) |
| Pesos en el repo | `models/t3a_final_s{0..4}.pt` (#3). Los de B3 y T3c (`b3_final`, `e_t3c_final`) todavía no están subidos |

### Lecciones que guían todo lo demás

1. **Diversidad de bases** (sub #4): la mezcla rindió más en el test (+0.0052) que en la CV (+0.0037).
2. **Ver el GFS fuera del recorte** (B3): el GFS completo 17×13 capta la humedad que entra al dominio. La RH de
   F2 bajó de 9.245 a 8.837.
3. **Anclarse a lo que se entrenó con el pasado frena la extrapolación** (T3c): el ridge como entrada, ajustado con
   febrero a junio, empeoraba las 4 variables. Quitarlo dio F3 +0.011. Es la misma lección de Doury (2023) y
   Baño-Medina (2021). **Cualquier entrada nueva calculada con `Y` del train corre el mismo riesgo**; revisa P1.
4. Con la sub #5, el LB subió lo mismo que la CV (+0.0088 contra +0.0081): **el juez F2/F3 está calibrado**.

### Archivos y puntos de enganche

| Archivo | Para qué |
|---|---|
| `experiments/datos.py` | Juez único. `pedir()`, `folds()`, `score()`, `pesos_iw()`. Las entradas nuevas *sin target* se agregan en `_feature()` y en la lista `FEATURES` |
| `experiments/m2_ridge_oof.py` | Genera el ridge con **cross-fitting** (bloques de 7 días, embargo 24 h). Formato del `.npz`: para cada contexto `c ∈ {F1, F2, F3, final}`: `{c}_trn_idx`, `{c}_trn_P`, `{c}_val_idx`, `{c}_val_P` |
| `experiments/m7_unet_residual.py` | U-Net. `preparar()` arma las entradas; `--sobre {ridge, gfs}` elige la base; `--ridge archivo.npz` + `--ridge-in` usa un `.npz` con el formato de m2 como base y/o entrada |
| `experiments/m10_ensamble.py` | Mezcla por variable sobre OOF (acepta modelos con solo F2/F3) |
| `experiments/c6_comparar.py` | Comparación pareada por semilla (para el cribado) |

**Regla anti-fuga:** cualquier entrada que use `Y` (el WRF), como un ridge o análogos, **no puede** ir en
`datos._feature()`, porque esas features se calculan una sola vez sobre todo el train. Tiene que generarse
como `m2_ridge_oof.py`: cross-fit dentro del train de cada contexto y guardada en un `.npz` con el mismo formato.

## 3. Protocolo de aceptación (Plan v3.1, vigente)

1. **Cribado (semillas 0, 1, 2; F2 y F3):** media de las diferencias pareadas frente a la referencia ≥ +0.002 **y**
   positiva en F2 **y** en F3.
2. **Aceptación (5 semillas):** el ensamble de semillas supera a la referencia en F2 y en F3, con media ≥ +0.003.
3. **Miembro de la mezcla:** aunque no gane solo, entra si sube la mezcla de m10 ≥ +0.001 en F2 **y** en F3.
4. Una mejora < 0.005 en un solo número de CV es ruido; a igualdad, gana lo más simple.
5. Anotar todo en `registor.md` (plantilla de la sección 6.3 del plan), también lo descartado.

## 4. Debilidades medidas (de dónde sale el margen)

| Id | Debilidad | Dato |
|---|---|---|
| V1 | El test tiene más viento fuerte que la CV | Viento fuerte: 33 % de las horas en F2/F3 y 53 % en el test. Score con viento fuerte 0.440 contra 0.508 con viento moderado |
| V2 | Viento fuerte subestimado | Sesgo −2.0 m/s (8–10 m/s) y −3.5 m/s (> 10). Recalibrar a·P+b dio ≤ +0.001 → descartado |
| V3 | Sesgo de RH por episodios | F3 −3.2 % de media, variable por semana; no se corrige con una constante |
| V4 | Vertiente oeste y horas difíciles | Oeste 0.423 contra este 0.574; 21 UTC 0.405 y 09 UTC 0.407 |
| V6 | Reproducibilidad del notebook | Hay que verificar que reproduce la submission elegida |
| D10 | El error del viento es espacial | El 20 % de los píxeles aporta el 45 % de la pérdida del viento. Lo que importa es el patrón completo (qué cresta), no un descriptor local |

## 5. Principio que filtra las ideas

La métrica es RMSE. Con RMSE, la predicción óptima es la **media condicional** E[Y | entradas]. Por eso:

- La "subestimación del viento fuerte" (V2) es en buena parte **regresión a la media inevitable**. Inflar
  los extremos empeora el RMSE (ya se comprobó con E4).
- Lo que sí sube el score: **más información útil en las entradas**, **mejor generalización** con pocos
  datos (~4 meses) y **diversidad en el ensamble**.
- Pérdidas enfocadas en extremos o GAN optimizan otra cosa. Solo valen para el producto o como miembro
  de la mezcla si pasan el punto 3 del protocolo.

**Ya probado y descartado (no repetir sin una razón nueva):** historia larga del GFS t−12..t+3 (R16),
peso ×3 a horas evaluadas (R17), ancho 64 (R15), ruido en entradas (R14), rama global FiLM (R11),
especialista de viento (R18), recalibración a·P+b (E4), 20 épocas (A3), early stopping con 5 días (R06),
U-Net sobre ridge con recencia como miembro (`b_ridgew`, no suma a la mezcla), **ridge como entrada sobre la base
con GFS 17×13** (T3c lo quitó: +0.011 en F3).

**Ya en marcha en la cola E de Angelo (no duplicar):** `e_ctx` (contexto B2), `e_s16`, `e_sinfut` (sin horas
futuras, C7), `e_u2g` (U-Net sobre ridge + GFS 17×13, como miembro diverso), `e_pr05` (pesos por régimen B1).

---

## 6. Fichas de mejora (en orden de prioridad)

Leyenda de verificación: ✅ título, revista y páginas verificados en línea el 29-11-2026. ⚠️ cita de memoria:
confirmar volumen y páginas antes de ponerla en el reporte.

### P1 · Análogos como base o entrada de la U-Net (miembro diverso)

- **Referencia:** Delle Monache, L., Eckel, F. A., Rife, D. L., Nagarajan, B., Searight, K. (2013).
  *Probabilistic weather prediction with an analog ensemble.* Monthly Weather Review 141, 3498–3516.
  doi:10.1175/MWR-D-12-00281.1 ⚠️
- **Idea del artículo:** para un pronóstico nuevo, buscar en el histórico los k pronósticos más parecidos
  ("análogos") y usar lo que **realmente pasó** en esos casos. Es muy usado para viento y energía eólica.
- **Hipótesis para nosotros:** un predictor por análogos **no es lineal** y captura patrones espaciales completos,
  algo que pide el D10. Además es distinto del ridge y del GFS, así que como base de una U-Net da un **miembro
  diverso**, que es lo que más rindió en el test (sub #4).
- **Ajuste después de T3c (importante):** el ridge **como entrada** de la red frenaba la extrapolación porque es un
  predictor ajustado con el `Y` del train. Los análogos tienen el mismo problema, y peor: solo pueden "copiar"
  días del train. Por eso:
  - **No** agregar los análogos como entrada de T3c (la antigua variante (d) queda descartada).
  - Usarlos solo como **base de un miembro aparte** de la mezcla, en su versión **residual** anclada al GFS actual,
    y dejar que m10 decida su peso.
  - Comparar contra `b_ridgew`, que como miembro no sumó. Si los análogos tampoco suman, cerrar la idea.
- **Estado:** Angelo la tomó (registro, 29-11). Coordinar con él antes de implementarla.
- **Implementación:**
  1. Crear `experiments/m_analogos.py` copiando la estructura de `m2_ridge_oof.py`: mismos contextos, **mismo
     cross-fit** (bloques de 7 días, embargo 24 h) y mismo formato de salida
     (`{c}_trn_idx/_P`, `{c}_val_idx/_P`) en `experiments/oof/analogos_24h.npz`, con las 24 horas
     (como `--todas-horas`).
  2. **Descriptor de cada hora:** el GFS crudo 17×13×4 en t−1, t, t+1, estandarizado por canal con estadísticos
     del train del contexto, reducido con PCA a 20–50 componentes (ajustar la PCA solo con el train del contexto).
  3. **Búsqueda restringida a la misma hora UTC**: el WRF se reinicia a las 00 UTC y el ciclo diario domina.
     Se puede permitir ±1 h. Distancia euclídea en el espacio PCA; k entre 10 y 30; pesos 1/distancia.
  4. **Predecir el residuo, no el WRF:** P = GFS_interp(t) + Σ w_i · (Y_i − GFS_interp_i). Anclar al GFS actual
     ayuda a extrapolar al test, que es más seco (lección de Doury 2023 y Baño-Medina 2021).
  5. **Sin fuga:** en el cross-fit, los análogos de una hora del bloque b solo se buscan fuera del bloque b ± 24 h.
     En `val`/`test`, solo en el train del contexto.
- **Experimentos:**
  - (a) Score del predictor por análogos solo (`D.score`) en F2/F3, comparado con el ridge M1w.
  - (b) U-Net sobre análogos, como miembro diverso. Usa la configuración de T3c, pero con los análogos como base
    y **sin** `--ridge-in`:
    ```bash
    python experiments/m7_unet_residual.py --sobre ridge --ridge oof/analogos_24h.npz --static 8 --gfs17 16 \
        --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 \
        --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo \
        --folds F2,F3 --semillas 0,1,2 --nombre t5_analogos
    ```
  - (c) Mezcla con m10 (T3c + B3 + #3 + #2 + t5, referencia 0.4977) y aplicar el punto 3 del protocolo.
  - ~~(d) análogos como entrada extra~~: **descartado** por la lección de T3c.
- **Riesgos:** con ~4 meses hay pocos análogos para el régimen seco de julio (el test tiene 58 % de horas
  secas contra 33 % en el train). Por eso se usa la versión residual. k muy chico da ruido; probar k = 10 y 30.
- **Costo:** bajo (numpy + sklearn PCA, minutos en CPU) más una U-Net de 3 semillas.

### P2 · Selección de ensamble robusta (Caruana) para la mezcla final

- **Referencia:** Caruana, R., Niculescu-Mizil, A., Crew, G., Ksikes, A. (2004). *Ensemble selection from libraries
  of models.* ICML 2004. ⚠️
- **Idea del artículo:** construir la mezcla agregando modelos de a uno, de forma codiciosa y **con reemplazo**,
  eligiendo en cada paso el que más mejora la validación. Repetirlo sobre subconjuntos (*bagging* de la
  selección) reduce el sobreajuste a la validación.
- **Hipótesis:** optimizar pesos en el símplex con solo F2 y F3 (unas 224 horas evaluadas) puede sobreajustarse.
  Más miembros (P1, cola B) lo empeoran.
- **Implementación:** en `m10_ensamble.py`, agregar un modo `--metodo caruana`. Por variable: empezar con el
  mejor miembro; agregar con reemplazo el que más mejore el RMSE de esa variable, hasta 20–50 pasos; los pesos
  son las frecuencias. Bagging: repetir con 80 % de los **días** (no de las horas) y promediar los pesos.
- **Experimento:** validación cruzada de la mezcla. Elegir pesos en F2 y medir en F3, y al revés. Comparar con el
  método actual del símplex evaluado igual. Gana el que tenga mejor score cruzado.
- **Riesgo:** ninguno para el score si se decide por la validación cruzada F2↔F3. **Costo:** muy bajo.

### P3 · Reproducibilidad determinista del notebook (V6, 10 pts de la rúbrica)

- **Referencia:** Quesada-Chacón, D., Barfus, K., Bernhofer, C. (2022). *Repeatable high-resolution statistical
  downscaling through deep learning.* Geoscientific Model Development 15, 7353–7370. ⚠️
- **Idea del artículo:** el downscaling con U-Net en GPU no es repetible por defecto. Muestran cómo fijar el
  determinismo y cuánto varían los resultados si no se hace.
- **Implementación** (en `m7_unet_residual.py` y al inicio del notebook):
  ```python
  import os, random, numpy as np, torch
  os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"   # antes de crear tensores CUDA
  random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)
  torch.backends.cudnn.deterministic = True; torch.backends.cudnn.benchmark = False
  torch.use_deterministic_algorithms(True, warn_only=True)
  ```
  Además, `DataLoader` con `generator` sembrado y `worker_init_fn` si se usan workers. Fijar las versiones en
  `requirements.txt`.
- **Prueba de aceptación:** correr el notebook dos veces en el mismo entorno y comparar el hash del CSV o la
  diferencia máxima, que debe ser ~0. Comparar también con la submission elegida (diferencia de score < 0.001).
- **Riesgo:** el modo determinista puede ser algo más lento. No cambia el score esperado.

### P4 · Respaldo para la U-Net en el viento (reporte y pitch, sin experimento nuevo)

- **Referencias:**
  - Veldkamp, S., Whan, K., Dirksen, S., Schmeits, M. (2021). *Statistical postprocessing of wind speed forecasts
    using convolutional neural networks.* Monthly Weather Review 149, 1141–1152. doi:10.1175/MWR-D-20-0219.1 ·
    arXiv:2007.04005 ✅
  - Schulz, B., Lerch, S. (2022). *Machine learning methods for postprocessing ensemble forecasts of wind gusts:
    a systematic comparison.* Monthly Weather Review 150, 235–257. ⚠️
- **Qué dicen:** las CNN superan a redes densas y a *quantile regression forests* al corregir el viento de un modelo
  numérico, **sobre todo con viento medio y alto** (Veldkamp). Schulz y Lerch comparan de forma sistemática
  métodos estadísticos, árboles y redes para ráfagas de viento.
- **Uso:** justifica en `REPORTE_PRODUCTO.md` (pregunta 1) que la U-Net pese ~70 % en la mezcla y explica por qué
  el viento mejora con la red. Si se reabre el modelado del viento, empezar por la revisión de Schulz y Lerch.

### P5 · Extrapolación fuera del clima de entrenamiento (respaldo de decisiones ya tomadas)

- **Referencias:**
  - Baño-Medina, J., Manzanas, R., Gutiérrez, J. M. (2021). *On the suitability of deep convolutional neural
    networks for continental-wide downscaling of climate change projections.* Climate Dynamics.
    doi:10.1007/s00382-021-05847-0 ✅
  - Baño-Medina, J., Manzanas, R., Gutiérrez, J. M. (2020). *Configuration and intercomparison of deep learning
    neural models for statistical downscaling.* Geoscientific Model Development 13, 2109–2124.
    doi:10.5194/gmd-13-2109-2020 ✅
  - Complementa a Doury et al. (2023), ya analizado (`docs/referencias/climate_model_emulator.pdf`): entrenado solo con el pasado,
    el emulador capta el 30 % del calentamiento.
- **Uso:** respalda (1) predecir el **residuo sobre una base que sigue al GFS** (`--sobre gfs`), (2) validar en F3,
  el bloque más seco, y (3) el peso por recencia (`--vida-media`). Al probar cualquier modelo nuevo, revisar
  siempre la **RH media predicha para julio y agosto** en el test (referencia: #3 = 54.09 / 59.18 %). Si un modelo
  "vuelve" hacia la humedad del train, desconfiar aunque gane en CV.
- **Confirmado en nuestros datos:** T3c (quitar el ridge entrenado con el pasado como entrada) ganó +0.011 en F3,
  el bloque más seco. Es la evidencia propia que conviene citar junto a estos artículos en el reporte.

### P6 · Respaldo teórico del juez ponderado (ya implementado)

- **Referencia:** Sugiyama, M., Krauledat, M., Müller, K.-R. (2007). *Covariate shift adaptation by importance
  weighted cross validation.* Journal of Machine Learning Research 8, 985–1005. ⚠️
- **Uso:** es la base de `datos.pesos_iw()` y `score(w=)` (Plan v4, A1). No requiere trabajo: **citarlo** en el
  reporte. Recordatorio del registro: el juez ponderado no explicó la caída en julio, así que queda solo como reporte.

### P7 · Salida auxiliar de relieve en la U-Net (prioridad baja)

- **Referencia:** Sha, Y., Gagne II, D. J., West, G., Stull, R. (2020). *Deep-learning-based gridded downscaling of
  surface meteorological variables in complex terrain. Part I: Daily maximum and minimum 2-m temperature.*
  Journal of Applied Meteorology and Climatology 59, 2057–2073. doi:10.1175/JAMC-D-20-0057.1 ✅
- **Idea del artículo:** una U-Net baja la temperatura de 0.25° a 4 km (nuestra misma escala). La variante
  **UNet-AE** agrega una salida que reconstruye la elevación de alta resolución y mejora más de 10 % el MAE
  **al transferir a regiones no vistas**.
- **Por qué es prioridad baja:** el beneficio principal es la transferencia de dominio, y nosotros predecimos
  siempre el mismo dominio. Además, nuestra red ya recibe el DEM como entrada y podría copiarlo por las
  conexiones internas, así que la tarea auxiliar sería trivial. Solo tendría sentido si la salida auxiliar
  **no** está en la entrada (por ejemplo, la climatología de velocidad del viento WRF por píxel, calculada solo
  con el train del contexto) y entra con un peso λ chico (0.05–0.1) en `perdida()`.
- **Costo:** medio (cambiar `UNet.sal`, la pérdida y `preparar`). Hacerlo solo si P1–P3 ya están cerrados.

### P8 · Pérdidas para extremos (solo producto o miembro de la mezcla)

- **Referencia:** Lopez-Gomez, I., McGovern, A., Agrawal, S., Hickey, J. (2023). *Global extreme heat forecasting
  using neural weather models.* Artificial Intelligence for the Earth Systems 2, e220035.
  doi:10.1175/AIES-D-22-0035.1 · arXiv:2205.10972 ✅
- **Idea:** pérdidas exponenciales que dan más peso a los extremos. Mejoran las olas de calor sin perder en lo
  moderado.
- **Advertencia:** con RMSE puede **bajar** el score (sección 5). Solo como (a) modelo separado de **alertas de
  viento** en el producto, o (b) miembro de la mezcla que pase el punto 3 del protocolo. Nunca reemplazar la pérdida
  del modelo principal.

### Descartados por la bibliografía (no hacer)

- **GAN o difusión para el score.** Kurinchi-Vendhan, R., et al. (2021). *WiSoSuper: Benchmarking
  super-resolution methods on wind and solar data.* arXiv:2109.08770 ⚠️. Las CNN ganan a las GAN en MSE; las
  GAN dan mapas más realistas pero con más error. Coincide con la ficha "GAN Suiza" del plan.
- **Capas con restricciones físicas.** Harder, P., et al. (2023). *Hard-constrained deep learning for climate
  downscaling.* Journal of Machine Learning Research 24 ⚠️. Fuerzan, por ejemplo, la conservación de la media
  gruesa. El WRF no conserva la media del GFS, así que no aplica. El recorte de RH a [0, 100] ya se hace después.

---

## 7. Resumen del backlog

| Prioridad | Ficha | Tipo | Costo | Ataca | Estado |
|---|---|---|---|---|---|
| 1 | P1 Análogos (miembro diverso, **no** como entrada) | Experimento | Bajo | Diversidad, D10, V1 | **Hecho: no suma** (mezcla 0.4966 contra 0.4977). U-Net sobre análogos descartada por Angelo |
| 2 | P2 Selección de Caruana en m10 | Experimento | Muy bajo | Sobreajuste de la mezcla (ya son 4–5 miembros) | **Hecho: mismo score que el símplex**; sirve para podar el #3 (−64 MB) |
| 3 | P3 Determinismo del notebook | Ingeniería | Bajo | V6, reproducibilidad | Pendiente, al congelar (Angelo) |
| 4 | P4 Veldkamp, Schulz y Lerch | Reporte | – | Justificación | Pendiente de citar |
| 5 | P5 Baño-Medina (extrapolación) | Reporte y chequeo | – | Test más seco | Chequeo de RH siempre |
| 6 | P6 Sugiyama (IWCV) | Reporte | – | – | Pendiente de citar |
| 7 | P7 Salida auxiliar (Sha) | Experimento | Medio | Generalización | Solo si sobra tiempo |
| 8 | P8 Pérdidas de extremos | Producto o miembro | Medio | V2 | Solo producto |
| 1b | 8.4 Suavizado temporal | Post-proceso | Muy bajo | Varianza | **En curso** (cola G: `m7 --pred-todas` + `m_suavizado.py`) |
| 2b | 8.2 Forzamiento térmico del día | Experimento | Bajo | V, U a las 21 UTC | **Descartada**: F2 −0.017. Las entradas constantes por día dejan que la red memorice días |
| 3b | 8.3 GFS de las 00 UTC | Experimento | Bajo | Todas | **Descartada** por Angelo (R04 y `rc_sec` no ayudaron) |
| 9 | 8.5 Pseudo-etiquetas | Experimento | Alto | Cambio de distribución | **Descartada** por Angelo (la brecha CV → LB ya se cerró) |

> **Siguiente paso (29-11, después de la sub #6, LB 0.50479):** el plan priorizado para la sub #7 en adelante, que
> integra el código de Sophia (`feat/soph`: Optuna, pérdida de velocidad y dirección, DenseLoss, mezcla por zona
> y hora), está en **`docs/modelo/plan_sub7.md`**. Empezar por ahí.

Las filas "b" vienen de la sección 8 (ideas propias). Intercalarlas con las fichas según el costo: 8.4 y P2 son
casi gratis y van primero.

**Libres para Mauricio o Sophia** (Angelo ya tiene P1–P3 y la cola E): **8.4 suavizado temporal** (solo necesita los
OOF de todas las horas de T3c), **8.2 forzamiento térmico** (feature nueva en `datos.py`, eje tiempo) y **8.3 GFS
de las 00 UTC**. Las tres apuntan a V, que es el cuello de botella actual.

Al terminar una ficha, actualiza su **Estado** en esta tabla y deja el detalle en `registor.md`.

## 8. Ideas propias (no bibliográficas) para cerrar la brecha con el primer puesto

### 8.1 Presupuesto de error: dónde rinde cada mejora

Score = 1 − ¼ Σ_v RMSE_v / c_v. Con los RMSE de F3 de **T3c** (RH 8.85, T 0.828, U 1.543, V 1.471), que dan
1 − 0.5077 = 0.4923, igual al F3 registrado (0.4924):

| Variable | RMSE/c actual (antes, #3) | +score por bajar el RMSE en… | +score por bajar el RMSE 5 % |
|---|---|---|---|
| RH | 0.349 (0.367) | 1 % de RH → +0.0099 | +0.0044 |
| T | 0.401 (0.420) | 0.1 K → +0.0121 | +0.0050 |
| U | 0.576 (0.595) | 0.1 m/s → +0.0093 | +0.0072 |
| **V** | **0.705 (0.710)** | 0.1 m/s → +0.0120 | **+0.0088** |

- B3 y T3c mejoraron sobre todo RH, T y U. **V casi no se movió (0.710 → 0.705)** y es ahora el 35 % de la
  pérdida. Es el cuello de botella.
- Un 5 % menos de error en las cuatro variables suma ~+0.025. No sabemos cuánto falta para el primer puesto:
  la sub #5 quedó 23.ª con 0.49564. **Pegar el top del leaderboard actual en `registor.md`** para fijar la meta.
- **V es la variable más rentable.** El Callejón de Huaylas va de NNO a SSE, así que **V es casi la componente a lo
  largo del valle**: son los vientos de valle y montaña, con su peor hora a las 21 UTC (V4).

### 8.2 Idea A · Indicadores del forzamiento térmico del día (para V y U)

- **Física:** el viento de valle de la tarde depende de cuánto se calienta el terreno (sol y nubes). El GFS de
  entrada no trae radiación ni nubes, pero hay **indicadores** dentro de la data oficial:
  - la amplitud térmica del GFS en el día (T máx − T mín de las horas 00–23 UTC de ese día);
  - la RH media del día (más nubes → menos calentamiento);
  - el contraste térmico entre las celdas GFS de la costa y las de la sierra o la selva, con el GFS crudo 17×13.
- **Es legal:** `test.npz` trae las 24 horas de cada día, y usar horas futuras del GFS **no es fuga**
  (contexto, sección 5).
- **Implementación:** una feature nueva `forzamiento_dia` en `datos._feature()`. Usa solo el GFS, sin `Y`, así
  que puede ir ahí. Son 3 a 5 escalares por hora difundidos a 70×35, normalizados por `pedir()`. Manejar los días
  con horas faltantes usando las horas disponibles.
- **Diferencia con lo ya probado:** R04 (`secuencia_dia`) iba en el ridge por píxel y sobreajustó (~120 muestras
  por ridge), y R16 agregaba 24 canales de historia. Esto son **pocos escalares con sentido físico, dentro de la U-Net**.
- **Experimento:** **T3c** + `--feats …,forzamiento_dia` (comando de la sección 2), semillas 0–2, F2/F3. Mirar en
  especial V a las 18 y 21 UTC.
- **Ojo con el solapamiento:** el contraste costa–sierra ya podría estar aprendiéndolo el codificador del GFS 17×13
  (`--gfs17`) y la cola E prueba `e_ctx` (medias del GFS de la hora). La amplitud térmica y la RH media **del día
  completo** siguen siendo información nueva, porque la red solo ve t−2..t+2. Empezar por esas dos.

### 8.3 Idea B · Condición inicial del WRF (GFS de las 00 UTC del día)

- **Física:** el WRF se reinicia cada día a las 00 UTC desde el GFS. El WRF de la hora h depende del **estado
  inicial** (GFS de 00 UTC) más h horas de evolución. Hoy la red ve t−2..t+2 y la hora, pero no el estado inicial.
- **Implementación:** feature `gfs_00utc` con los 4 canales del GFS interpolado de las 00 UTC de ese día (ya se
  calcula dentro de `secuencia_dia()` como `sec_00utc_*`; separarlos), junto con `--lead`.
- **Experimento:** igual que la Idea A, como ablación separada (una feature por vez).

### 8.4 Idea C · Suavizado temporal de la predicción (post-proceso, sin reentrenar)

- **Razón:** cada hora se predice por separado, pero el residuo (WRF − GFS) es suave en el tiempo. Promediar con
  las horas vecinas reduce varianza. `test.npz` trae todas las horas, así que se pueden predecir t−1 y t+1.
- **Implementación:** P'(t) = (1 − 2a)·P(t) + a·[P(t−1) + P(t+1)], aplicado **al residuo** (P − GFS_interp) y por
  variable. Elegir a ∈ {0, 0.05, …, 0.3} en F2 y medir en F3, y al revés. No cruzar las 00 UTC (reinicio del WRF:
  ahí el residuo salta).
- **Requisito:** OOF del modelo en **todas** las horas, no solo las evaluadas: `pedir(..., solo_eval=False)` en la
  validación.
- **Costo:** muy bajo. Es lo más barato de esta sección.

### 8.5 Idea D · Auto-entrenamiento con el test (pseudo-etiquetas), con cautela

- **Razón:** la brecha principal es el **cambio de distribución** hacia julio (CV +0.022 → LB +0.012 en el #3).
  Las pseudo-etiquetas son una técnica común en Kaggle para adaptarse al test usando solo sus entradas.
- **Es legal:** usa solo `X` del test (data oficial) y predicciones propias; es reproducible desde el notebook.
- **Implementación:** (1) predecir el test con el ensamble final; (2) reentrenar la U-Net con train + test
  pseudo-etiquetado, con un peso de 0.3 a 0.5 en las muestras del test; (3) predecir de nuevo.
- **Validación honesta (obligatoria):** simular con F3 como "test". Pseudo-etiquetar F3 con un modelo entrenado
  sin F3, reentrenar y medir en F3. Aceptar solo si gana en F3 y en F2 (haciendo lo mismo con F2).
- **Riesgo:** refuerza los sesgos del modelo (V2, V3). Probarlo al final y solo si sobra tiempo de GPU. Después de
  T3c la brecha CV → LB se cerró (sub #5: +0.0081 contra +0.0088), así que esta idea perdió urgencia.
- Nota: la U-Net usa `GroupNorm`, no `BatchNorm`, así que la adaptación de estadísticos de normalización
  (AdaBN) **no aplica**.

### 8.6 Selección de las 2 submissions finales

- El privado es ~70 % de los días del test. Elegir (a) **la mejor mezcla en CV** y (b) **una distinta** (por ejemplo
  con otras bases o sin el miembro más arriesgado), no dos casi iguales. La sub #4 mostró que la diversidad rinde
  más en el test que en la CV.

## 9. Fuentes verificadas

- Veldkamp et al. 2021: <https://arxiv.org/abs/2007.04005> · <https://www.knmi.nl/research/publications/statistical-postprocessing-of-wind-speed-forecasts-using-convolutional-neural-networks>
- Sha et al. 2020: <https://impacts.ucar.edu/en/publications/deep-learning-based-gridded-downscaling-of-surface-meteorological-4/>
- Lopez-Gomez et al. 2023: <https://arxiv.org/abs/2205.10972>
- Baño-Medina et al. 2020 y 2021: citados con DOI en las referencias de Doury et al. (2023), `docs/referencias/climate_model_emulator.pdf`
