# D11 · Viento que baja por la vertiente oeste con viento del este

Generado por `experiments/d11_viento_descendente.py` (horas evaluadas de F2 y F3, 30 días de junio). Las conclusiones se escriben a mano al final.

## 1. Cuánto pesa cada régimen (u medio del GFS en el dominio, horas evaluadas)

| régimen del GFS         | train (feb–jun)   | F2 + F3 (jun)   | test (jul–ago)   |
|:------------------------|:------------------|:----------------|:-----------------|
| este fuerte (u < −1)    | 16 %              | 30 %            | 46 %             |
| este débil (−1 ≤ u < 0) | 42 %              | 35 %            | 36 %             |
| oeste (u ≥ 0)           | 42 %              | 35 %            | 18 %             |

## 2. Error vectorial de U, V (m/s, RMSE de la diferencia de vectores)

| régimen                 | vertiente   |   horas |   vel. WRF |   GFS interpolado |   base MicroMet |   t3c |   j1_t3c_mm (t3c sobre MicroMet) |   mezcla #17 |
|:------------------------|:------------|--------:|-----------:|------------------:|----------------:|------:|---------------------------------:|-------------:|
| este fuerte (u < −1)    | oeste       |      70 |       3.39 |             3.981 |           3.987 | 2.503 |                            2.524 |        2.463 |
| este fuerte (u < −1)    | este        |      70 |       2.57 |             2.436 |           2.442 | 1.443 |                            1.447 |        1.424 |
| este débil (−1 ≤ u < 0) | oeste       |      81 |       3.04 |             3.736 |           3.735 | 2.304 |                            2.318 |        2.245 |
| este débil (−1 ≤ u < 0) | este        |      81 |       2.67 |             2.448 |           2.45  | 1.457 |                            1.473 |        1.432 |
| oeste (u ≥ 0)           | oeste       |      81 |       3.77 |             4.181 |           4.176 | 2.302 |                            2.285 |        2.263 |
| oeste (u ≥ 0)           | este        |      81 |       3.46 |             3.038 |           3.038 | 2.02  |                            2.023 |        1.964 |

## 3. Sesgo de la velocidad (modelo − WRF, m/s; negativo = se queda corto)

| régimen                 | vertiente   |   horas |   vel. WRF |   GFS interpolado |   base MicroMet |    t3c |   j1_t3c_mm (t3c sobre MicroMet) |   mezcla #17 |
|:------------------------|:------------|--------:|-----------:|------------------:|----------------:|-------:|---------------------------------:|-------------:|
| este fuerte (u < −1)    | oeste       |      70 |       3.39 |            -1.541 |          -1.541 | -0.445 |                           -0.402 |       -0.486 |
| este fuerte (u < −1)    | este        |      70 |       2.57 |            -0.881 |          -0.881 | -0.354 |                           -0.343 |       -0.398 |
| este débil (−1 ≤ u < 0) | oeste       |      81 |       3.04 |            -1.577 |          -1.577 | -0.381 |                           -0.363 |       -0.443 |
| este débil (−1 ≤ u < 0) | este        |      81 |       2.67 |            -1.135 |          -1.135 | -0.294 |                           -0.29  |       -0.336 |
| oeste (u ≥ 0)           | oeste       |      81 |       3.77 |            -1.562 |          -1.562 | -0.447 |                           -0.444 |       -0.555 |
| oeste (u ≥ 0)           | este        |      81 |       3.46 |            -1.679 |          -1.679 | -0.433 |                           -0.419 |       -0.516 |

## 4. ¿Ayuda MicroMet donde debería? j1_t3c_mm − t3c (negativo = j1 mejor; IC90 bootstrap por días)

| régimen                 | vertiente   |   j1 − t3c (error vectorial) | IC90               |   días |
|:------------------------|:------------|-----------------------------:|:-------------------|-------:|
| este fuerte (u < −1)    | oeste       |                       0.0219 | [-0.0018, +0.0429] |     21 |
| este fuerte (u < −1)    | este        |                       0.0038 | [-0.0054, +0.0161] |     21 |
| este débil (−1 ≤ u < 0) | oeste       |                       0.0136 | [-0.0010, +0.0263] |     27 |
| este débil (−1 ≤ u < 0) | este        |                       0.0155 | [+0.0067, +0.0233] |     27 |
| oeste (u ≥ 0)           | oeste       |                      -0.0163 | [-0.0229, -0.0079] |     24 |
| oeste (u ≥ 0)           | este        |                       0.0031 | [-0.0101, +0.0147] |     24 |
## 5. Conclusiones (escritas a mano, 4-12)

1. **El test es mucho más "del este" que el entrenamiento.** Las horas con este fuerte (u medio del GFS < −1 m/s) son el
   46 % del test, frente al 16 % del train y el 30 % de junio (F2 + F3). Las de viento del oeste bajan del 42 % al 18 %.
   Con u < −2 m/s la diferencia es aún mayor: 11 % del test frente a 0.5 % del train (catálogo de horas). Es el cambio de
   distribución que motiva DANN (D.1) y el juez ponderado al test.
2. **La vertiente oeste con viento del este es el caso más difícil, y el modelo igual corrige mucho al GFS.** Ahí la
   mezcla del #17 tiene el mayor error vectorial (2.46 m/s frente a 1.42 en la vertiente este con el mismo régimen), pero
   baja el error del GFS interpolado de 3.98 a 2.46 m/s (**−38 %**). Cifra útil para el pitch.
3. **Todos los modelos se quedan cortos en la velocidad, en todas partes (no solo en la bajada).** El GFS, por 0.9 a
   1.7 m/s; t3c, por 0.3 a 0.45; la mezcla del #17, por 0.34 a 0.56, más que t3c, porque promediar vectores de miembros
   que difieren en dirección acorta el resultado. Corregirlo ya se probó y no entra: recalibración a·P + b por vertiente y
   hora (E4) y pérdida de velocidad y dirección (S3).
4. **MicroMet no ayuda donde debería.** Con la calibración por fold, los términos de pendiente y curvatura quedan en cero
   (γ = 0, 0, −0.5): solo queda un desvío pequeño y la base casi no cambia frente al GFS (3.987 vs 3.981). J1 empeora en
   la vertiente oeste con viento del este (+0.022 m/s, IC90 [−0.002, +0.043]) y solo mejora con viento del oeste en esa
   vertiente (−0.016, IC90 [−0.023, −0.008]). Hipótesis descartada para esta forma de MicroMet: la red ya aprende el
   efecto del relieve con `viento_relieve` y `dem_desc`, lo que confirma por qué J1 no pasó la regla.
