# Análisis crítico de `feat/angelo` (LB 0.51014) · puntos débiles de los hallazgos y qué probar

**Sophia · 29-11-2026, noche.** Se revisó `origin/feat/angelo` (e5cc853): `MEJORAS_EQUIPO.md`, `plan_v5_investigacion.md`,
`registor.md` (Plan v5.1, colas M–Q), `datos.py` (`pesos_iw`, `recorte_fisico`) y `m10_ensamble.py`.
Papers nuevos: `papers/README.md` (34–46).

## 1. Qué es la rama, en simple
- **Modelo #9 (LB 0.51014, CV 0.5029 en F2/F3):** mezcla por variable de 6 U-Net que **corrigen el GFS interpolado** (no el
  ridge). El miembro principal es `t3c`: U-Net + codificador del GFS completo 17×13 + relieve + hora, 25 épocas. Más dos
  especialistas (U,V y RH,T) y 10 semillas en los 3 miembros principales.
- **Historial LB:** 0.429 → 0.470 → 0.482 → 0.487 → 0.496 → 0.505 → 0.506 → 0.5095 → 0.5101.
- **Plan v5.1:** I4 (pesos de la mezcla hacia el régimen del test) pasa; I3 (TTA) e I2 (abrigo dinámico) no pasan.
  I1 (ConvGRU), I5 (NCL) e I7 (pseudo-etiquetas) están pendientes.
- **Mi rama `feat/soph` quedó atrás.** Mi mejor confirmación de hoy (`c1_gfs`: corregir el GFS, 3 semillas) da
  F2 0.4761 / F3 0.4687. El `t3c` de Angelo da 0.4916 / 0.4910 con 3 semillas. Mi cribado S1–S5 se hizo contra una
  base sobre el ridge y con 20 épocas (sub-entrenada), así que **sus "pasa" no se trasladan a `t3c`**. Angelo midió
  DenseLoss y vel/dir sobre `t3c` y empeoran. Lo correcto es trabajar sobre `feat/angelo`.

## 2. Puntos débiles de los hallazgos (de mayor a menor riesgo)

| # | Hallazgo o práctica | Debilidad | Riesgo | Qué hacer |
|---|---|---|---|---|
| V1 | Todo se decide en **F2 + F3 (30 días)** | Decenas de colas (A–Q) y ~60 modelos se eligen con los mismos 30 días. Es la "maldición del ganador" a nivel de proceso: cada umbral de +0.001 o +0.002 es pequeño frente al ruido entre semillas (~0.003–0.005 por semilla), y la suma de muchas decisiones casi nulas sobreajusta a junio. | **Alto** | Para las 2 finales, reportar también **F1** (17–31 may), que casi no se usó para elegir, y no quedarse con cambios cuya única evidencia es < +0.002. Un final "simple" (`t3c` 10 semillas, sin mezcla) es buen respaldo. |
| V2 | **I4 "pasa"** con F2 +0.0006 / F3 +0.0004 | Usa un criterio distinto ("no perder en el normal y ganar en el ponderado") y más laxo que el +0.001 del resto. La mejora está dentro del ruido. Las celdas del régimen las define el GFS (el GFS subestima el viento fuerte, así que "fuerte" no es el mismo umbral que en el WRF). | Medio | Aceptable como desempate, pero no contarla como mejora. Probar λ = 0.5 / 1 / 2 fijado antes, no elegido. |
| V3 | **CV → LB no es un desfase fijo** | +0.019 (#1), +0.003 (#2), ~+0.007 (#9); la mezcla sumó +0.0037 en CV y +0.0052 en LB. El LB público es solo una parte del test y la partición pública/privada se desconoce. | Medio | Elegir las finales por CV (regla del CLAUDE.md), nunca por LB. Si #9 y #8 difieren < 0.001 en LB, es ruido. |
| V4 | **GFS t+1, t+2 como entrada** (vale ~+0.006) | La regla está "pendiente con la organización". Si no se permite, todos los modelos actuales caen. | **Alto** (descalificación) | Confirmar por escrito con la organización **antes del 6 dic**. Mantener entrenado el respaldo sin futuro (−0.006). |
| V5 | **I7 pseudo-etiquetas del test** | Entrenar con predicciones del test puede considerarse usar el test como dato de entrenamiento. Además, con cambio de régimen las pseudo-etiquetas heredan el sesgo (el viento fuerte subestimado), y Noisy Student está pensado para clasificación. | Alto (reglas) + medio (técnico) | Solo con autorización escrita. Si se hace, simulación honesta (F3 como "test" sin etiquetas) y TASFAR (paper 29), que está pensado para regresión. |
| V6 | **`recorte_fisico` en la CV** usa el rango de **todo** el train (incluye el fold de validación) | Fuga mínima: el rango del recorte conoce los extremos de la validación. En el test, en cambio, los vientos son más fuertes que en el train y el recorte puede cortar valores legítimos (U del WRF llega a 27 m/s). | Bajo en CV, posible en test | En la CV, recortar con el rango del train del fold. Revisar cuántos valores del test se recortan en U y V (si son > 0, comparar con un recorte más amplio en el OOF). |
| V7 | **Épocas** (25 vs 30, especialistas 20) elegidas en F2/F3 | El modelo final entrena con ~20 % más datos (todo el train) y las mismas épocas: el óptimo se mueve. La curva de 1 semilla ya engañó una vez (cola M). | Bajo–medio | Mantener 25. No volver a tocar épocas por una curva de 1 semilla. |
| V8 | "Optuna: la configuración actual salió 1.ª" | 30 pruebas con 1 semilla en los mismos folds no pueden distinguir diferencias < 0.005. Que la actual salga 1.ª no prueba que sea óptima, solo que el ruido es mayor que las diferencias. | Bajo | No gastar más GPU en Optuna. |
| V9 | **"El test es más ventoso y seco"** | Se mide con el GFS (único dato del test) y el score por régimen sale del OOF de junio. Es una inferencia razonable, no una medición en el WRF del test. | Bajo | Mantener el lenguaje: "según el GFS". |
| V10 | **Reproducibilidad**: la misma semilla da distinto en GPU (RMS RH 0.84 entre el notebook y el CSV #8) | Está bien documentado. Pero las comparaciones "pareadas por semilla" no son exactamente pareadas entre máquinas (mi réplica de Kaggle en CPU dio S1 +0.017 / −0.007). | Bajo | Comparar siempre dentro de la misma máquina. Fijar `torch.use_deterministic_algorithms` en el notebook final si no cuesta demasiado tiempo. |
| V11 | **"La mezcla está saturada (ρ 0.94–0.97)"** | Es correcto, y es el diagnóstico más útil. Pero las ideas en curso (ConvGRU, NCL) siguen siendo U-Nets con las mismas entradas y la misma pérdida, así que su ρ probablemente seguirá ≥ 0.93. | — | Ver la sección 3: diversidad de tipo distinto. |

## 3. Qué probaría yo, respaldado por los papers nuevos (34–46)
Cada idea responde una pregunta del plan v5.1, corre en < 1 GPU-día y se juzga con las reglas del equipo
(como miembro nuevo: ≥ +0.001 en F2 y F3, además de reportar ρ con `t3c` y **F1**).

| id | idea | pregunta | por qué podría funcionar | papers | costo |
|---|---|---|---|---|---|
| P1 | **MIMO U-Net**: 3 subredes dentro de una sola `t3c` (3 entradas apiladas en los canales, 3 cabezas de salida; en el train cada subred ve una hora distinta) | 1 diversidad | Havasi et al. miden errores casi independientes entre subredes al costo de ~1 modelo. Es otro mecanismo de diversidad que las semillas. | 34, 37 | ~1 h de código + 3 semillas |
| P2 | **SWA en los finales** (promediar pesos de las épocas 20–25 con lr constante) en vez de EMA o además del EMA | 2 sobreajuste | Óptimos más planos generalizan mejor con pocos datos y bajo cambio de régimen. Cuesta 0 GPU extra. | 39, 40 | muy bajo |
| P3 | **Miembro "otra pérdida"**: `t3c` con pérdida Huber o con MAE para U,V (no DenseLoss, que ya falló) | 1 | Fort et al.: la diversidad útil viene de modos distintos; cambiar la pérdida cambia el modo sin inflar la amplitud. Se juzga como miembro, no solo. | 37, 38 | 3 semillas |
| P4 | **ConvGRU regularizado** (I1): zoneout 0.1 en el estado y dropout con la misma máscara todo el día, secuencias de 1 día | 2 | Con ~120 días, el estado recurrente memoriza días (ya pasó con los resúmenes diarios, F2 −0.017). Zoneout y dropout variacional son las regularizaciones estándar para eso. | 41, 42, 16, 17 | sobre I1 ya codificado |
| P5 | **Predictores de Helbig**: Laplaciano del DEM y pendiente cuadrática media a 2–3 escalas como canales estáticos | 3 relieve | Son los 2 predictores más fuertes de aceleración y abrigo en Helbig et al. 2017. A diferencia de `abrigo_dinamico`, son **estáticos** (no agregan ruido por hora), y la red los recibe una sola vez. | Helbig 2017, 22 | bajo |
| P6 | ~~AdaBN~~ **no aplica**: la U-Net usa GroupNorm (no tiene estadísticas por lote que recalcular). La alternativa equivalente es normalizar las entradas del test con su propia media/desv. del GFS: se puede simular en F3, pero es arriesgado si el test es de verdad más seco (borraría esa señal) | 6 | — | 43 | descartada |
| P7 | **Snapshot ensemble** de `vesp` (ciclos coseno, 3 snapshots) | 1 | Barato, pero Fort et al. muestran que los snapshots dan menos diversidad que las semillas. Prioridad baja: medir ρ antes de entrenar más. | 35, 37 | bajo |

**Sobre la pregunta 4 (viento fuerte):** Rahaman et al. (44) explican la contracción: con MSE la red aprende primero la
parte suave del campo. Eso respalda lo que ya midió el equipo: inflar la amplitud empeora el RMSE. La salida es más
información o un miembro de otro modo (P1, P3), no otra pérdida para extremos.

**Sobre la pregunta 5 (ciclo diario):** Rosales 2022 (14) y Junquas 2018 describen viento ascendente a media tarde que
decae al anochecer, y canalización por valles. Es la física de por qué las 21 UTC y la vertiente oeste concentran el
error. La entrada `h_desde_reinicio` no aporta más que la hora (es la misma información, porque el WRF se reinicia
a las 00 UTC). Lo que falta es el estado del día, y eso es justo lo que intenta I1/P4.

## 4. Recomendación para el equipo
1. Confirmar con la organización el uso del GFS t+1, t+2 (V4) y de pseudo-etiquetas (V5). Es lo que más riesgo tiene.
2. Finales: #9 + un respaldo de otra familia, elegidos por CV. Reportar F1 de ambos.
3. Probar, en este orden: P2 (gratis), P5 (barato), P1 (la apuesta grande de diversidad), P4 sobre I1. (P6 descartada: GroupNorm.)
4. Mi rama: dejar de iterar sobre la base ridge. Rebasar mis cambios útiles (x1 explicabilidad, m5 Optuna, papers)
   sobre `feat/angelo`.
