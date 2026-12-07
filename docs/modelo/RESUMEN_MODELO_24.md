# Resumen del modelo vigente (#24) · hiperparámetros, semillas, notebook, artículo base y veredicto

> 6-dic-2026. Resume una revisión del modelo hecha sobre el código y los registros del repo. Cada cifra lleva su ruta.
> Las cifras del análisis salen de `experiments/logs/pipeline_punta_a_punta_humo.txt` (salida del notebook) y las de
> repetibilidad de `experiments/logs/r1_determinismo.txt`.

## 1. En pocas palabras

- El mejor envío es el **#24** (LB público **0.52100**, `docs/modelo/HISTORIAL_LB.md`): 16 miembros globales mezclados
  por variable, más una mezcla propia a las 00 UTC, especialistas a las 03 UTC y correcciones de sesgo de jul–ago.
- El producto usa un solo miembro, **t3c** (una U-Net que corrige el GFS), con 5 semillas (`models/f_t3c_s0..4.pt`).
- Nuevo: `train/pipeline_punta_a_punta.ipynb` recorre todo, de la data oficial al análisis, y entrena t3c desde cero.
- Hallazgo: con el código actual, **la misma semilla no da el mismo modelo en la GPU**; con el modo estricto de
  PyTorch, sí.

## 2. Hiperparámetros y funciones de activación de t3c

Receta: `--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16
--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo` (`train/kaggle_cola.ipynb`, variable `T3C`;
`app/nucleo.py`). El código es `experiments/m7_unet_residual.py`.

| Parte | Valor | Dónde |
|---|---|---|
| Entrada | 37 canales por píxel: GFS interpolado en t−2…t+2 (20), altura (1), seno y coseno de la hora (2), 8 descriptores del relieve, viento-relieve (2), abrigo (2) y coordenadas (2). Además, el GFS completo de 17×13 (20 canales) | `experiments/datos.py` → `pedir()` |
| Objetivo | El **residuo** WRF − GFS(t), escalado por su desviación en el train. Predicción = GFS(t) + residuo, con recorte físico | `m7` → `preparar()`, `predecir()` |
| Red | U-Net residual de 48 / 96 / 192 canales, dos bajadas de resolución | `m7:114` (`UNet`) |
| Bloque | Conv 3×3 → GroupNorm(8) → **GELU** → Dropout2d → Conv 3×3 → GroupNorm(8), más un atajo y otra **GELU** | `m7:56` (`Bloque`) |
| Activación | **GELU** en todas las capas ocultas (una versión suave de ReLU: deja pasar lo positivo y apaga lo negativo poco a poco). La salida es **lineal e iniciada en cero**: la red arranca copiando el GFS | `m7:163` |
| Codificador del GFS 17×13 | Conv 3×3 (20→32) → GELU → Conv 3×3 (32→32) → GELU → Conv 1×1 (32→16), llevado a 70×35 con la interpolación bilineal fija | `UNet.enc17` |
| Mapa estático aprendido | 8 canales propios de cada píxel, iniciados en cero | `--static 8` |
| Dropout | 0.3, solo en los 3 bloques del cuello | `--drop` |
| Optimizador | AdamW (Adam con *weight decay*, que frena los pesos grandes), tasa máxima 2e-3, weight decay 0.05 | `m7:706` |
| Calendario | OneCycle: sube la tasa el primer 10 % de los pasos y luego la baja | `m7:708` |
| Lote y épocas | 16 horas por lote · 25 épocas fijas (sin early stopping) | `--lote`, `--epocas` |
| Estabilidad | Recorte del gradiente a norma 1.0 · EMA 0.999 (promedio móvil de los pesos) | `m7:712`, `entrenar()` |
| Pérdida | Σ_v RMSE_v / c_v, la misma fórmula del score oficial | `m7:441` (`perdida`) |
| Tamaño | 3,211,908 parámetros (~12.8 MB en float32) | `experiments/logs/pipeline_punta_a_punta_humo.txt` |

**Cómo se eligieron.** Por pruebas sucesivas con el juez fijo. Las 25 épocas le ganaron a 20 y a 30 (registro, sección
«A3»). Optuna (búsqueda automática de hiperparámetros) probó 30 configuraciones en F3 y la de t3c salió primera
(registro, sección «Optuna sobre T3c»). Todo en `docs/modelo/registor.md`.

**El resto del ensamble** (`submissions/sub_24.json`):
- FNO (red que mezcla el mapa entero por frecuencias): 32 canales, 12×10 modos, 4 capas, GELU (`m7 --fno 32,12,10,4`).
- Ridge M1 (regresión lineal penalizada) por hora y píxel, GFS t−2…t+2, λ = 10 para RH y T y 100 para U y V
  (`experiments/m2_ridge_oof.py`).
- Núcleos lineales sobre las 4×4 o 6×6 celdas GFS vecinas, por píxel, variable y hora, con más peso a los últimos 25 días
  (`experiments/m12_nucleo_horas24.py`).
- Mezcla: pesos ≥ 0 que suman 1 por variable, ajustados en F2+F3 (`experiments/m10_ensamble.py:56`).

## 3. Semillas y repetibilidad

**Cómo se fijan hoy** (`m7:669–670` y `m7:709`): con cada semilla se fija el azar de PyTorch y de NumPy, se activa
`cudnn.deterministic`, se apaga `cudnn.benchmark` y el orden de los lotes sale de un generador propio sembrado con esa
semilla. La semilla decide los pesos iniciales, el dropout y el orden de los lotes. El producto promedia 5 semillas y el
envío de t3c, 10.

**Prueba** (`experiments/r1_determinismo.py`: t3c, 1 época sobre el train de F2, dos veces con la semilla 0, RTX 3050):

| Modo | Diferencia entre las dos corridas | Tiempo por época |
|---|---|---|
| Código actual | máx 0.35, media 0.013 (unidades de cada variable): **distintas** | 11–13 s |
| Estricto: `CUBLAS_WORKSPACE_CONFIG=:4096:8` + `torch.use_deterministic_algorithms(True)` | 0: **idénticas** | 12–13 s |

Fuente: `experiments/logs/r1_determinismo.txt`. En el modo actual, el tamaño de la diferencia cambia de una corrida a
otra. Esto explica por qué la misma configuración dio F3 0.4909 y luego 0.4924 (`registor.md`, sección
8.4). Era el pendiente P3 de `docs/modelo/mejoras_bibliografia.md`.

**Pendiente:** el notebook nuevo ya usa el modo estricto, pero `m7_unet_residual.py` no. Hay que agregar 2 líneas
para que las corridas de `m7` también se repitan. Entre GPU distintas (T4 de Kaggle frente a una RTX) puede quedar una
diferencia mínima **[POR VERIFICAR]**.

## 4. Notebook de punta a punta

`train/pipeline_punta_a_punta.ipynb` tiene 11 fases: entorno y semillas → ingesta → auditoría → juez → features →
modelo → validación cruzada → entrenamiento final y `submission.csv` → ensamble #24 → análisis → producto.

- Llama al código del repo, no lo reescribe: lo que se analiza es lo mismo que se envió.
- Modos: `humo` (~2.5 min, solo comprueba que corre), `rapido` (~15 min) y `completo` (~1.5 h). Los dos últimos tiempos
  son **[estimados]** a partir de 11.5–14 s por época en una RTX 3050. Se elige con `MODO` o con la variable de entorno
  `SYNERGIA_MODO`.
- Salidas en `train/salidas/` (git la ignora). No toca `models/` ni `submissions/`.
- En Kaggle clona la rama `feat/mau-sophi`: tiene que estar subida y pública. Sin `experiments/oof/`, la fase del
  ensamble se salta.

**Controles que pasó** (corrida `humo` del 6-dic, `experiments/logs/pipeline_punta_a_punta_humo.txt`):
- El ridge M1 da F3 = 0.4107, igual que el registro (R05).
- La mezcla global del #24, rearmada desde las predicciones guardadas, da F2 0.5144 y F3 0.5023, igual que
  `submissions/sub_24.json`, con los mismos pesos (diferencia máxima 0.0000).
- La misma semilla dos veces da mapas idénticos.
- El producto (5 semillas) frente al t3c del envío (10 semillas): correlación de 0.996 a 0.9996.

**No hace:** reentrenar los otros 15 miembros, la mezcla de las 00 UTC ni el α de las 03 UTC. Sus comandos están en
`experiments/colas/armar_24.sh`.

## 5. Qué muestra el análisis (F2 + F3, junio de 2024)

Fuente de toda la sección: `experiments/logs/pipeline_punta_a_punta_humo.txt`.

| Modelo | CV (media F2, F3) | RMSE RH (%) | RMSE T (K) | RMSE U (m/s) | RMSE V (m/s) |
|---|---|---|---|---|---|
| Climatología | 0.108 | 23.9 | 2.00 | 2.21 | 1.82 |
| GFS interpolado | −0.128 | 16.3 | 3.62 | 2.49 | 2.48 |
| Ridge M1 | 0.413 | 10.6 | 1.05 | 1.75 | 1.60 |
| t3c (5 semillas) | 0.495 | 8.74 | 0.86 | 1.55 | 1.43 |
| Mezcla global #24 | 0.508 | 8.54 | 0.82 | 1.51 | 1.40 |

- **El GFS solo es peor que la climatología** (score negativo): sobre todo por la temperatura, porque a 27 km no ve el
  relieve.
- **Semillas:** una sola da entre 0.468 y 0.481; el promedio de 5 llega a 0.496 en F2 y 0.494 en F3.
- **Por hora:** en la mezcla global, la mejor es la de 00 UTC (0.802), cuando el WRF arranca desde el GFS, y la peor la
  de 21 UTC (0.445). A las 00 UTC, t3c sola (0.824) le gana a la mezcla: por eso el #24 tiene una mezcla propia a esa hora.
- **Viento fuerte:** el modelo lo achica. Con viento real de 8–10 m/s predice 2.1 m/s menos, y sobre 10 m/s, 3.7 m/s
  menos (1.2 % de los píxeles·hora). El GFS se queda 6.5 y 9.6 m/s corto.
- **Zonas piloto (RMSE de U):** Yungay 1.14 m/s, Marcará 1.45 y Carhuaz 1.45, frente a 2.61 en Huaraz, donde el modelo
  acierta menos.
- **El test es otra estación:** la RH del GFS baja de 74.0 % en el train a 60.0 % en el test, y las horas de viento
  fuerte (sobre el percentil 75 del train) suben de 25.0 % a 39.5 %.

## 6. Cómo se construyó el modelo (el proceso)

1. **Primero el juez, después los modelos:** validación por bloques de tiempo (F1, F2, F3) con 24 h de embargo y la
   métrica oficial en un solo módulo (`experiments/datos.py`).
2. **Líneas base simples** (climatología, GFS, ridge) para saber cuánto vale cada mejora.
3. **Corregir una base física** en vez de predecir el WRF desde cero: la red aprende solo lo que le falta al GFS.
4. **Reglas escritas antes de correr** cada prueba (umbral, folds que no pueden empeorar). Así se evita elegir con el
   resultado a la vista.
5. **Diversidad antes que complejidad:** U-Net, FNO y núcleos lineales se equivocan distinto; promediarlos rinde más que
   una red más grande.
6. **Los sesgos de la estación seca** no se ven en junio: solo se aceptaron con apoyo independiente (constantes oficiales
   o un patrón que se repite en mayo y junio) y confirmados en el LB (`docs/modelo/MODELO_17.md`).

## 7. Relación con el artículo base del reto

Carhuancho, C., Villanueva, E., Yarlequé, C., Principe, R. E. y Castromonte, M. (2025). *Generating high-resolution
climate data in the Andes using artificial intelligence: A lightweight alternative to the WRF model.* Artificial
Intelligence in Geosciences 6, 100143. doi:10.1016/j.aiig.2025.100143. PDF: ver `docs/referencias/papers/README.md` (archivo 00, sin versionar).

**Resumen del artículo.** Proponen una IA liviana que reemplace al WRF sobre la Cordillera Blanca para RH, T, U y V, con
menos costo de cómputo y que mejora con más datos. Es la misma tarea y la misma fuente de datos del reto: GFS de 17×13 y
WRF de 70×35 a 3 km. Su modelo tiene dos ramas: una ConvLSTM (red recurrente con convoluciones) para el GFS y una CNN
para el relieve (p. 6).

| | Artículo | SynergIA |
|---|---|---|
| Tarea | Desde el GFS de t−2, t−1 y t, predecir t, t+1 y t+2 (p. 4) | Corregir el GFS de cada hora con la ventana t−2…t+2 |
| Hiperparámetros | 8–16 filtros, Adam con tasa ≈ 0.010, lote 64, sin dropout (Tabla 6, p. 9) | 48–192 canales, AdamW 2e-3, weight decay 0.05, dropout 0.3, EMA 0.999 |
| Pérdida | MSE (p. 12) | Σ RMSE_v / c_v (la métrica oficial) |
| Validación | 6 días de train y 1 de validación para elegir variables; 50 y 100 corridas (pp. 7–8) | Bloques de 15 días con 24 h de embargo |

**Sus conclusiones y trabajos futuros (pp. 12–13), frente a lo que hicimos:**

| Proponen o concluyen | SynergIA |
|---|---|
| Eficiencia para uso en tiempo real | El núcleo del producto da 72 h con 5 semillas en 6.3 s en CPU (`experiments/logs/p3_latencia.txt`) |
| El error crece con el horizonte | No extrapolamos en el tiempo: corregimos hora a hora. En el producto, el error a futuro es el del pronóstico GFS, no medido **[POR VERIFICAR]** |
| Mejorar en relieve complejo (su región R2) | Igual aquí: el viento es el 63 % del error (`MODELO_17.md` §5) y Huaraz es la zona peor |
| Mecanismos de atención | Se probó atención en la U-Net (A1): +0.0001 / +0.0000, no entró (`registor.md`). La FNO sí entró |
| Más datos y otras estaciones | Es nuestro límite principal (test en estación seca): recencia, correcciones de sesgo y aviso «fuera de temporada» en el producto |
| Pérdida ponderada por subregión | La pérdida ya pondera por variable. El especialista de la vertiente oeste, el peso a vientos raros y los pesos por régimen no pasaron el juez (`registor.md`) |
| Diferencia de relieve GFS vs WRF, no evaluada | Es una feature (`desnivel_subcelda`) y una corrección de T por altura de −0.1 K/km (+0.0006 en el LB, `MODELO_17.md` §2) |
| Sin corrección de sesgo; proponen híbridos | Nuestro pipeline es híbrido: ridge, núcleos lineales, red residual y correcciones de sesgo |
| Modelo portátil para computadoras modestas | Núcleo congelado sin `data/`, 5 pesos de ~14 MB (`models/README.md`) |

**Ojo con su Tabla 7 (p. 9):** la columna «T» trae valores de 9 a 20 y la «RH» de 0.2 a 1.9. Parecen intercambiadas: un
RMSE de 13 tiene sentido en % de RH, no en K **[POR VERIFICAR con los autores]**. Además usan otra partición, así que sus
RMSE no se comparan con los de este juez.

## 8. Veredicto y pendientes

- **Modelo:** sólido y con validación honesta. El ensamblado está agotado: de las iteraciones 152 a 180, ninguna de las
  medidas pasó y la 179 quedó sin medir (`registor.md`). Además, el #25 y el #26 mejoraron la validación pero bajaron el
  LB (`HISTORIAL_LB.md`).
- **Selección final (recomendación):** #24 (mejor LB público) + #26 (mejor validación), como cobertura frente al LB
  privado (~70 % de los días).
- **Riesgo abierto [POR VERIFICAR]:** no hay registro de una respuesta de la organización sobre usar el GFS de t+1 y t+2.
  El plan decía que, sin autorización escrita al 6-dic, la segunda final pasaba a ser `seguro_sin_futuro`
  (`registor.md:508`). Hay que confirmarlo antes del cierre del 8-dic.
- **Reproducibilidad (10 puntos de la rúbrica):** `train/submission_notebook.ipynb`, el entregable, todavía reproduce el
  #9 y apunta a la rama `feat/angelo`. Falta actualizarlo al #24 (o declarar qué se reproduce y publicar las OOF y los
  pesos) y activar el modo estricto en `m7_unet_residual.py`.
- **Producto:** usar solo t3c (CV 0.495 frente a 0.508 de la mezcla global) es un buen compromiso de simplicidad y
  latencia. Pero el modelo achica el viento fuerte: el semáforo puede quedarse corto justo en las tardes ventosas. Hay que
  decirlo en la interfaz o calibrar los umbrales (hoy ilustrativos, D2).
