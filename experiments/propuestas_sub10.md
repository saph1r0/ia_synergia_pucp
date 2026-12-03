# Propuestas para subir el score · después del #9 (LB 0.51014)

**SynergIA · Mauricio · 29-11-2026.** Para Angelo. Cada idea sigue la plantilla de `MEJORAS_EQUIPO.md` (sección 6) y
el mismo filtro: cribado con 3 semillas (+0.002, positivo en F2 y F3) o, como miembro nuevo, +0.001 en F2 y en F3.
Ninguna repite algo de la sección 3 de la guía; donde se parece, explico por qué esta vez es distinto.

---

## 0. Sobre la meta de 1.0

El score es `1 − ¼ Σ_v RMSE_v / c_v`. Un 1.0 exige **error cero** en los 2,450 píxeles, las 4 variables y las 264
horas, es decir, reproducir el WRF exacto solo a partir del GFS de 27 km. Eso no se puede, porque buena parte del
detalle del WRF (brisas de valle, remolinos en crestas) no está en el GFS. Hoy:

| | score |
|---|---|
| GFS interpolado / ridge | ~0.41 |
| nosotros (#9) | **0.51014** |
| 1.º del LB público | ~0.525 |

Las mejoras que quedan valen de +0.001 a +0.005 cada una. **Una meta realista es 0.52–0.53**, que alcanza para
pelear el primer puesto. Ojo: el producto vale **55 de los 100 puntos** (sección 4) y ahí todavía hay más puntos por
ganar que en el LB.

---

## 1. Dónde está el margen (de `analisis_sub9.md`)

- El viento es el 63 % de la pérdida; V en la vertiente oeste entre 1,800 y 3,250 m es lo peor.
- **El error crece con las horas desde el reinicio del WRF:** 0.843 a las 00 UTC → 0.52 a las 03 → 0.44–0.46 entre
  las 06 y las 12. El WRF *integra* desde las 00 UTC, pero la red solo ve t−2..t+2 y no sabe por qué camino llegó.
- La mezcla está saturada: los errores de los miembros se correlacionan entre 0.94 y 0.97. Solo suma un miembro que
  se equivoque distinto.
- El test tiene 50 % de horas de viento fuerte; F2+F3, 33 %.

---

## 2. Ideas, en orden de prioridad

| id | idea | ataca | costo GPU | ganancia esperada | riesgo |
|---|---|---|---|---|---|
| **I1** | Miembro recurrente desde el reinicio (ConvGRU) | error que crece con la hora + diversidad | medio-alto | +0.002 a +0.006 | medio |
| **I2** | Exposición del relieve según la dirección del viento (8 sectores) | V en valles y crestas del oeste | bajo | +0.001 a +0.003 | bajo |
| **I3** | TTA: promediar predicciones con el GFS desplazado ±¼ de celda | error de posición del GFS | casi nulo (solo inferencia) | +0.000 a +0.002 | bajo |
| **I4** | Pesos de la mezcla con el juez ponderado al test (IWCV) | régimen del test | nulo (CPU) | +0.000 a +0.001 | bajo |
| **I5** | Par de redes con aprendizaje de correlación negativa | saturación de la mezcla | medio | +0.001 a +0.003 | medio |
| **I6** | Bagging por semanas en vez de solo semillas | saturación de la mezcla | medio | +0.000 a +0.002 | bajo |
| **I7** | Pseudo-etiquetas en el test (noisy student), con protocolo honesto | cambio de distribución | medio | incierta | medio-alto |

**Recomendación de orden:** primero I3 e I4 (no requieren entrenar casi nada), después I2 (una feature nueva y una
corrida), e I1 en paralelo porque es la apuesta grande. I5–I7 solo si sobra GPU después del 3 de diciembre.

---

### I1 · Miembro recurrente desde el reinicio del WRF (ConvGRU)

```
Idea: una U-Net cuyo cuello de botella es una ConvGRU que recorre las horas del día desde las 00 UTC hasta t (más
      t+1 y t+2, como hoy). La red "integra" el día igual que el WRF, en vez de ver una ventana suelta de 5 horas.
Qué error ataca: el error crece de 0.16 de pérdida (00 UTC) a ~0.55 (06–12 UTC) y es casi todo patrón espacial
      del viento. Además es otra arquitectura (memoria temporal): debería equivocarse distinto que t3c.
Evidencia: física del problema (el WRF se reinicia a las 00 UTC; registor.md, "h_desde_reinicio == hora_utc").
      ConvLSTM de Shi et al. 2015 (NeurIPS) para campos espacio-temporales. Por qué no es lo mismo que lo que falló:
      gfs_hist (t−12..t+3), secuencia_dia y forzamiento_dia meten las horas como CANALES nuevos: más parámetros
      y la red memoriza días. La ConvGRU comparte los pesos entre horas, así que la capacidad no crece con la
      longitud de la secuencia.
Qué hay que cambiar: m7_unet_residual.py, flag nueva --recurrente.
      · muestra = un día completo (24 horas) → tensor (24, c, 70, 35) con las mismas entradas de t3c por hora;
      · codificador de t3c aplicado a cada hora (pesos compartidos) → ConvGRU en la resolución 1/4 (18×9)
        recorriendo 00→23 UTC, con 2 horas de "mirada adelante" (el estado de t usa el GFS hasta t+2, como hoy);
      · decodificador por hora con los skips de esa hora; pérdida = la de siempre sobre las 24 horas;
      · el estado inicial a las 00 UTC = cero (ahí el WRF ≈ GFS, la red solo debe aprender la evolución).
      Variante barata si la ConvGRU complica: una conv 1D causal en el tiempo en el cuello (kernel 3, dilatación
      1-2-4) en vez de la GRU.
Cómo probarla: CV con 3 semillas; como miembro de la mezcla del #9 (+0.001 en F2 y en F3). Mirar también el score
      por hora: debería mejorar sobre todo entre las 06 y las 21 UTC.
Costo estimado: 1 día de código. En GPU: ~120 días de train por fold, con lotes de 2–4 días; a 70×35 cabe en 8 GB.
      Unos 30–60 min por semilla.
Riesgo con las reglas: ninguno (solo GFS + static; en el producto, el GFS de Open-Meteo trae el día completo).
```

### I2 · Exposición del relieve según la dirección del viento (8 sectores)

```
Idea: hoy la red tiene abrigo_este y abrigo_oeste (Sx de Winstral en 2 direcciones fijas) y viento_relieve. Falta
      la exposición en la dirección del viento de ESA hora: calcular Sx en 8 sectores (N, NE, …, NO) una sola vez y,
      en cada hora y píxel, interpolar entre los 2 sectores vecinos de la dirección del GFS interpolado.
      Salen 2 canales dinámicos: "abrigo a barlovento" (Sx en la dirección de donde viene el viento) y
      "abrigo a sotavento" (Sx en la dirección opuesta).
Qué error ataca: el 10 % de los píxeles da el 32 % del error de V: valles y crestas del oeste (filas 14–16,
      cols 8–11 y filas 4–5, cols 14–16 en la tabla de analisis_sub9.md). La aceleración en crestas y el frenado en
      valles abrigados dependen de la dirección del flujo, que cambia por hora.
Evidencia: Winstral et al. 2002 (Sx); Dujardin y Lehning 2022 (Wind-Topo, QJRMS) usan descriptores del relieve
      orientados al flujo y son los que más pesan en sus atribuciones; Le Toumelin et al. 2023 (AIES), igual.
Qué hay que cambiar: datos.py → _abrigo() ya calcula Sx en una dirección; generalizarlo a un azimut cualquiera
      (dmax = 6 px ≈ 18 km) y una feature nueva "abrigo_dinamico" en _feature(). m7: --feats …,abrigo_dinamico.
Cómo probarla: cribado sobre t3c con 3 semillas pareadas (+0.002). Si pasa, en vesp (el especialista de viento).
Costo estimado: 2–3 h de código; 1 corrida de 3 semillas.
Riesgo con las reglas: ninguno (DEM oficial + GFS).
```

### I3 · Promediar con el GFS desplazado (TTA)

```
Idea: al predecir, desplazar la grilla del GFS ±¼ de celda (~7 km) en latitud y en longitud (5 versiones: sin
      desplazar + 4 desplazadas), predecir con cada una y promediar.
Qué error ataca: el GFS de 27 km ubica los frentes y los chorros con unos km de error. Si la posición es incierta,
      lo que minimiza el RMSE es el promedio sobre las posiciones posibles, y eso hace el TTA.
Evidencia: TTA estándar en visión. Aquí no hay simetrías (el relieve es fijo), por eso se desplaza solo el GFS y no
      el mapa. No es lo mismo que el "ruido en las entradas" que no funcionó: aquel ruido era al ENTRENAR y aleatorio
      por píxel; esto es al PREDECIR y coherente en el espacio.
Qué hay que cambiar: en m7/predecir: gfs_interp con las coordenadas del GFS corridas en ±δ (bilinear_weights ya
      recibe coordenadas) y, para la rama --gfs17, el GFS 17×13 remuestreado con el mismo corrimiento
      (torch grid_sample). Probar δ ∈ {⅛, ¼} de celda.
Cómo probarla: no hay que entrenar nada nuevo: con los modelos de los folds de t3c (si están guardados) o
      reentrenando 3 semillas; comparar con y sin TTA en F2 y F3. Criterio: +0.001 en ambos.
Costo estimado: 1–2 h de código; solo inferencia ×5.
Riesgo con las reglas: ninguno.
```

### I4 · Pesos de la mezcla con el juez ponderado al test

```
Idea: hoy los pesos de la mezcla minimizan el error en F2+F3, donde el viento fuerte es el 33 % de las horas. Usar
      score(w=pesos_iw(...)) al ajustar los pesos, para que las horas que se parecen al test (fuerte, seco, del E)
      cuenten más. Es UN solo juego de pesos por variable, como hoy: no es lo mismo que los pesos por vertiente o
      bloque, que sobreajustaron porque multiplicaban los parámetros.
Qué error ataca: el cambio de distribución (test 50 % viento fuerte).
Evidencia: Sugiyama et al. 2007 (IWCV), ya implementado en datos.pesos_iw.
Qué hay que cambiar: m10_ensamble.py → pasar w a la función objetivo de los pesos (flag --iw λ, con λ ∈ {0.5, 1}).
Cómo probarla: ajustar con IW en F2 y medir en F3 (y al revés), con el score normal y el ponderado. Pasa si no pierde
      en el normal y gana en el ponderado.
Costo estimado: 1 h, CPU.
Riesgo con las reglas: ninguno (el IW usa solo el GFS del test, no su respuesta).
```

### I5 · Par de redes con correlación negativa (si sobra GPU)

```
Idea: entrenar 2 U-Nets a la vez con pérdida L = Σ_i RMSE_i − λ · media((p_i − p̄)²): cada una se ajusta a los
      datos, pero se las premia por diferir entre sí. El promedio del par es el miembro nuevo.
Qué error ataca: la saturación de la mezcla (correlación 0.94–0.97); busca a propósito "otra forma de equivocarse".
Evidencia: Liu y Yao 1999 (Negative Correlation Learning, Neural Networks).
Qué hay que cambiar: m7 → --ncl λ (2 redes en el mismo loop), λ ∈ {0.1, 0.3}.
Cómo probarla: como miembro de la mezcla del #9 (+0.001 en F2 y F3).
Costo estimado: medio día de código; el doble de GPU que una semilla.
Riesgo con las reglas: ninguno.
```

### I6 · Bagging por semanas

```
Idea: en vez de 10 semillas con los mismos datos (correlación ~0.99 entre semillas), entrenar 5 modelos que dejan
      afuera una semana distinta del train cada uno. Varían los datos además de la inicialización.
Qué error ataca: saturación; las semillas ya dieron casi todo (+0.001 con 10).
Costo / prueba: cada modelo ve ~85 % del train, así que solo vale si la diversidad compensa. Probarlo en t3c:
      5 bolsas vs 5 semillas, mismo cómputo.
```

### I7 · Pseudo-etiquetas en el test (solo con protocolo honesto)

```
Idea: predecir el test con la mezcla y reentrenar t3c con train + test pseudo-etiquetado (peso 0.3–0.5). La red ve
      más horas de viento fuerte del E con entradas reales del test.
Cómo probarla sin hacer trampa: simularlo en CV: pseudo-etiquetar las horas de F3 con modelos entrenados SIN F3,
      reentrenar con eso y medir contra la respuesta real de F3. Solo si gana en F2 y F3 se aplica al test.
Riesgo: si la pseudo-etiqueta está sesgada (subestima el viento fuerte), refuerza el sesgo. Por eso va última.
Riesgo con las reglas: usa entradas del test, no respuestas; confirmar con la organización antes de una final.
```

---

## 3. Lo que no recomiendo

- **Difusión (CorrDiff):** mejora el detalle y los extremos, pero promediada se parece a la U-Net y la métrica es
  RMSE. Es mucho costo para el tiempo que queda.
- **Transformers grandes (SwinIR completo):** con ~2,900 horas de train sobreajustan. Si se prueba otra arquitectura,
  mejor I1 (agrega algo físico que hoy falta) que un transformer.
- **Inflar el viento o ponderar los extremos:** ya se probó y empeora (DenseLoss, a·P + b). El sesgo en el viento
  fuerte es lo que el RMSE elige cuando falta información; se arregla con información (I1, I2), no forzando la
  amplitud.

---

## 4. Producto (55 de los 100 puntos)

Con el LB a ~0.015 del primero, cada punto del producto vale más que cada milésima del LB. Sugerencias rápidas:
- Un usuario concreto con una decisión concreta: guías y andinistas en la Cordillera Blanca → **"ventana de
  ascenso"** (viento en crestas > 4,500 m y temperatura) para las próximas 24–48 h por quebrada (Llanganuco,
  Ishinca, Santa Cruz). Las crestas sobre 4,500 m son justo una zona donde el modelo anda bien (0.503).
- Demostrar el uso del modelo de punta a punta con el GFS de hoy (`app/gfs_forecast.py`), no con el test.
- Mostrar dónde el modelo es confiable y dónde no, con el análisis por zona del #9.

---

## 5. Papers

No hace falta ninguno nuevo para empezar. Si quieren afinar I2, los más útiles son:
- Dujardin y Lehning 2022, *Wind-Topo: Downscaling near-surface wind fields to high-resolution topography in highly
  complex terrain with deep learning*, QJRMS.
- Le Toumelin et al. 2023, *Emulating the adaptation of wind fields to complex terrain with deep learning*, AIES.

Para I1, la referencia es Shi et al. 2015, *Convolutional LSTM Network*, NeurIPS (arXiv 1506.04214).
