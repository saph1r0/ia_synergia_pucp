# Análisis de la submission #6 (LB 0.50479) · F2 y F3

Mezcla T3c + B3 + #3 + #2 con los pesos del envío (`submissions/sub_06_mezcla_t3c_b3_u3_u2.json`).
Generado con `experiments/a2_analisis_sub6.py`. Score = 1 − ¼ Σ RMSE_v / c_v.

## 1. Pérdida por variable (RMSE/c)

| | RH | T | U | V | score |
|---|---|---|---|---|---|
| #6 (F2+F3) | 0.342 | 0.408 | 0.574 | 0.680 | 0.4988 |
| RMSE | 8.68 % | 0.843 K | 1.538 m/s | 1.420 m/s | |

Parte de la pérdida: RH 17 %, T 20 %, U 29 %, V 34 %

## 2. Por hora UTC (Lima)

| hora | RH | T | U | V | score |
|---|---|---|---|---|---|
| 00 (19) | 0.200 | 0.186 | 0.110 | 0.108 | 0.849 |
| 03 (22) | 0.316 | 0.402 | 0.601 | 0.626 | 0.514 |
| 06 (01) | 0.367 | 0.464 | 0.635 | 0.712 | 0.455 |
| 09 (04) | 0.407 | 0.503 | 0.623 | 0.736 | 0.433 |
| 12 (07) | 0.422 | 0.441 | 0.641 | 0.737 | 0.440 |
| 15 (10) | 0.327 | 0.387 | 0.562 | 0.680 | 0.511 |
| 18 (13) | 0.302 | 0.379 | 0.566 | 0.717 | 0.509 |
| 21 (16) | 0.347 | 0.425 | 0.653 | 0.852 | 0.431 |

## 3. Por régimen de la hora (GFS)

| grupo | % horas | V (RMSE/c) | score |
|---|---|---|---|
| regimen_viento = calmo | 28 % | 0.647 | 0.498 |
| regimen_viento = fuerte | 33 % | 0.765 | 0.465 |
| regimen_viento = moderado | 40 % | 0.626 | 0.531 |
| sector_viento = E | 58 % | 0.645 | 0.507 |
| sector_viento = N | 7 % | 0.643 | 0.523 |
| sector_viento = O | 29 % | 0.770 | 0.467 |
| sector_viento = S | 6 % | 0.581 | 0.556 |
| regimen_humedad = humedo | 6 % | 0.644 | 0.501 |
| regimen_humedad = medio | 47 % | 0.644 | 0.509 |
| regimen_humedad = seco | 47 % | 0.718 | 0.489 |

Mezcla del test (horas evaluadas): viento fuerte 53 %, seco 58 %, del este 71 %.

## 4. Por zona del mapa

| grupo | % píxeles | RH | T | U | V | score |
|---|---|---|---|---|---|---|
| vertiente = este | 39 % | 0.299 | 0.357 | 0.451 | 0.537 | 0.589 |
| vertiente = oeste | 61 % | 0.368 | 0.438 | 0.642 | 0.759 | 0.448 |
| tipo_relieve = cresta | 31 % | 0.370 | 0.415 | 0.562 | 0.710 | 0.485 |
| tipo_relieve = ladera | 39 % | 0.333 | 0.394 | 0.526 | 0.656 | 0.523 |
| tipo_relieve = valle | 30 % | 0.324 | 0.419 | 0.643 | 0.679 | 0.484 |
| banda_altura = 2000-3500 | 29 % | 0.314 | 0.422 | 0.652 | 0.752 | 0.465 |
| banda_altura = 3500-4500 | 45 % | 0.353 | 0.381 | 0.537 | 0.633 | 0.524 |
| banda_altura = <2000 | 12 % | 0.297 | 0.493 | 0.530 | 0.673 | 0.502 |
| banda_altura = >4500 | 14 % | 0.398 | 0.383 | 0.551 | 0.673 | 0.499 |

## 5. Viento: sesgo de velocidad por rango de velocidad real del WRF

| velocidad WRF (m/s) | % datos | sesgo #6 (m/s) |
|---|---|---|
| (0, 2] | 35.5 % | +0.11 |
| (2, 4] | 35.7 % | -0.36 |
| (4, 6] | 17.0 % | -0.80 |
| (6, 8] | 7.8 % | -1.39 |
| (8, 10] | 2.8 % | -2.14 |
| (10, 40] | 1.2 % | -3.69 |

Velocidad media: WRF 3.21, #6 2.77, GFS 1.77 m/s; p99: WRF 10.33, #6 8.90.

Error de dirección (vientos > 4 m/s): mediana |Δ| 9°, p90 35°.

## 6. Sesgo medio por fold

| fold | RH | T | U | V |
|---|---|---|---|---|
| F2 | -0.28 | +0.023 | -0.071 | -0.059 |
| F3 | -2.68 | +0.114 | -0.065 | -0.071 |

## 7. Concentración del error de V en el mapa

El 10 % de los píxeles con más error aporta el 32 % del error cuadrático de V; el 20 %, el 47 %.

Los 10 píxeles con más error de V:

|   fila |   col |    lat |    lon |   altura | vertiente   | tipo_relieve   |   rmse_V |
|-------:|------:|-------:|-------:|---------:|:------------|:---------------|---------:|
|     14 |     9 |  -9.89 | -77.79 |  1811.63 | oeste       | valle          |     4.9  |
|     15 |    10 |  -9.86 | -77.76 |  2082.64 | oeste       | valle          |     4.79 |
|     14 |    10 |  -9.89 | -77.76 |  1996.62 | oeste       | valle          |     4.55 |
|     15 |    11 |  -9.86 | -77.73 |  2343.36 | oeste       | valle          |     4.29 |
|     16 |    11 |  -9.83 | -77.73 |  2717.54 | oeste       | valle          |     4.17 |
|     14 |     8 |  -9.89 | -77.81 |  2130.22 | oeste       | ladera         |     4.17 |
|      4 |    15 | -10.16 | -77.62 |  2912.31 | oeste       | cresta         |     4.09 |
|      4 |    14 | -10.16 | -77.65 |  3248.77 | oeste       | cresta         |     4.08 |
|      5 |    15 | -10.13 | -77.62 |  2697.86 | oeste       | ladera         |     4.08 |
|      5 |    16 | -10.13 | -77.6  |  2210.1  | oeste       | valle          |     3.98 |

## 8. ¿Error de toda la hora o patrón espacial?

Fracción del MSE explicada por el sesgo medio del dominio en cada hora: RH 0.20, T 0.12, U 0.03, V 0.03. Lo que no es sesgo común es patrón espacial (qué píxeles).
