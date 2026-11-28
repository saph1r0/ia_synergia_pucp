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

## Notas del módulo de datos (27-11)
- El test es más seco, más ventoso y con más viento del este que el train (catálogo por hora):
  viento fuerte 33 % → 53 % de las horas, horas secas 33 % → 58 %, viento del E 50 % → 71 %.
  En F3 solo 30 de 112 horas evaluadas son de viento fuerte.
- `numpy.std` en float32 sobre millones de valores con media grande (T ≈ 280 K) es muy impreciso
  (15.5 en vez de 5.5). Normalizar siempre en float64 o con `pedir()`.
- `h_desde_reinicio` == `hora_utc` (el WRF se reinicia a las 00 UTC).
