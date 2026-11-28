# D10 · ¿Dónde y cuándo falla el viento? (tablas)

Modelo: ridge R01 (λ=5, GFS t−1..t+1), predicciones fuera de fold F1–F3, solo horas evaluadas (343 horas × 2450 píxeles). `% pérdida viento` = parte de Σ(error²/c²) de U y V que aporta cada grupo; compararla con `% datos`.

## Por zona / vertiente

| zona / vertiente   |   % datos |   RMSE U |   RMSE V |   RMSE vel |   % pérdida viento |
|:-------------------|----------:|---------:|---------:|-----------:|-------------------:|
| cordillera / este  |     39.47 |     1.42 |     1.27 |       1.28 |              24.66 |
| cordillera / oeste |     48.57 |     2.07 |     1.85 |       1.96 |              64.63 |
| costa / oeste      |     11.96 |     1.6  |     1.59 |       1.54 |              10.72 |

## Por banda de altura

| banda     |   % datos |   RMSE U |   RMSE V |   RMSE vel |   % pérdida viento |
|:----------|----------:|---------:|---------:|-----------:|-------------------:|
| 2000-3500 |     29.31 |     1.95 |     1.78 |       1.88 |              35.33 |
| 3500-4500 |     45.1  |     1.71 |     1.52 |       1.57 |              40.4  |
| <2000     |     11.96 |     1.6  |     1.59 |       1.54 |              10.72 |
| >4500     |     13.63 |     1.83 |     1.57 |       1.61 |              13.55 |

## Por tipo de relieve

| relieve   |   % datos |   RMSE U |   RMSE V |   RMSE vel |   % pérdida viento |
|:----------|----------:|---------:|---------:|-----------:|-------------------:|
| cresta    |     30.73 |     1.8  |     1.69 |       1.71 |              32.62 |
| ladera    |     39.27 |     1.66 |     1.57 |       1.58 |              35.61 |
| valle     |     30    |     1.92 |     1.6  |       1.74 |              31.77 |

## Por hora UTC (Lima)

| hora    |   % datos |   RMSE U |   RMSE V |   RMSE vel |   % pérdida viento |
|:--------|----------:|---------:|---------:|-----------:|-------------------:|
| 00 (19) |     12.54 |     0.26 |     0.19 |       0.23 |               0.22 |
| 03 (22) |     12.54 |     1.84 |     1.5  |       1.69 |              11.88 |
| 06 (01) |     12.24 |     1.87 |     1.64 |       1.78 |              12.97 |
| 09 (04) |     12.54 |     1.93 |     1.73 |       1.86 |              14.45 |
| 12 (07) |     12.54 |     1.99 |     1.76 |       1.94 |              15.18 |
| 15 (10) |     12.54 |     1.77 |     1.66 |       1.61 |              12.87 |
| 18 (13) |     12.54 |     1.84 |     1.66 |       1.6  |              13.25 |
| 21 (16) |     12.54 |     2.08 |     2.08 |       1.95 |              19.19 |

## Por régimen de viento GFS

| régimen   |   % datos |   RMSE U |   RMSE V |   RMSE vel |   % pérdida viento |
|:----------|----------:|---------:|---------:|-----------:|-------------------:|
| calmo     |     30.03 |     1.7  |     1.47 |       1.61 |              25.91 |
| fuerte    |     31.49 |     1.96 |     1.86 |       1.8  |              40.09 |
| moderado  |     38.48 |     1.69 |     1.51 |       1.6  |              33.99 |

## Por sector de donde viene el viento GFS

| sector   |   % datos |   RMSE U |   RMSE V |   RMSE vel |   % pérdida viento |
|:---------|----------:|---------:|---------:|-----------:|-------------------:|
| E        |     59.18 |     1.79 |     1.56 |       1.67 |              56.86 |
| N        |      7    |     1.68 |     1.58 |       1.55 |               6.47 |
| O        |     27.11 |     1.86 |     1.81 |       1.74 |              32.15 |
| S        |      6.71 |     1.49 |     1.31 |       1.46 |               4.52 |

## Por fold

| fold   |   % datos |   RMSE U |   RMSE V |   RMSE vel |   % pérdida viento |
|:-------|----------:|---------:|---------:|-----------:|-------------------:|
| F1     |     32.36 |     1.75 |     1.51 |       1.6  |              29.47 |
| F2     |     34.99 |     1.79 |     1.65 |       1.66 |              35.88 |
| F3     |     32.65 |     1.81 |     1.68 |       1.74 |              34.66 |

## Velocidad: el ridge no alcanza los vientos fuertes del WRF

|   vel WRF |   vel ridge |   vel GFS interp |   p99 WRF |   p99 ridge |   p99 GFS |
|----------:|------------:|-----------------:|----------:|------------:|----------:|
|      3.17 |        2.82 |             1.74 |     10.21 |        9.16 |      4.61 |

| vel WRF (m/s)   |   sesgo vel (ridge-WRF) |   % datos |
|:----------------|------------------------:|----------:|
| (0, 2]          |                    0.27 |     36.36 |
| (2, 4]          |                   -0.25 |     35.32 |
| (4, 6]          |                   -0.77 |     16.8  |
| (6, 8]          |                   -1.48 |      7.63 |
| (8, 10]         |                   -2.52 |      2.74 |
| (10, 40]        |                   -4.55 |      1.14 |

## Correlación (por píxel) entre RMSE del viento y descriptores del relieve

|                   |   corr |
|:------------------|-------:|
| altura            |   0.05 |
| pendiente         |   0.13 |
| curvatura         |   0.04 |
| tpi_r3            |   0.01 |
| tpi_r9            |   0.11 |
| desnivel_subcelda |   0.05 |
| abrigo_este       |   0.16 |
| abrigo_oeste      |  -0.23 |

Figuras: `figs/d10/mapas_error_viento.png`, `figs/d10/error_viento_por_hora.png`.
