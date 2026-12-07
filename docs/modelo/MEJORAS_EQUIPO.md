# Mejoras para el modelo · guía para el equipo

**SynergIA · actualizado el 29-11-2026.** La idea es que cada uno busque formas de subir el score y las mande con la
plantilla de la sección 6. Las probamos con el mismo juez y respondemos con el resultado en `docs/modelo/registor.md`.

---

## 1. Dónde estamos

| | |
|---|---|
| Mejor envío | **#12 = LB 0.51027** (#9 con 10 semillas en los 6 miembros) · #9: 0.51014 · #10: 0.51004 (puesto 12): el #8 con 10 semillas en sus 3 miembros principales · #8: 0.50954 |
| Top del LB público | ~0.525 |
| Historial LB | 0.42943 → 0.46977 → 0.48164 → 0.48684 → 0.49564 → 0.50479 → 0.50624 → 0.50954 → 0.51014 |
| Juez local (CV) | **0.5029** (F2 0.5062, F3 0.4996). F2 = 1–15 jun, F3 = 16–30 jun; ventana creciente y 24 h de embargo |
| ¿El CV predice el LB? | Sí: desde el #5, lo que sube el CV sube casi igual en el LB |
| Datos | Train: 18 feb → 30 jun 2024 (2,935 horas). Test: 2 jul → 4 ago (792 horas; se evalúan 264: 00, 03, …, 21 UTC) |

### El modelo actual, en simple
Una mezcla por variable de 6 U-Net que **corrigen el GFS interpolado** (cada una promedia 5 o 10 semillas):

| miembro | qué es | peso en RH / T / U / V |
|---|---|---|
| `t3c` | U-Net sobre el GFS interpolado; ve también el GFS completo 17×13 (codificador convolucional), el relieve y la hora | .30 / .08 / .22 / .35 |
| `b3` | `t3c` + el ridge por píxel como entrada | .22 / — / .02 / .07 |
| `u3` | versión de la sub #3 (con ridge, sin el GFS 17×13) | — / .10 / .05 / — |
| `u2` | versión de la sub #2 (U-Net sobre el ridge): la que se equivoca más distinto | .01 / .14 / .19 / .16 |
| `vesp` | `t3c` entrenada solo para U y V | — / — / .52 / .41 |
| `rht` | `t3c` entrenada solo para RH y T | .47 / .68 / — / — |

**Código:** `experiments/datos.py` (datos y juez) · `m7_unet_residual.py` (U-Net; todo se activa con flags) ·
`m10_ensamble.py` (mezcla) · `colas/` (comando exacto de cada experimento) · `registor.md` (todo lo probado, con reglas
y resultados) · `train/submission_notebook.ipynb` (reproduce la submission desde cero).

---

## 2. Dónde está el error
Análisis completo en [`analisis_sub9.md`](analisis_sub9.md) (generado con `a3_analisis_mezcla.py`).

1. **El viento es el 63 % de la pérdida:** V 34 %, U 29 %, T 20 %, RH 17 %.
2. **Subestimamos el viento fuerte:** sesgo de −0.8 m/s cuando el viento real es de 4–6 m/s, −2.1 a 8–10 m/s y −3.6
   sobre 10 m/s. El p99 del WRF es 10.3 m/s y el nuestro, 9.0. La dirección casi está bien (error mediano 8°).
   Ojo: inflar la amplitud con la pérdida o recalibrando **ya se probó y empeora** (ver sección 3). La salida es darle
   al modelo **más información**, no forzarlo.
3. **El test es más difícil que nuestra validación:**

   | | F2 + F3 | test | score del #9 en ese régimen |
   |---|---|---|---|
   | horas con viento fuerte | 33 % | **50 %** | 0.472 (moderado: 0.534) |
   | horas secas | 47 % | 54 % | 0.495 (medio: 0.514) |
   | viento del este | 58 % | 72 % | 0.512 |

   **Lo que más vale mejorar es el viento fuerte del este en días secos.** En junio, los días 3 y 4 son de ese tipo
   (score 0.44 y 0.47).
4. **Horas:** las peores son las 21 UTC (16 h en Lima; V 0.845) y la madrugada, de 06 a 12 UTC (01–07 h). Las 00 UTC
   son fáciles (0.843).
5. **Lugares:** la vertiente oeste saca 0.455 y la este, 0.593. El 10 % de los píxeles con más error concentra el
   **32 % del error de V**: valles y crestas del oeste entre 1,800 y 3,250 m (la tabla con coordenadas está en el análisis).
6. **RH y T:** parte de su error es de toda la hora (20 % del MSE de RH y 11 % del de T). En F3 la RH sale −2.7 % en
   promedio, por episodios. En el viento, en cambio, el error es casi todo patrón espacial (97–98 %).
7. **La mezcla está saturada:** los errores de los miembros se parecen entre 0.94 y 0.97 (solo `u2` baja a 0.81–0.89).
   Un miembro nuevo solo suma si **se equivoca distinto**, aunque no sea mejor por sí solo.
8. **Peores días de junio:** 18 al 21, con viento del oeste (0.32–0.46). En el test casi no hay viento del oeste (14 %
   de las horas), así que ese tipo de día pesa poco.

---

## 3. Lo que ya probamos
Antes de proponer, revisen que no esté aquí. Si está, solo vale la pena con una razón nueva.

**Funcionó (en orden):**
1. Corregir el GFS en vez del ridge (+0.014).
2. Ridge con recencia como entrada (+0.004).
3. 25 épocas en vez de 30 (+0.006).
4. Codificador del GFS completo 17×13 (+0.005).
5. Quitar el ridge de entrada (`t3c`, +0.011 en F3).
6. Mezclar modelos con bases distintas.
7. Especialistas U,V (+0.002) y RH,T (+0.002).
8. 10 semillas (~+0.001).

**No funcionó:**

| idea | resultado |
|---|---|
| Ruido en las entradas, ancho 64, peso ×3 a las horas evaluadas | sin mejora o peor |
| Historia larga del GFS (t−12 … t+3) | sobreajusta (CV −0.005) |
| Hora como número (h/23), mapa estático sobre la base ridge, recencia en la pérdida | no pasan |
| 20 épocas (base) · 15 y 20 épocas en el especialista de viento · 30 en el RH,T | suben F2 pero bajan F3 |
| LightGBM residual, análogos, U-Net sobre ridge + GFS 17×13 | no suman a la mezcla |
| Forzamiento térmico del día (resúmenes diarios) | F2 −0.017: la red memoriza días |
| Pérdida de velocidad y dirección · DenseLoss (más peso al viento fuerte) | empeoran; la mezcla les da peso 0 |
| Recalibrar el viento (a·P + b) · pesos de mezcla por vertiente o bloque · Caruana | sobreajustan con 30 días de validación |
| Suavizado temporal de la corrección | +0.0004 (no pasa) |
| Especialistas de una sola variable (solo V, solo T, solo RH) | no suman más que U,V y RH,T |
| Especialista de viento sobre la base del #2 | +0.0003 |
| Optuna (30 pruebas sobre `t3c`) | la configuración actual salió 1.ª |
| Sin GFS futuro (t+1, t+2) | −0.006 (queda de respaldo, ver sección 4) |
| Sumar a la mezcla del #9 cualquiera de los ~60 modelos ya entrenados | ninguno da +0.001 en F2 y F3 (el mejor, `t4_e20`: +0.0009 / +0.0001) |
| Corregir el sesgo medio de cada hora con un ridge sobre resúmenes del GFS del día | F2 −0.002 / F3 +0.002: no se puede predecir así (el oráculo valdría +0.019) |

**Cortadas sin probar** (se veían con poco valor esperado; quedan abiertas): contexto de gran escala (medias del GFS de
la hora como mapas), mapa estático de 16 canales y peso de entrenamiento por régimen de viento.

---

## 4. Reglas para que una idea se pruebe
- **Solo data oficial** (train, test y static de la competencia). Nada de datos externos para entrenar, ni código o
  predicciones de otros equipos (lo prohíben las bases).
- Tiene que correr en **una GPU de 8 GB y 15 GB de RAM**. Ideal: menos de 30 minutos por prueba de 3 semillas.
- El producto usará **el mismo modelo** con el GFS actual de Open-Meteo: nada que no exista en ese GFS.
- **El filtro** (las reglas se escriben en `registor.md` antes de correr):
  - cribado: 3 semillas pareadas, mejora media de **+0.002** o más, y positiva en F2 y en F3;
  - aceptación: 5 semillas, +0.003 o más;
  - como miembro nuevo de la mezcla: **+0.001 o más en F2 y en F3**.
- **Pendiente con la organización:** si se puede usar el GFS de t+1 y t+2. Hoy lo usamos; sin eso perderíamos 0.006.

---

## 5. Pistas para buscar
Ordenadas por lo que creemos que más puede rendir:

**A. Un miembro que se equivoque distinto.** Es lo más prometedor para la mezcla.
- Arquitecturas con otro sesgo: transformers de super-resolución tipo **SwinIR** (Liang et al., 2021),
  **Fourier Neural Operator** (Li et al., 2021), **Attention U-Net** (Oktay et al., 2018).
- O la misma U-Net con otras entradas u otra pérdida, siempre que su error se parezca menos al de `t3c`.

**B. Viento en relieve complejo.** Es el 63 % de la pérdida y se concentra en los valles del oeste.
- Höhlein et al., 2020, *A comparative study of convolutional neural network models for wind field downscaling*
  (Meteorological Applications).
- Dujardin y Lehning, 2022, *Wind-Topo* (Quarterly Journal of the Royal Meteorological Society).
- Le Toumelin et al., 2023, *Emulating the adaptation of wind fields to complex terrain with deep learning*
  (Artificial Intelligence for the Earth Systems).
- Ya usamos `viento_relieve` y `dem_abrigo`. ¿Qué otras variables del relieve orientadas al flujo (canalización en
  valles, exposición según la dirección, pendiente a favor del viento) faltan?

**C. Viento fuerte del este en días secos** (50 % del test). ¿Qué patrón del GFS 17×13 lo anticipa? Un buen punto de
partida es comparar los días 3–4 de junio con los días buenos.

**D. Las 21 UTC y la madrugada.** El ciclo diario (brisas de valle y montaña). En `catalogo_horas` está
`h_desde_reinicio` (horas desde el reinicio del WRF): ¿ayuda como entrada?

**E. Modelos generativos** (por ejemplo, CorrDiff de Mardani et al., 2023). Capturan mejor los extremos, pero son
pesados y, promediados, se parecen a una U-Net. Prioridad baja.

**F. Las 3 ideas que se cortaron** (final de la sección 3).

### Plan en marcha (29-11): las propuestas de Mauricio + este análisis
Resumen para buscar docs/referencias/papers: [`plan_v5_investigacion.md`](plan_v5_investigacion.md). Detalle de cada idea en [`propuestas_sub10.md`](propuestas_sub10.md); reglas y resultados en `registor.md`
(sección "Plan v5.1").

| orden | idea | estado | docs/referencias/papers |
|---|---|---|---|
| I4 | Pesos de la mezcla ponderados hacia el régimen del test (`m10_ensamble.py --iw 1`) | pasa en junio (+0.0006 / +0.0004) pero **no en F1 (−0.0001)** ni en el LB (#10: 0.51004): **sale** | Sugiyama et al. 2007 (JMLR 8) |
| I3 | TTA: promediar con el GFS desplazado ±⅛ y ±¼ de celda (`m7 --tta`) | **no pasa**: ⅛ → F2 +0.0003 / F3 −0.0028; ¼ → −0.003 / −0.010 | — |
| I2 | Abrigo a barlovento y sotavento según la dirección del viento de cada hora (`abrigo_dinamico`) | **no pasa**: F2 −0.0024 / F3 −0.0040 como feature; +0.0001 / −0.0002 como miembro | Winstral et al. 2002; Dujardin y Lehning 2022; Lian et al. 2024, *TerraWind* (GRL 51, e2024GL112124) |
| I1 | U-Net con ConvGRU que recorre el día desde el reinicio de las 00 UTC | **no pasa** (versión Angelo): F2 +0.0019 / F3 −0.0134 sola; en la mezcla +0.0013 / −0.0007. Falta la versión de Mauricio | Shi et al. 2015 (ConvLSTM, arXiv 1506.04214); Ballas et al. 2015 (ConvGRU); Afshari et al. 2023 (*Remote Sensing* 15:4447, U-Net espacio-tiempo que emula el WRF por hora); DL4DS (arXiv 2205.08967) |
| I5 | Dos U-Net con aprendizaje de correlación negativa | **no pasa**: igual a t3c con 5 redes; en la mezcla +0.0001 / −0.0001 | Liu y Yao 1999; Brown, Wyatt y Tiňo 2005 (JMLR 6); Krogh y Vedelsby 1995 |
| I7 | Pseudo-etiquetas en el test, solo con simulación honesta y si las bases lo permiten | pendiente | Xie et al. 2020 (Noisy Student); Ruder y Plank 2018 (arXiv 1804.09530) |
| I6 | Bagging por semanas | si sobra GPU | — |

**Por qué la diversidad es la palanca grande:** con dos miembros igual de buenos y correlación ρ entre sus errores, el
error de la mezcla es σ·√((1+ρ)/2). Hoy ρ = 0.94–0.97; un miembro con ρ = 0.90 valdría ~+0.012.

Bibliografía que ya revisamos: `feat/mauricio:docs/modelo/mejoras_bibliografia.md`.

---

## 6. Plantilla para mandar una idea

```
Idea:
Qué error ataca (sección 2):
Evidencia (paper, medición o razonamiento):
Qué hay que cambiar (archivo, flag o variable nueva):
Cómo probarla (contra qué referencia y con cuántas semillas):
Costo estimado (GPU y horas de trabajo):
Riesgo con las reglas:
```

Mándenla a Angelo o súbanla a su rama como `experiments/idea_<nombre>.md`.

**Para analizar sin GPU:** pidan a Angelo el zip con las predicciones de validación de los 6 miembros (54 MB; no trae
el test). Se descomprime en `experiments/` y con `m10_ensamble.py` reproduce el CV 0.5029. Además, pueden probar si un
modelo suyo suma a la mezcla con solo agregarlo al comando (instrucciones en el `LEEME.txt` del zip).

---

## 7. Fechas
- Ideas: hasta el **jueves 3 de diciembre**.
- Pruebas: del 3 al 5 de diciembre.
- Elección final, notebook y pesos: 6 y 7 de diciembre.
- Cierre de Kaggle y entregables: **martes 8 de diciembre, 23:59**.

---

## 8. Producto (opcional, pero vale 55 de los 100 puntos)
Valor para el usuario 20, uso del modelo de punta a punta 15, originalidad 10 y video 10. Preguntas para investigar:
- ¿Quién usaría mapas de 3 km de humedad, temperatura y viento en la Cordillera Blanca, y para qué decisión concreta?
  (guías y andinistas, agricultores ante heladas, municipalidades, gestión de riesgos, rescate…)
- ¿Qué decide hoy sin buena información y qué haría distinto con nuestro pronóstico?
- ¿En qué formato le sirve: alerta, mapa o reporte diario?

Recuerden: el producto tiene que usar el mismo modelo con el GFS actual de Open-Meteo (`app/gfs_forecast.py`). Mostrar
solo las predicciones del test no cuenta como producto.
