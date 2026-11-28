# Registro de experimentos · SynergIA

Juez único: `experiments/datos.py` → `folds()` (F1 17–31 may, F2 1–15 jun, F3 16–30 jun; ventana
expansiva, embargo 24 h) y `score()` (constantes oficiales). Solo horas 00, 03, …, 21 UTC.
Regla: una mejora < 0.005 en CV es ruido; a igualdad, gana el más simple. El LB no elige hiperparámetros.

| fecha | autor | id | modelo | features | CV medio | std | F3 | RH | T | U | V | LB | nota |
|-------|-------|----|--------|----------|----------|-----|----|----|---|---|---|----|------|
| 26-11 | Sophia | R01 | ridge λ=5 por (hora, píxel) | gfs t−1..t+1 | 0.410 | 0.021 | 0.404 | 10.72 | 1.03 | 1.78 | 1.61 | 0.4294 | sub #1 (`sub1_moslin.py`) |
| 27-11 | Angelo | R02 | ridge λ=5 (R01 vía `datos.py`) | gfs t−1..t+1 | 0.4097 | 0.0213 | 0.4034 | 10.73 | 1.031 | 1.784 | 1.613 | – | D1/D2: el juez nuevo reproduce R01 (dif. 0.0001 por redondeo) |
| 27-11 | Angelo | R03 | ridge λ=5 | gfs t−2..t+2 | 0.4102 | 0.0225 | 0.4058 | 10.59 | 1.022 | 1.791 | 1.625 | – | +0.0005 vs R02 → ruido |
| 27-11 | Angelo | R04 | ridge λ=5 | gfs t−1..t+1 + secuencia_dia | 0.4061 | 0.0322 | 0.4114 | 10.55 | 1.016 | 1.811 | 1.653 | – | mejora RH/T y F3, empeora U/V (sobreajuste: ~120 muestras por ridge). No descarta la feature para LightGBM/U-Net (M3, M8) |
| 27-11 | Angelo (M1) | R05 | ridge por (hora, píxel), λ por variable: RH/T 10, U/V 100 | gfs t−2..t+2 | 0.4230 | 0.0181 | 0.4107 | 10.58 | 1.020 | 1.734 | 1.565 | – | M1/M2. Grilla λ 0.1–1000 × ventana en `oof/m1_grilla.tsv`; el viento pide λ alto (sobreajuste por píxel) |
| 27-11 | Angelo (M3) | R06 | R05 + LightGBM residual, early stopping (últimos 5 días) | R05 + gfs t−2..t+2, secuencia_dia, hora, dem_desc, abrigo, viento_relieve, contexto de la hora | 0.4287 | 0.0178 | 0.4105 | 10.49 | 0.993 | 1.716 | 1.566 | – | early stopping corta en 1–30 iteraciones: 40 h de parada son muy ruidosas |
| 27-11 | Angelo (M3/M4) | R07 | R05 + LightGBM residual, iteraciones fijas por variable (Optuna, 10 pruebas) | igual que R06 | 0.4412 | 0.0174 | 0.4229 | 10.11 | 0.949 | 1.700 | 1.549 | – | +0.018 vs R05. Params en `oof/m4_mejores.json`. Test: no desplaza la RH (53.2 % jul), sube p99 del viento 9.7→10.0 |
| 27-11 | Angelo (M7) | R08 | U-Net residual v0 (40 ép., 1 semilla) | gfs t−2..t+2, dem, hora | 0.4057 | 0.0196 | 0.4052 | – | – | – | – | – | se sobreajusta: pico en ép. 10–15 y luego cae bajo el ridge (sobre todo RH) |
| 27-11 | Angelo (M8) | R09 | U-Net + ridge y coordenadas como entrada (15 ép., 1 semilla) | v0 + ridge + coords | 0.4410 | 0.0208 | 0.4181 | – | – | – | – | – | el ridge como entrada ancla la RH |
| 27-11 | Angelo (M8/M9) | R10 | U-Net combinada (25 ép., wd 0.05, drop 0.3, 3 semillas) | R09 + dem_desc + viento_relieve + dem_abrigo | 0.4593 | 0.0186 | 0.4480 | – | – | – | – | – | promediar 3 semillas aporta ~+0.02 |
| 27-11 | Angelo (M8) | R11 | R10 + rama global (GFS 17×13 → FiLM) | R10 + GFS completo | 0.4584 | 0.0175 | 0.4477 | – | – | – | – | – | no mejora sola (ruido) |
| 27-11 | Angelo (M10) | R12 | ensamble ridge + LGBM (R07) + R10 + R11, pesos por variable fuera de fold | – | 0.4642 | 0.0179 | 0.4518 | 9.65 | 0.916 | 1.635 | 1.480 | – | mejor hasta ahora; pesos: U-Net ~70 %, LGBM 15–30 %, ridge ~0 |

## Notas del módulo de datos (27-11)
- El test es más seco, más ventoso y con más viento del este que el train (catálogo por hora):
  viento fuerte 33 % → 53 % de las horas, horas secas 33 % → 58 %, viento del E 50 % → 71 %.
  En F3 solo 30 de 112 horas evaluadas son de viento fuerte.
- `numpy.std` en float32 sobre millones de valores con media grande (T ≈ 280 K) es muy impreciso
  (15.5 en vez de 5.5). Normalizar siempre en float64 o con `pedir()`.
- `h_desde_reinicio` == `hora_utc` (el WRF se reinicia a las 00 UTC).

## Notas del eje espacio (27-11, D8–D12)
- `descriptores_dem()` (8 del plan) + extra `dem_abrigo` (índice Sx este/oeste, feature aparte para ablación).
  La velocidad media del WRF es mayor en crestas: corr con tpi_r9 +0.28, desnivel_subcelda +0.25, abrigo_oeste −0.24.
- El dominio no llega a la Amazonía: zona `selva` queda vacía (0 píxeles); se agregó `vertiente` (oeste/este de la divisoria).
- D10 (`informe_D10_viento.md`): el ridge subestima vientos > 6 m/s (−1.5 a −4.5 m/s); 20 % de los píxeles = 45 % de la
  pérdida del viento; vertiente oeste = 61 % de píxeles y 75 % de la pérdida; peor hora 21 UTC; 00 UTC casi perfecta.
- D12: `err_ridge_*` llenos con la OOF de R01 (`oof/ridge_R01_oof.npz`). Cuando Sophia entregue M2, re-llenar con
  `D.llenar_err_ridge("experiments/oof/<su_oof>.npz")`. Ojo: regenerar un catálogo borra esas columnas.

## Notas de modelado tabular (27-11, M1–M5)
- Ridge cross-fit (bloques de 7 días, embargo 24 h) para entrenar residuos honestos: score del ridge
  in-sample 0.54 vs cross-fit 0.47 vs val 0.42. Sin esto, el residuo que ven LightGBM/U-Net sería ~40 % menor.
- Desviación del plan 6.2.2: el LightGBM no usa early stopping con los últimos 5 días; usa iteraciones fijas
  por variable elegidas por la CV (CV 0.4287 → 0.4412). Nunca se entrena con el bloque evaluado.
- Optuna detenido en 10 de 40 pruebas: mejor 0.4366 vs 0.4350 de la configuración inicial (< 0.005 = ruido).
- Importancia: lo que más usa el LightGBM es el contexto de gran escala de la hora (viento/humedad media del GFS).
