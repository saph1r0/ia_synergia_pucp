# Análisis de la submission #9 · F2 y F3 (16 días de junio cada uno, 8 horas evaluadas por día)

Mezcla `submissions/sub_09_8_con_10_semillas.json` (t3c, b3, u3, u2, vesp, rht). Generado con `experiments/a3_analisis_mezcla.py`. Score = 1 − ¼ Σ RMSE_v / c_v (c = constantes del juez).

## 1. Pérdida por variable (RMSE/c)

| | RH | T | U | V | score |
|---|---|---|---|---|---|
| #9 (F2+F3) | 0.339 | 0.400 | 0.568 | 0.675 | 0.5043 |
| RMSE | 8.60 % | 0.827 K | 1.521 m/s | 1.410 m/s | |

Parte de la pérdida: RH 17 %, T 20 %, U 29 %, V 34 %

## 2. Por hora UTC (hora de Lima)

| hora | RH | T | U | V | score |
|---|---|---|---|---|---|
| 00 (19) | 0.190 | 0.176 | 0.135 | 0.126 | 0.843 |
| 03 (22) | 0.311 | 0.397 | 0.591 | 0.618 | 0.521 |
| 06 (01) | 0.363 | 0.458 | 0.633 | 0.706 | 0.460 |
| 09 (04) | 0.404 | 0.492 | 0.614 | 0.734 | 0.439 |
| 12 (07) | 0.421 | 0.434 | 0.632 | 0.735 | 0.445 |
| 15 (10) | 0.327 | 0.380 | 0.561 | 0.675 | 0.514 |
| 18 (13) | 0.299 | 0.373 | 0.560 | 0.708 | 0.515 |
| 21 (16) | 0.344 | 0.413 | 0.641 | 0.845 | 0.439 |

## 3. Por régimen de la hora (según el GFS)

| grupo | % horas F2+F3 | % horas test | U (RMSE/c) | V (RMSE/c) | score |
|---|---|---|---|---|---|
| regimen_viento = calmo | 28 % | 14 % | 0.555 | 0.642 | 0.503 |
| regimen_viento = fuerte | 33 % | 50 % | 0.611 | 0.756 | 0.472 |
| regimen_viento = moderado | 40 % | 35 % | 0.540 | 0.625 | 0.534 |
| sector_viento = E | 58 % | 72 % | 0.574 | 0.642 | 0.512 |
| sector_viento = N | 7 % | 12 % | 0.553 | 0.644 | 0.525 |
| sector_viento = O | 29 % | 14 % | 0.578 | 0.763 | 0.474 |
| sector_viento = S | 6 % | 3 % | 0.481 | 0.572 | 0.562 |
| regimen_humedad = humedo | 6 % | 0 % | 0.576 | 0.646 | 0.503 |
| regimen_humedad = medio | 47 % | 45 % | 0.551 | 0.641 | 0.514 |
| regimen_humedad = seco | 47 % | 54 % | 0.583 | 0.711 | 0.495 |

## 4. Por zona del mapa

| grupo | % píxeles | RH | T | U | V | score |
|---|---|---|---|---|---|---|
| vertiente = este | 39 % | 0.297 | 0.351 | 0.447 | 0.533 | 0.593 |
| vertiente = oeste | 61 % | 0.364 | 0.430 | 0.635 | 0.753 | 0.455 |
| tipo_relieve = cresta | 31 % | 0.367 | 0.408 | 0.555 | 0.706 | 0.491 |
| tipo_relieve = ladera | 39 % | 0.331 | 0.387 | 0.522 | 0.651 | 0.527 |
| tipo_relieve = valle | 30 % | 0.320 | 0.410 | 0.636 | 0.674 | 0.490 |
| banda_altura = 2000-3500 | 29 % | 0.310 | 0.414 | 0.645 | 0.749 | 0.471 |
| banda_altura = 3500-4500 | 45 % | 0.350 | 0.374 | 0.531 | 0.627 | 0.530 |
| banda_altura = <2000 | 12 % | 0.292 | 0.480 | 0.527 | 0.667 | 0.509 |
| banda_altura = >4500 | 14 % | 0.396 | 0.377 | 0.546 | 0.670 | 0.503 |

## 5. Viento: sesgo de velocidad según la velocidad real (WRF)

| velocidad WRF (m/s) | % datos | sesgo #9 (m/s) |
|---|---|---|
| (0, 2] | 35.5 % | +0.11 |
| (2, 4] | 35.7 % | -0.35 |
| (4, 6] | 17.0 % | -0.77 |
| (6, 8] | 7.8 % | -1.33 |
| (8, 10] | 2.8 % | -2.05 |
| (10, 40] | 1.2 % | -3.56 |

Velocidad media: WRF 3.21, #9 2.79, GFS 1.77 m/s; p99: WRF 10.33, #9 8.99.

Error de dirección (vientos > 4 m/s): mediana |Δ| 8°, p90 34°.

## 6. Sesgo medio por fold (predicción − WRF)

| fold | RH | T | U | V |
|---|---|---|---|---|
| F2 | -0.28 | +0.016 | -0.069 | -0.050 |
| F3 | -2.68 | +0.112 | -0.068 | -0.065 |

## 7. Concentración del error de V en el mapa

El 10 % de los píxeles con más error aporta el 32 % del error cuadrático de V; el 20 %, el 47 %.

Los 10 píxeles con más error de V:

|   fila |   col |    lat |    lon |   altura | vertiente   | tipo_relieve   |   rmse_V |
|-------:|------:|-------:|-------:|---------:|:------------|:---------------|---------:|
|     14 |     9 |  -9.89 | -77.79 |  1811.63 | oeste       | valle          |     4.98 |
|     15 |    10 |  -9.86 | -77.76 |  2082.64 | oeste       | valle          |     4.77 |
|     14 |    10 |  -9.89 | -77.76 |  1996.62 | oeste       | valle          |     4.56 |
|     15 |    11 |  -9.86 | -77.73 |  2343.36 | oeste       | valle          |     4.21 |
|     14 |     8 |  -9.89 | -77.81 |  2130.22 | oeste       | ladera         |     4.2  |
|      4 |    15 | -10.16 | -77.62 |  2912.31 | oeste       | cresta         |     4.14 |
|      5 |    15 | -10.13 | -77.62 |  2697.86 | oeste       | ladera         |     4.14 |
|      4 |    14 | -10.16 | -77.65 |  3248.77 | oeste       | cresta         |     4.12 |
|      5 |    16 | -10.13 | -77.6  |  2210.1  | oeste       | valle          |     4.06 |
|     16 |    11 |  -9.83 | -77.73 |  2717.54 | oeste       | valle          |     4.06 |

## 8. ¿Error de toda la hora o patrón espacial?

Fracción del MSE explicada por el sesgo medio del dominio en cada hora: RH 0.20, T 0.11, U 0.03, V 0.02. Lo que no es sesgo común es patrón espacial (qué píxeles).

## 9. Diversidad de la mezcla: correlación del error de cada miembro con el de t3c

| variable | miembro | peso | RMSE | corr. del error |
|---|---|---|---|---|
| RH | t3c | 0.15 | 8.738 | 1.000 |
| RH | b3 | 0.22 | 8.873 | 0.942 |
| RH | u3 | 0.00 | 9.296 | 0.908 |
| RH | u2 | 0.01 | 9.892 | 0.842 |
| RH | rht | 0.47 | 8.695 | 0.956 |
| T | t3c | 0.04 | 0.856 | 1.000 |
| T | b3 | 0.00 | 0.881 | 0.935 |
| T | u3 | 0.10 | 0.867 | 0.928 |
| T | u2 | 0.14 | 0.938 | 0.809 |
| T | rht | 0.68 | 0.833 | 0.961 |
| U | t3c | 0.11 | 1.551 | 1.000 |
| U | b3 | 0.02 | 1.582 | 0.953 |
| U | u3 | 0.05 | 1.592 | 0.941 |
| U | u2 | 0.19 | 1.630 | 0.894 |
| U | vesp | 0.52 | 1.540 | 0.962 |
| V | t3c | 0.17 | 1.426 | 1.000 |
| V | b3 | 0.07 | 1.457 | 0.955 |
| V | u3 | 0.00 | 1.483 | 0.943 |
| V | u2 | 0.16 | 1.519 | 0.891 |
| V | vesp | 0.41 | 1.430 | 0.966 |

Con correlaciones de 0.93–0.97, mezclar modelos parecidos ya casi no reduce el error: hace falta un miembro que se equivoque distinto (otra arquitectura, otras entradas u otra pérdida), aunque solo sea igual de bueno.

## 10. Días con peor y mejor score (F2+F3)

Peores 6:

| día        |   score |   V (RMSE/c) | viento (GFS)   | sector   | humedad   |   vel. GFS media |
|:-----------|--------:|-------------:|:---------------|:---------|:----------|-----------------:|
| 2024-06-19 |   0.324 |        0.928 | moderado       | O        | medio     |            1.732 |
| 2024-06-20 |   0.384 |        0.854 | calmo          | O        | medio     |            1.375 |
| 2024-06-18 |   0.428 |        0.787 | calmo          | O        | medio     |            1.573 |
| 2024-06-03 |   0.439 |        0.706 | fuerte         | E        | seco      |            2.107 |
| 2024-06-21 |   0.461 |        0.766 | moderado       | E        | medio     |            1.499 |
| 2024-06-04 |   0.466 |        0.667 | fuerte         | E        | seco      |            2.427 |

Mejores 6:

| día        |   score |   V (RMSE/c) | viento (GFS)   | sector   | humedad   |   vel. GFS media |
|:-----------|--------:|-------------:|:---------------|:---------|:----------|-----------------:|
| 2024-06-30 |   0.556 |        0.583 | fuerte         | E        | medio     |            1.732 |
| 2024-06-13 |   0.561 |        0.61  | calmo          | N        | medio     |            1.562 |
| 2024-06-23 |   0.566 |        0.657 | calmo          | E        | medio     |            1.491 |
| 2024-06-09 |   0.567 |        0.609 | moderado       | E        | medio     |            1.772 |
| 2024-06-29 |   0.581 |        0.561 | calmo          | E        | humedo    |            1.634 |
| 2024-06-28 |   0.595 |        0.546 | calmo          | O        | humedo    |            1.407 |

Desviación del score diario: 0.060 (mín 0.324, máx 0.595).
