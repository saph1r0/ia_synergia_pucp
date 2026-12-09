# Nuestro aporte frente al artículo base: cordillera (R2), relieve, arranque del WRF y viento

> 6-dic-2026. Todas las cifras salen de `experiments/a12_aporte_r2_viento.py` → `experiments/logs/a12_aporte_r2_viento.txt`
> (solo lectura: data oficial y predicciones fuera de muestra ya guardadas; no entrena nada). Las secciones 4b–4d (7-dic)
> salen de `experiments/a13_ablacion_regiones.py` y `experiments/p7_confianza_cortes.py`; la ablación de §4d sí entrenó (A13).
> Artículo: Carhuancho et al. (2025), *Artificial Intelligence in Geosciences* 6, 100143 (PDF: `docs/referencias/papers/README.md`, archivo 00).

**Términos.** *RMSE*: error típico, en las unidades de la variable. *Error vectorial del viento*: cuánto se equivoca la
flecha del viento (dirección y fuerza juntas), en m/s. *Fuera de muestra*: medido en días que el modelo no vio al
entrenar. *Semillas*: 5 copias del mismo modelo entrenadas con distinto azar; el producto promedia las 5. *FFWI*: índice
de Fosberg que combina humedad, temperatura y viento en un número de «qué tan fácil se escapa un fuego».

## 1. Qué dice el artículo

- Divide el dominio en **R1** (oeste, costa árida), **R2** (centro, cordillera) y **R3** (este, influencia amazónica).
- R2 tiene el mayor error, «particularmente en los componentes del viento» (p. 9, Tabla 7: RMSE de U en test, paso t:
  R1 1.40 · **R2 2.61** · R3 1.72 m/s).
- Agregar la altura ayudó en R1 y R3 pero **empeoró R2** (p. 8). Proponen trabajo futuro para el relieve abrupto (p. 11).
- No da ninguna medida de incertidumbre: solo valores puntuales.

## 2. Dónde trabajamos

Las regiones del artículo no tienen máscara publicada. Las aproximamos por el relieve: R1 = al oeste de la cresta de la
Cordillera Negra, R2 = entre esa cresta y la divisoria de la Cordillera Blanca, R3 = al este de la divisoria **[APROXIMACIÓN]**.
Las **cuatro zonas del producto (Marcará, Carhuaz, Yungay y Huaraz) caen enteras en R2**.

## 3. Lo que medimos (junio de 2024, fuera de muestra)

### 3.1 En R2 el modelo corrige mucho al GFS (sección A del log)

| Área | Viento (error vectorial) GFS → modelo | T GFS → modelo | RH GFS → modelo |
|---|---|---|---|
| R2 | 3.48 → 2.07 m/s (−40.5 %) | 3.83 → 0.75 K (−80.5 %) | 15.4 → 9.0 % (−41.6 %) |
| Zonas piloto (Marcará + Carhuaz + Yungay) | 3.39 → 1.93 m/s (−42.9 %) | **6.35 → 0.75 K (−88.1 %)** | 18.6 → 9.7 % (−47.7 %) |
| Huaraz | 4.94 → 3.08 m/s (−37.6 %) | 2.10 → 0.85 K | 17.7 → 11.1 % |
| Dominio | 3.51 → 2.04 m/s (−41.8 %) | 3.62 → 0.80 K | 16.3 → 8.4 % |

«Modelo» = paquete del envío #24. El miembro del producto (t3c, 5 semillas) queda cerca: en R2 da viento 2.14 m/s y
T 0.81 K. En R2 la corrección de T es la mayor de las tres regiones (−80.5 %, frente a −72.9 % en R1 y −78.5 % en R3).
Allí el GFS de 27 km promedia el fondo del valle con las cumbres. La ablación A13 (§4d) muestra que esa mejora **no**
depende de darle el relieve como entrada: la red la aprende igual sin él.

**Honestidad:** con nuestra aproximación, R2 **no** es la peor región para el viento en el día completo. Lo es R1, la
vertiente del Pacífico de la Cordillera Negra (U: R1 1.91 · R2 1.49 · R3 1.16 m/s), y ya lo era el GFS. Coincide
con `informe_D10_viento.md`. R2 pasa a ser la peor (casi empatada con R3) **en la tarde** (ver 3.2). Además, Huaraz es la
zona más difícil del producto. El artículo usa otra partición y otra tarea: sus RMSE no se comparan con los nuestros.

### 3.2 Relieve y arranque del WRF: lo que vieron los envíos #19 y #21 (sección B del log, 46 días)

El WRF arranca cada día a las 00 UTC (19 h de Lima) desde el GFS, interpolado al relieve de 3 km por su preprocesador
(WPS). Error vectorial del viento del #24 según cuánto se aparta cada celda de la altura media de su celda GFS de 27 km:

| Hora UTC (Lima) | GFS plano → abrupto | #24 plano → abrupto | Núcleo del arranque `n00` plano → abrupto |
|---|---|---|---|
| 00 (19 h) | 0.46 → 0.52 | 0.17 → 0.22 | 0.18 → 0.23 |
| 03 (22 h) | 2.96 → 3.52 | 1.79 → 2.19 | — |
| 18 (13 h) | 3.53 → 4.36 | 1.96 → 2.15 | — |
| 21 (16 h) | 4.08 → 4.87 | 2.45 → 2.42 | — |

- **Confirmado:** en el arranque, la interpolación aprendida tipo WPS (`n00`, en la mezcla de las 00 UTC desde el #22)
  baja a menos de la mitad el error del GFS, también en el relieve abrupto (0.52 → 0.23 m/s). Lo mismo explica el #21
  a las 03 UTC: el WRF todavía arrastra su arranque.
- **Pero** es un efecto de la noche (19 h y 22 h de Lima). En las horas de quema el error es 10 veces mayor, porque el WRF
  ya desarrolló sus propias brisas de valle y montaña. Además, el producto usa t3c sola, sin las mezclas por hora del #19
  y el #21. Esas mejoras suben el puntaje de Kaggle, pero no llegan al aviso de la tarde.
- **A las 16 h de Lima, el modelo quita la desventaja del relieve abrupto.** Baja el error del GFS un 50 % en el relieve
  abrupto (4.87 → 2.42) y un 40 % en el plano (4.08 → 2.45). En el GFS, el relieve abrupto sigue un 19 % peor.
- A las 21 UTC, R2 tiene 2.55 m/s, frente a R1 2.21 y R3 2.51: **en la hora crítica de las quemas, R2 es la región
  más difícil, como dice el artículo.**

### 3.3 El viento fuerte se queda corto (sección C del log)

Todos los modelos achican el viento fuerte. Con un WRF de 8–10 m/s, t3c predice 1.9 a 2.2 m/s menos; sobre 10 m/s,
3.0 a 3.9 m/s menos (el GFS, 6 a 10 m/s menos). Es lo que hace un modelo que minimiza el RMSE cuando no sabe *dónde*
exactamente soplará la ráfaga de la tarde. El 80 % del error del viento es de escala chica (`registor.md`, diagnóstico
del paquete 151): el GFS de 0.25° no lo resuelve. Por eso las 180 iteraciones no lograron bajarlo más.

## 4. El aporte de viento que sí funciona: confianza medida, no más RMSE

### 4.1 La dispersión entre semillas anticipa el error (secciones D y F del log)

Cuando las 5 semillas de t3c no se ponen de acuerdo, el promedio se equivoca más:

| Quintil de dispersión del viento | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| Error vectorial (m/s) | 1.02 | 1.56 | 1.87 | 2.26 | 3.18 |
| % de celdas·hora con error > 3 m/s | 1.6 | 4.8 | 8.5 | 13.9 | 28.1 |

Correlación de rangos entre dispersión y error: 0.50 en el viento y 0.52 en el FFWI.

**Validado fuera de muestra** (cortes fijados en un fold y medidos en el otro, F2 ↔ F3), en las horas de quema
(10–16 h de Lima), acierto del aviso de 2 niveles frente al WRF:

| Área | Confianza alta | Media | Baja |
|---|---|---|---|
| Zonas piloto (celdas) | **92.4 %** | 85.4 % | 80.5 % |
| Huaraz | 84.8 % | 75.2 % | 67.4 % |
| Dominio | 93.3 % | 87.7 % | 80.4 % |
| Zonas piloto, por zona y hora (como lo ve el producto) | 90.7 % (n = 86) | 80.8 % (n = 78) | 80.4 % (n = 97) |

**Por qué es el aporte:** el producto **ya** corre las 5 semillas (6.3 s en CPU, `experiments/logs/p3_latencia.txt`). La
confianza sale gratis, con **los mismos pesos** de Kaggle y sin datos externos. Es la «confianza» que el plan promete a la
municipalidad (`docs/producto/plan.md`, líneas 43–44) y que hoy ningún módulo de `app/` calcula. El artículo no tiene
nada equivalente. A nivel de zona, «media» y «baja» casi no se separan (n chico): conviene mostrar 2 clases a la
municipalidad («alta» y «revisar»).

### 4.2 Recalibrar el viento para el semáforo: ayuda a detectar rojos, pero con más falsas alarmas (sección E del log)

Se probó un mapeo de cuantiles de la velocidad, que estira la distribución del modelo hasta la del WRF por hora y región.
Se ajustó en un fold y se aplicó en el otro. La regla de aceptación se escribió antes de correr. En las 3 zonas piloto:

| | t3c | + mapeo del viento |
|---|---|---|
| Horas de peligro detectadas | 72.0 % | 77.0 % |
| Rojos detectados | 30.8 % | 50.8 % |
| Rojos falsos | 28.6 % | **50.0 %** |
| Acierto de 2 niveles, 10–16 h | 86.1 % | 85.5 % |

Pasa la regla escrita, pero la mitad de los rojos pasan a ser falsos. Esa regla no miraba las falsas alarmas y, para
generar confianza, importan. **Recomendación: no adoptarlo en el aviso al agricultor.** La variante que además recalibra
la RH no pasa (2 niveles: 84.9 %).

## 4b. Características de las zonas: relieve, piso altitudinal, vertiente, latitud y clima (7-dic)

Fuente: `experiments/a13_ablacion_regiones.py`, sección 1 → `experiments/logs/a13_ablacion_regiones.txt` (F2 + F3,
paquete #24 frente al GFS). Pisos de Pulgar Vidal por altura **[límites POR VERIFICAR]**. Clima = tercios de la RH media
del WRF (sin datos externos). **El dominio no tiene selva**: es costa (Chala y Yunga marítima) y sierra.

| Tipo de zona | Viento GFS → #24 (m/s) | T GFS → #24 (K) | Lectura |
|---|---|---|---|
| Chala (< 500 m, costa) | 2.67 → 1.70 | 2.05 → 0.52 | La más fácil: poco relieve |
| Yunga marítima (500–2300 m, oeste) | 3.83 → 2.19 | 3.75 → 1.02 | Vertiente del Pacífico: la peor en T |
| **Quechua (2300–3500 m)** | **3.85 → 2.25** | 3.84 → 0.82 | **El piso agrícola donde se quema es el peor en viento** |
| Suni (3500–4000 m) | 3.32 → 1.92 | 3.20 → 0.75 | |
| Puna (4000–4800 m) | 3.28 → 1.92 | 3.47 → 0.75 | |
| Janca (> 4800 m) | 3.51 → 1.98 | **5.07 → 0.76 (−85 %)** | Nevados: donde el GFS más se equivoca en T |
| Vertiente del Pacífico / del Atlántico | 3.97 → 2.28 / 2.67 → 1.61 | 3.81 → 0.86 / 3.32 → 0.71 | El oeste es más difícil (como en D10) |
| Latitud norte / centro / sur | 1.75 / **2.31** / 2.04 (#24) | | El centro (Callejón y Huaraz) es el más difícil |
| Clima seco / intermedio / húmedo | **2.40** / 1.89 / 1.79 (#24) | | **Las zonas secas, donde un fuego se escapa, son las peores en viento** |
| Relieve plano / medio / abrupto | 1.91 / 2.00 / 2.21 (#24) | −73 % / −76 % / **−81 %** | Donde el relieve es abrupto, el modelo corrige más la T |

**Lectura para el producto:** el aviso se emite donde el modelo tiene más trabajo: el piso Quechua, el clima seco, la
tarde y la región R2 del artículo. Aun así, baja el error del viento del GFS en 41–43 % en esos grupos. Por eso la
confianza por lectura (A8) no es un adorno: separa las lecturas fiables de las dudosas justo en esas condiciones.

**Para la expansión (latitud):** Arequipa está unos 6° más al sur, con costa desértica y un altiplano más extenso. El
dominio no tiene esos pisos con ese clima. Harder et al. (2025) ven que la orografía es lo que más falla al pasar a
una región nueva (§7.1). La ablación A13 (§4d) confirma que lo aprendido del relieve vive en los pesos, no en una
entrada que se pueda cambiar por el relieve de Arequipa.

## 4c. La confianza ya está en el producto (A8, 7-dic)

- **Regla** (`app/confianza.py`): dispersión del FFWI entre las 5 semillas, mediana por zona. Lectura **alta** si es
  menor que 0.941. Día **alto** si lo son 2 de las 3 lecturas de quema.
- **Cortes y aciertos** (`experiments/p7_confianza_cortes.py` → `experiments/logs/p7_confianza_cortes.txt`, cortes de una
  quincena aplicados en la otra): lectura alta **90.7 %** (n = 86), media 80.6 % (n = 175), sin confianza 83.9 %. Día
  alto 100 % (n = 24), medio 95.2 % (n = 63). Con 3 clases, media y baja no se separan (80.8 % y 80.4 %): por eso son 2.
- **En la temporada** (jul–ago, pesos del producto): la dispersión tiene la misma escala que en junio (mediana 1.31
  frente a 1.21), y 28.3 % de las lecturas quedan en alta (junio: 33 %). El corte se traslada.
- **Producto:** `app/producto.py` agrega `dispersion_ffwi` y `confianza` por lectura, `confianza` por distrito y el
  acierto histórico. `app/avisos.py` lo entrega a la interfaz. Los niveles no cambiaron: el aviso del 15-jul-2024 da las
  mismas lecturas que antes (0 diferencias). Ese día, las 3 zonas salen con confianza media.
- **Pruebas:** `test_A8_*` (27 rápidas pasan; las 2 lentas de A8 y la forma del núcleo, también).
- **Falta:** mostrarla en la interfaz (`output/diseno/v2/exploracion-ihc.html` todavía lee `prototipo/datos/semaforo.json`).

## 4d. ¿Ayuda el relieve en R2? Ablación A13 (7-dic)

**Ablación:** entrenar el mismo modelo quitándole una entrada para ver cuánto aportaba. Se probaron dos bloques:
- **Relieve:** altura, descriptores del terreno, viento contra la pendiente y abrigo.
- **Lugar:** coordenadas y un «mapa estático aprendido», que son 8 números propios de cada celda que la red ajusta al
  entrenar. Es la forma explícita de memorizar dónde está cada celda.

**Cómo se midió:**
- Receta de t3c, F2 y F3, 3 semillas, GPU local (`experiments/colas/cola_a13_ablacion.sh` → `experiments/logs/cola_a13_ablacion.txt`).
- Lectura con `experiments/a13_ablacion_regiones.py` → `experiments/logs/a13_ablacion_regiones.txt` (secciones 2 y 3).
- **Regla escrita antes de correr** (`registor.md`, A13): un efecto solo se afirma si los 6 pares (semilla × fold) dan el
  mismo signo.

| Variante | Puntaje CV F2 · F3 (más alto, mejor) | L del dominio (más bajo, mejor) | Cambio del error del viento |
|---|---|---|---|
| t3c completo (`ab_ref`) | 0.4879 · 0.4900 | 0.5111 | — |
| Sin relieve | 0.4953 · 0.4930 | 0.5058 | −0.022 m/s |
| Sin lugar | 0.4951 · 0.4896 | 0.5076 | −0.024 m/s |
| **Sin relieve ni lugar** | **0.4947 · 0.4967** | **0.5044** | −0.030 m/s |

Por tipo de zona (ΔL × 1000 frente a t3c completo; negativo = quitar la entrada **mejora**):

| Grupo | Sin relieve | Sin relieve ni lugar |
|---|---|---|
| Artículo R1 (Pacífico, Cordillera Negra) | −11.3 (6/6 mejora) | −11.4 (6/6) |
| **Artículo R2 (cordillera central)** | −3.3 (5 de 6) | **−7.2 (6/6)** |
| Artículo R3 (este) | −0.8 (mixto) | −1.1 (mixto) |
| Quechua (2300–3500 m) | −4.8 (5 de 6) | −5.9 (6/6) |
| Relieve abrupto | −4.4 (5 de 6) | −6.1 (6/6) |
| Zonas piloto | −0.3 (mixto, 3 y 3) | −4.0 (5 de 6) |
| Huaraz | −12.0 (mixto) | −11.4 (mixto) |

**Qué significa:**

1. **No hay ningún grupo de celdas donde quitar el relieve empeore** en los 6 pares.
   - En R2 va en la misma dirección que el artículo (la altura no ayudó en R2).
   - En nuestro caso pasa en casi todo el dominio, también en R1, donde al artículo sí le ayudó.
   - El relieve explícito nunca se había medido limpio en t3c: entró en R10 (27-nov) junto con otros cambios
     (`registor.md`, R09 → R10).
   - En la iteración I2 ya se había visto que «la red ya sobreajusta con `dem_abrigo` + `viento_relieve`».
2. **La red aprende el relieve sola.**
   - Sin altura ni coordenadas, t3c sigue corrigiendo al GFS igual o mejor (L 0.504).
   - **[HIPÓTESIS, no medida aquí]:** como el dominio es siempre la misma grilla, el WRF de entrenamiento ya trae la firma
     del relieve. La red ubica cada celda por el patrón del GFS y por los bordes de la imagen.
   - Por eso las ~2,900 horas de entrenamiento alcanzan para aprenderlo, y las entradas extra solo agregan sobreajuste.
3. **Para Arequipa, es una advertencia, no una ventaja.**
   - Lo aprendido del relieve está en los pesos, no en una entrada que se pueda cambiar por el relieve de otra región.
   - Hace falta un WRF de allá para entrenar, como ya decía `CLAUDE.md` §3. Coincide con Harder et al. (2025, §7.1).
   - La ablación «sin lugar» **no** prueba portabilidad: la red sigue sabiendo dónde está sin que se lo digamos.
4. **Viento:** los cambios son pequeños (−0.01 a −0.05 m/s). El relieve como entrada no es el cuello de botella del
   viento, así que se confirma que el aporte útil en viento es la confianza (§4).
5. **Producto:** el semáforo casi no cambia (sección 3 del log, celdas en horas de quema):
   - **Zonas piloto:** peligro detectado 80.6 → 79.9–81.4 % y acierto de 2 niveles 85.6 → 85.8–86.8 %. Pero los rojos
     falsos suben de 25.7 % a 29.5–33.8 % en las tres variantes.
   - **R2:** el acierto de 2 niveles va de 85.2 a 85.3–85.5 %.
   - **Conclusión:** no hay motivo para cambiar los pesos del producto. t3c completo es el que da menos rojos falsos en
     las zonas piloto.
6. **Kaggle (abierto, sin decidir):** «sin relieve ni lugar» sube el CV de t3c en +0.0068, con 3 semillas y 6 de 6 pares.
   - Es mucho más que las últimas ideas de mezcla (≤ +0.0003, `registor.md` 152–180).
   - **No está probado** en F1, con 5 semillas, ni como miembro de la mezcla del #24.
   - Las mejoras de validación de mayo–junio no movieron el LB público (#25 y #26).
   - Probarlo exige entrenar y subir a Kaggle: requiere confirmación (`CLAUDE.md` §0.3).

## 5. Cómo decirlo (pitch y reporte)

> «El artículo base encontró que la cordillera central (R2) es donde la IA más falla, sobre todo en el viento. Ahí
> construimos el producto: Marcará, Carhuaz y Yungay están en R2. En esa región, nuestro modelo baja el error del GFS un
> 40 % en el viento y un 80 % en la temperatura, y a las 4 de la tarde, la hora de las quemas, borra la desventaja del
> relieve abrupto. Además medimos cuándo confiar en él: si las 5 copias del modelo coinciden, el aviso acierta 91 de cada 100
> lecturas; si no coinciden, 81, y lo decimos.»

Límites que van con la frase: junio de 2024 (no el pico de quemas), contra una simulación (WRF) y no contra incendios
reales, umbrales FFWI de EE. UU. sin calibrar (D2) y regiones aproximadas. 91 y 81 = 90.7 % (n = 86) y 80.6 % (n = 175),
`experiments/logs/p7_confianza_cortes.txt`.

## 6. Próximos pasos (a decidir)

1. ~~Confianza en vivo en el producto~~ **Hecho el 7-dic** (§4c). Falta mostrarla en la interfaz.
2. ~~Ablación del relieve en R2~~ **Hecha el 7-dic** (§4d): el relieve como entrada no ayuda en R2 ni en casi ningún grupo.
3. **Modelo de Kaggle:** la única pista nueva es t3c «sin relieve ni lugar» (+0.0068 de CV con 3 semillas, §4d.6).
   Para usarla falta el control en F1, los finales de 5 semillas y probarla como miembro de la mezcla del #24. Son ~1 h
   de GPU **[ESTIMACIÓN]** y una subida a Kaggle; ambas cosas requieren confirmación.

## 7. Papers: nuevos y revisión de los que ya teníamos (7-dic)

Búsqueda del 7-dic. **Solo se leyeron resúmenes y fragmentos**, no los textos completos: cada fila dice qué se verificó.

### 7.1 Nuevos, y qué aportan

| Paper | Qué dice (verificado en el resumen o en fragmentos) | Qué nos aporta |
|---|---|---|
| Le Toumelin et al. (2023), *Emulating the adaptation of wind fields to complex terrain with deep-learning* (DEVINE), AIES ([HAL](https://hal-emse.ccsd.cnrs.fr/LJK-PS-SVH/hal-03930087v1)) · Le Toumelin et al. (2024), NPG 31:75 ([enlace](https://npg.copernicus.org/articles/31/75/2024/)) | Una CNN entrenada con simulaciones sobre **relieves sintéticos** reproduce cómo el relieve acelera el viento en las crestas y lo frena a sotavento. En 2024, primero corrigen el viento grande y después lo bajan de escala | Respalda la feature `viento_relieve`, que hace lo mismo con el viento del GFS y la pendiente. Y abre una vía para la **expansión a Arequipa**: aprender el efecto del relieve de forma que no dependa del lugar |
| Helbig et al. (2026), DEVINE mejorado, EGUsphere-2026-5871 ([preprint](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5871/egusphere-2026-5871.pdf)), en revisión | Agrega entradas que dependen de la dirección del viento y aumento de datos por rotación. Generaliza bien cuando **el relieve manda** sobre el flujo y **empeora cuando la atmósfera y el relieve interactúan** (una tormenta de viento de bajada: error absoluto medio de 5.6 m/s) | Explica nuestro 3.2: a las 16 h manda la brisa térmica de valle, no el relieve solo, y ahí el error es máximo. Ya estaba en `papers_2026.md`: **existe** |
| Harder et al. (2025), *Global applicability and location transferability of generative DL models for precipitation downscaling*, arXiv 2512.01400 ([enlace](https://arxiv.org/abs/2512.01400)) · RainShift (arXiv 2507.04930) | Con un corte por lugares (15 regiones), el modelo pierde hasta 46 % en regiones no vistas. **La orografía es la mayor fuente de fallas fuera de lo visto**. Los modelos de latitudes medias se trasladan mejor al trópico que al revés | Advertencia para Arequipa: el relieve que ayuda en el dominio puede ser lo que más se rompe al cambiar de región. Por eso medimos en A13 cuánto depende t3c de «memorizar el lugar». Ayuda a entender por qué el artículo vio que la altura empeoró R2 |
| González-Abad y Baño-Medina (2023), *Deep ensembles to improve uncertainty quantification of statistical downscaling models under climate change conditions*, arXiv 2305.00975 ([enlace](https://arxiv.org/abs/2305.00975)) | Varios entrenamientos del mismo modelo (*deep ensembles*) como forma simple de medir la incertidumbre de una bajada de escala | Respaldo directo de la confianza por semillas (A8): es la misma idea, aplicada aquí al aviso de quema |
| Haynes et al. (2023), *Creating and evaluating uncertainty estimates with neural networks for environmental-science applications*, AIES, doi:10.1175/AIES-D-22-0061.1 ([PDF](https://par.nsf.gov/servlets/purl/10401892)) | Cómo evaluar una incertidumbre: gráfico de dispersión frente a error, su razón (SSRAT) y la prueba de descarte | **Ya aplicado** en `experiments/logs/p7_confianza_cortes.txt`: SSRAT = 0.26 (las semillas coinciden más de lo que deberían: por eso se usan clases y no un «±»). Al descartar el 33 % más disperso, el RMSE del FFWI baja de 6.89 a 5.04 |
| SENAMHI, boletines semanales de condiciones para incendios en Áncash ([ejemplo](https://www.senamhi.gob.pe/load/file/03829SENA-21.pdf)) | En la sierra de Áncash, viento de 15–30 km/h con ráfagas de más de 45 km/h **por la tarde**. La humedad baja es el factor principal, con mención al Callejón de Huaylas | Confirma que la tarde es la hora crítica y que el producto mira las variables correctas. **No** da ráfagas: el modelo tampoco (§3 de `CLAUDE.md`) |
| SERFOR (presentación ante el Congreso, 2023, [PDF](https://www.congreso.gob.pe/Docs/comisiones2023/PueblosAndinos/files/sesiones/extraordinarias/01_se/expo_serfor_1ra_se_cpaaae_01_09_2023.pdf)) · IGP, R. Zubieta en [Andina](https://andina.pe/agencia/noticia-incendios-forestales-cual-es-causa-principal-y-como-prevenir-estas-emergencias-994231.aspx) | «El 98 % de los incendios forestales se deben al descontrol de las quemas agrícolas». Los incendios aumentan en la segunda mitad del año, sobre todo en la sierra, y **el sur del Perú tiene la mayor incidencia**. Recomienda gestionar la quema controlada, no solo prohibirla | Sustenta el problema, el mercado de expansión (sur: Arequipa) y el enfoque «riesgo + alternativas» frente a la prohibición. Citar con la fuente original **[POR VERIFICAR la cifra en el reporte de SERFOR]** |
| Pulgar Vidal (1941; reed. 1979), *Las ocho regiones naturales del Perú* | Reemplaza la división costa, sierra y selva por 8 pisos de altura. Quechua: 2300–3500 m (verificado en una fuente). Los otros límites varían según la edición | Lo usamos para leer el error por piso (A13). El dominio no tiene selva: Rupa-Rupa y Omagua quedan fuera. **[POR VERIFICAR los límites en la obra original]** |

### 7.2 Revisión de los que ya teníamos

| Paper (dónde está) | ¿Existe? | ¿Puede sumar ahora? |
|---|---|---|
| Carhuancho et al. (2025), el artículo base | Sí (PDF leído; enlace en `docs/referencias/papers/README.md`) | Ya se usa: R2, Tabla 7, la altura que empeora R2. **Ojo:** su resumen habla de regiones costa, montaña y selva, pero su R3 es la vertiente amazónica, no selva baja |
| Rosales et al. (2022), WRF en la cuenca del Santa, Atmosphere 13(2):344 (`investigacion_papers.md`) | Sí ([MDPI](https://mdpi.com/2073-4433/13/2/344)) | **Sí, y más que antes.** Describe un flujo canalizado por el valle del Santa que se arma entre las **13 y 16 h** y vientos de ladera que crecen a media tarde. Es la explicación física de por qué R2 es la región más difícil justo a las 16 h (§3.2). Su corrida es de la época de lluvias (dic–mar), no de la seca |
| Höhlein et al. (2020), DeepRU (`investigacion_papers.md`) | Sí (arXiv 2008.12257) | Ya es la base de `m7`. Nada nuevo |
| González-Abad et al. (2023), explicabilidad del *downscaling* (`investigacion_papers.md`) | Sí (arXiv 2302.01771) | **Sí:** sus mapas de saliencia (qué píxeles mira el modelo) permitirían ver si en R2 la red usa el relieve. Complementa la ablación A13. No se hace antes del 8-dic |
| Sha et al. (2026), arXiv 2602.18646 (`papers_2026.md`) | Sí | Respalda lo de 3.3: los emuladores pierden varianza de escala chica y achican extremos |
| Yu et al. (2026), arXiv 2610.03757 (`papers_2026.md`) | Sí (solo el resumen) | Nada nuevo para el producto |
| CORDEX-ML-Bench, Rampal et al. (2026), arXiv 2606.29172 (`papers_2026.md`) | Sí | Sus 3 dominios son Nueva Zelanda, los Alpes y Sudáfrica: **no hay Andes tropicales**. Ese hueco es parte de nuestro aporte (y del artículo base) |
| Agana Navarro et al. (2026), arXiv 2603.23043 (`papers_2026.md`) | Sí | Las CNN simples son más estables ante cambios de distribución, y la temperatura se mantiene mejor que la precipitación. Respalda usar una U-Net y no un modelo fundacional |
| Singh et al. (2026), KiloGen (2026), Rampal et al. (2026, posición), Hernanz et al. (2024), JADNet | **No verificados** el 7-dic | No se citan en el reporte hasta verificarlos |
