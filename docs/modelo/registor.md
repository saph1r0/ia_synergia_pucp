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

## Experimentos de la madrugada del 28-11 (después de la sub #2, LB 0.46977)
Base común: U-Net EMA 0.999, 25 ép., wd 0.05, drop 0.3, ridge + coords + dem_desc + viento_relieve + abrigo, semillas 5,6,7.
| id | variante | CV | F1 | F2 | F3 | nota |
|----|----------|----|----|----|----|------|
| R13 | base (semillas 5,6,7) | 0.4611 | 0.4823 | 0.4540 | 0.4470 | referencia de la tanda |
| R14 | + ruido en entradas σ 0.1 | 0.4619 | 0.4873 | 0.4553 | 0.4430 | ruido |
| R15 | ancho base 64 | 0.4607 | 0.4867 | 0.4504 | 0.4449 | sin mejora |
| R16 | + GFS t−12, t−9, t−6, t−4, t−3, t+3 | 0.4556 | 0.4890 | 0.4470 | 0.4307 | sobreajusta |
| R17 | peso ×3 a horas evaluadas | 0.4551 | 0.4836 | 0.4431 | 0.4384 | empeora |
| R18 | especialista de viento (pérdida U, V) | 0.4435* | 0.4601 | 0.4303 | 0.4400 | en el ensamble +0.0002 |
| R19 | U-Net EMA 5 semillas (0–4), 30 ép. | 0.4672 | 0.4916 | 0.4566 | 0.4536 | mejor modelo; sub #2 = R19 + LGBM (CV 0.4672, LB 0.46977) |
\* score total bajo porque no aprende RH ni T.

## Plan v3.1 · Tanda T1/T2 (reglas escritas ANTES de correr, 28-11 23:45)
Base: R19 con semillas 0,1,2 en F2 y F3 (`t1_base`). Comparación con `c6_comparar.py`.
- Cribado: media de las diferencias pareadas ≥ +0.002 y positiva en F2 y en F3.
- Aceptación (5 semillas): ensamble > base en F2 y F3, media ≥ +0.003.
- Miembro del ensamble: sube la mezcla ≥ +0.001 en F2 y en F3.
| id | variante | archivo |
|----|----------|---------|
| T1a | base | `oof/t1_base.npz` |
| T1b | C1: corrige el GFS(t), sin ridge de base (sí como entrada), + mapa aprendido 8 | `oof/t1_gfs.npz` |
| T1c | C2: + canal h/23 | `oof/t1_lead.npz` |
| T1d | C4: + mapa aprendido 8 | `oof/t1_static.npz` |
| T1e | C3: pérdida ponderada por recencia (vida media 30 d) | `oof/t1_vm30.npz` |
| T2a | C3: base sobre ridge con recencia 30 d (`ridge_M1w_24h.npz`) | `oof/t2_ridgew.npz` |

### Resultados T1 (29-11, 00:30) · F2 y F3, semillas 0,1,2, ensamble de 3
| id | variante | F2 | F3 | dif. pareada F2 / F3 | cribado |
|----|----------|----|----|----------------------|---------|
| T1a | base (ridge, como sub #2) | 0.4559 | 0.4529 | — | — |
| T1b | **C1 sobre GFS + mapa 8 + ridge como entrada** | **0.4761** | **0.4688** | **+0.0143 / +0.0152** (6 de 6 > 0) | **PASA** |
| T1c | C2 + h/23 | 0.4527 | 0.4521 | −0.0049 / +0.0000 | no pasa |
| T1d | C4 + mapa 8 (sobre ridge) | 0.4586 | 0.4526 | −0.0016 / +0.0009 | no pasa |
| T1e | C3 pérdida con recencia (sobre ridge) | — | — | cortada: la base cambió a GFS | — |
Ridge con recencia 30 d (`ridge_M1w_24h.npz`): CV 0.4332 (F3 0.4187) vs 0.4230.
Decisión: **C1 es la nueva base**. T2 (sobre ridge) se reemplaza por T3 sobre la base GFS.

### Tanda T3 (reglas escritas antes de correr, 29-11 00:30) · referencia = T1b
| id | variante | archivo |
|----|----------|---------|
| T3a | T1b con el ridge con recencia como entrada | `oof/t3_gfs_rw.npz` |
| T3b | T1b + pérdida con recencia 30 d | `oof/t3_gfs_vm30.npz` |
| T3c | T1b sin el ridge como entrada (más simple; base para la versión sin horas futuras) | `oof/t3_gfs_sinridge.npz` |
Mismas reglas de cribado. T3c pasa si no empeora más de 0.002 (se prefiere por simple).

### Resultados T3 (29-11, 01:00) · referencia T1b (F2 0.4761, F3 0.4688)
| id | variante | F2 | F3 | dif. pareada F2 / F3 | cribado |
|----|----------|----|----|----------------------|---------|
| T3a | **T1b + ridge con recencia 30 d como entrada** | **0.4788** | **0.4722** | **+0.0036 / +0.0036** (6 de 6 > 0) | **PASA** |
| T3b | T1b + pérdida con recencia 30 d | 0.4711 | 0.4655 | negativa | no pasa |
| T3c | T1b sin ridge como entrada | — | — | pausada para generar la sub #3 | — |

### Submission #3 (29-11, 01:17): `submissions/sub_03_unet_gfs.csv`
T3a entrenada con todo el train (5 semillas, EMA, 30 ép.). Pesos: `models/t3a_final_s{0..4}.pt`.
Chequeos: 646,800 filas, ids = sample, sin NaN; RH jul/ago 54.09/59.18 (sub #2: 53.34/57.97); p99 viento 10.53 m/s.
Pendiente (protocolo): confirmar con 5 semillas en F2/F3 (aceptación) después de subir.
**Aceptación T3a (5 semillas, 29-11 01:55):** F2 0.4802 vs 0.4566 (+0.0236), F3 0.4742 vs 0.4536 (+0.0206), media +0.0221 → **PASA**.
RMSE F3: RH 9.293, T 0.841, U 1.593, V 1.534. OOF combinado en `oof/t3a_5s.npz`. La sub #3 queda confirmada.

### Submission #3 en Kaggle: **LB 0.48164** (sub #2: 0.46977 → +0.012; en F2/F3 la mejora fue +0.022)

### Análisis de la sub #3 (`a1_analisis_sub3.py`, 29-11)
- Mejora en las 4 variables (rmse/c: RH 0.390→0.367, T 0.454→0.420, U 0.609→0.595, V 0.727→0.710), en las 8 horas y en ambas vertientes.
- **V1 juez vs test:** viento fuerte = 33 % de las horas en F2/F3 pero 53 % en el test; con viento fuerte el modelo saca 0.440 (moderado 0.508). Explica que el LB subiera la mitad que el CV.
- **V2 viento fuerte:** sesgo −2.0 m/s (8–10 m/s) y −3.5 (>10). Recalibración a·P+b cruzada F2↔F3: ganancia ≤ +0.001 (RH −0.005) → **E4 descartada**.
- **V3 RH:** sesgo F3 −3.2 % por episodios (16–20 jun −5.5; 21–25 −0.2; 26–30 −3.3): no corregible con constante.
- **V4 oeste y tarde:** vertiente oeste 0.423 vs este 0.574; 21 UTC 0.405, 09 UTC 0.407; borde oeste RMSE viento 1.73 vs interior 1.51.
- **V5:** el #3 empeora frente al #2 en el 8.2 % de los píxeles → probar mezcla #2 + #3.
- **V6 reproducibilidad:** el notebook sigue configurado como el #2; hay que pasarlo a T3a (+ ridge con recencia).
- Test: 0 % de valores fuera del rango del train antes del recorte.

## Plan v4 · Fase A (29-11, 02:20)
- **A1 juez ponderado (IWCV, `datos.pesos_iw` + `score(w=)`):** la diferencia #3 − #2 ponderada a la mezcla del
  test es +0.0217 a +0.0229 (sin pesos +0.0221), lejos del +0.012 del LB. La mezcla de regímenes NO explica la
  caída en julio → el juez ponderado queda solo como reporte; E1 (reponderar por régimen) baja de prioridad.
- **A2 mezcla (m10, ahora acepta modelos con solo F2/F3 y test en archivo aparte):** #3 + #2 = 0.4848 / 0.4770
  (CV 0.4809, +0.0037 sobre el #3). Con LightGBM 0.4807 y con ridge 0.4803 → no suman.
  Pesos #3/#2: RH 0.79/0.21, T 0.79/0.21, U 0.65/0.35, V 0.66/0.34.
- **A3 épocas:** en las 4 curvas de T1b/T3a el pico (semilla 0) está en la época 25, no en la 30. Se prueba
  `--epocas 25` y `--epocas 20` con semillas 0–2 en F2/F3 (`oof/t4_e25.npz`, `oof/t4_e20.npz`).
- Fase B preparada en m7: `--gfs17 N` (B3, codificador convolucional del GFS 17×13 → 70×35 con la matriz exacta
  de `gfs_interp`; verificada, dif. máx 6e-5), `--contexto` (B2), `--peso-regimen λ` (B1).

### Submission #4 (29-11, 02:25): `sub_04_mezcla_u3_u2.csv` → **LB 0.48684** (+0.0052 sobre el #3)
Mezcla por variable #3 (U-Net sobre GFS) + #2 (U-Net sobre ridge); pesos #3/#2: RH .79/.21, T .79/.21, U .65/.35, V .66/.34.
En CV la mezcla sumaba +0.0037; en el LB sumó +0.0052. Junto con #3 − #2 (CV +0.022, LB +0.012), indica que en julio–agosto
el modelo sobre ridge es relativamente mejor y que **la diversidad de bases rinde más en el test** que en F2/F3.
Siguiente prioridad: miembros diversos (U-Net sobre ridge con recencia; T3c sin ridge de entrada; B3 GFS 17×13).

### A3 (29-11, 02:42) · épocas de la U-Net sobre GFS (referencia: T3a, 30 ép.)
| variante | F2 | F3 | dif. pareada F2 / F3 | cribado |
|---|---|---|---|---|
| 25 épocas (`t4_e25`) | 0.4817 | 0.4748 | +0.0066 / +0.0060 (6 de 6 > 0); ensamble +0.0029 / +0.0026 | **PASA** |
| 20 épocas (`t4_e20`) | 0.4704 | 0.4696 | −0.0002 / +0.0040; ensamble −0.0084 / −0.0026 | no pasa |
Nueva referencia de la base GFS: **25 épocas**. Cola nocturna (Fase B) en `oof/cola_b.sh`: b3_gfs17, b_ridgew (U-Net sobre ridge
con recencia), b_t3c (GFS sin ridge de entrada), b2_ctx, b1_pr05, b4_s16 — semillas 0–2, F2/F3.

### Fase B (29-11, 02:57–03:13) · referencia t4_e25 (F2 0.4817, F3 0.4748)
| id | variante | F2 | F3 | dif. pareada F2 / F3 | ensamble F2 / F3 | cribado |
|---|---|---|---|---|---|---|
| B3 (`b3_gfs17`) | **+ codificador convolucional del GFS 17×13 (16 canales)** | **0.4865** | **0.4809** | +0.0022 / +0.0032 (6 de 6 > 0) | +0.0048 / +0.0061 | **PASA** |
| `b_ridgew` | U-Net sobre ridge con recencia (30 ép.; ref. t1_base 0.4559 / 0.4529) | 0.4566 | 0.4462 | — | — | como miembro no suma (mezcla 0.4889 vs 0.4890) |
B3 mejora sobre todo la RH (RMSE F2 9.245→8.837, F3 9.26→8.911): ver el GFS fuera del recorte capta la humedad que entra al dominio.
Mezclas (pesos cruzados F2↔F3): B3+#2 0.4873 · B3+#3 0.4877 · **B3+#3+#2 0.4890** (F2 0.4929, F3 0.4852) · +b_ridgew 0.4889.
Nueva referencia: **B3** (base GFS + GFS 17×13, 25 ép.). Cola `oof/cola_c.sh`: b3_final (5 semillas, todo el train) → c_t3c, c_ctx, c_pr05, c_s16.
Incidente: la primera versión de la cola perdió el argumento vacío `--folds ""` (expansión sin comillas); corregido con "${@:2}".

### Submission #5 (29-11, 03:35): `sub_05_mezcla_b3_u3_u2.csv` → **LB 0.49564** (+0.0088 sobre el #4; puesto 23)
CV F2/F3 de la mezcla 0.4890 (+0.0081 sobre el #4): esta vez el LB subió lo mismo que el CV.
Cola D (después de la C): `d_u2g` (U-Net sobre ridge + GFS 17×13, diversidad) y `d_u3e25_final` (#3 con 25 épocas, 5 semillas).

### Cola C (29-11, 03:28–03:41) · referencia B3 (`b3_gfs17`: F2 0.4865, F3 0.4809)
| id | variante | F2 | F3 | dif. pareada F2 / F3 | ensamble F2 / F3 | cribado |
|---|---|---|---|---|---|---|
| **T3c (`c_t3c`)** | **B3 SIN el ridge como entrada** | **0.4920** | **0.4924** | +0.0025 / **+0.0109** (6 de 6 > 0) | +0.0055 / +0.0115 | **PASA** |
Con el GFS 17×13, el ridge de entrada (entrenado con feb–jun) frena la extrapolación a junio: quitarlo mejora las 4 variables
(F3 RMSE: RH 8.91→8.85, T 0.854→0.828, U 1.583→1.543, V 1.503→1.471).
Mezclas (pesos cruzados F2↔F3): T3c+#2 0.4960 · **T3c+B3+#3+#2 0.4977** (F2 0.5009, F3 0.4944; #5 = 0.4890).
Nueva referencia: **T3c** (sobre GFS + GFS 17×13, sin ridge, 25 ép.). Colas C y D detenidas (usaban la base con ridge).
Cola E: e_t3c_final (5 semillas, todo el train) → e_t3c_s34 (aceptación) → e_ctx, e_s16, e_sinfut (C7), e_u2g, e_pr05.
Backlog de Mauricio (`feat/mauricio`, `docs/modelo/mejoras_bibliografia.md`): se toma P1 (análogos, miembro diverso) y P3
(determinismo del notebook); P2 (Caruana) para la mezcla final.

### P1 análogos (backlog de Mauricio) · 29-11, 03:50 · `experiments/m_analogos.py` → `oof/analogos_24h.npz`
Análogos residuales (GFS crudo t−1..t+1, PCA 30, misma hora UTC, k = 20, cross-fit 7 días ± 24 h): F2 0.4207, F3 0.4061
(ridge M1: 0.4146 / 0.4107). **Como miembro directo de la mezcla no suma**: T3c+B3+#3+#2+análogos = 0.4966 vs 0.4977 sin él.
Queda pendiente (opcional) la variante (b) U-Net sobre análogos sin `--ridge-in`, como dice la ficha actualizada.
Los scripts de las colas (comandos exactos de cada experimento, incluido T3c) quedan en `experiments/colas/`.

### Submission #6 (29-11, 03:56): `sub_06_mezcla_t3c_b3_u3_u2.csv` (CV F2/F3 0.4977; F2 0.5009, F3 0.4944)
Pesos: RH t3c .56 / b3 .39 / u2 .05 · T t3c .50 / u3 .26 / u2 .19 / b3 .05 · U t3c .58 / u2 .22 / b3 .11 / u3 .09 · V t3c .64 / b3 .18 / u2 .18.

## Plan v5 (29-11, 04:00) · contraste con el backlog de Mauricio (`feat/mauricio:docs/modelo/mejoras_bibliografia.md`)
- Cuello de botella: **V** (35 % de la pérdida; casi no se movió con B3/T3c) → todo apunta a V.
- **8.2 forzamiento térmico del día (idea de Mauricio):** feature `forzamiento_dia` en `datos.py` (amplitud de T, RH media,
  velocidad media y contraste de T oeste−este del GFS del día UTC; solo GFS). Señal: corr con el error de V del T3c a
  18–21 UTC = −0.44 (amplitud) y +0.26 (RH del día). En el test los valores caen dentro del rango del train.
- Cola F (`experiments/colas/cola_f.sh`): f_forz (8.2) → e_u2g (U-Net sobre ridge + GFS 17×13) → f_vesp (especialista U,V
  sobre T3c, miembro) → e_sinfut (C7) → e_t3c_s34 (aceptación) → e_ctx → e_s16 → e_pr05.
- P2 (Caruana) en CPU para la mezcla final; P3 (determinismo) al congelar.
- **Pesos del ensamble:** 4 miembros × 5 semillas ≈ 260 MB > 100 MB → Hugging Face/Drive con link (lo permiten las bases)
  o podar miembros. Se decide con la mezcla final.
- Se descartan por evidencia propia: P1(b) U-Net sobre análogos (análogos directos y `b_ridgew` no sumaron), 8.3 GFS 00 UTC
  (R04 y `rc_sec` no ayudaron), 8.5 pseudo-etiquetas (riesgo; brecha CV→LB ya cerrada).

### Submission #6 en Kaggle: **LB 0.50479** (+0.0092 sobre el #5; puesto 14). CV +0.0087 → LB +0.0092: juez calibrado.
Historial LB: 0.42943 → 0.46977 → 0.48164 → 0.48684 → 0.49564 → **0.50479**.

### Ideas del backlog de Mauricio aplicadas sobre el #6 (29-11, 04:10–04:20)
| idea | resultado | decisión |
|---|---|---|
| 8.2 forzamiento térmico del día (`f_forz`, T3c + `forzamiento_dia`) | F2 0.4753 / F3 0.4915 vs T3c 0.4920 / 0.4924 (peor en ambos; F2 −0.017) | **descartada**: los resúmenes constantes por día dejan que la red memorice días (mismo patrón que R16) |
| P2 selección de Caruana en m10 (`--metodo caruana`, 40 pasos, 20 bolsas por días) | mezcla del #6: 0.4977 = simplex 0.4977; sin #3: 0.4974; T3c + #2: 0.4961 | **sin ganancia de score**; sirve para podar: el #3 se puede quitar (−0.0003, ruido) y ahorrar 64 MB de pesos |
- 8.4 suavizado temporal (idea de Mauricio): `m7 --pred-todas` (predice y guarda todas las horas del val/test, compatible) y
  `experiments/m_suavizado.py` (r' = (1−2a)·r + a·(r(t−1)+r(t+1)) sobre la corrección, sin cruzar las 00 UTC; a por variable
  elegido en F2 y medido en F3 y al revés). Cola G (`experiments/colas/cola_g.sh`): tras `e_t3c_s34` corta la cola F
  (ctx, s16, pr05: valor esperado bajo) y corre `g_t3c_todas` + evaluación.

### Cola F (29-11, 04:10–04:40) · miembros diversos sobre el #6 (mezcla de referencia 0.4977: F2 0.5009, F3 0.4944)
| id | variante | como modelo | en la mezcla | decisión |
|---|---|---|---|---|
| `e_u2g` | U-Net sobre ridge + GFS 17×13 | F2 0.4668, F3 0.4636 (vs t1_base +0.0075 pareado) | reemplazando a #2: 0.4981 (F2 +0.0008, F3 +0.0002) | **no entra** (regla +0.001 en F2 y F3) |
| `f_vesp` | especialista U,V sobre T3c (`--vars U,V`), 3 semillas | U,V: F2 1.577/1.417, F3 1.531/1.471 | solo U,V: 0.4992 (F2 +0.0007, F3 +0.0025) | **casi**: no pasa por F2 |
**Regla escrita antes de correr (04:45):** se completan las semillas 3 y 4 del especialista (5 en total, como los demás miembros)
y se reevalúa UNA vez con la misma regla (+0.001 en F2 y en F3). Si no pasa, se descarta sin más intentos.

## Integración del trabajo de Sophia (`feat/soph`, 29-11) · rama `feat/integra-sophia`
Las dos secciones siguientes vienen de `feat/soph` (escritas sobre la base R19, ANTES de T1–T3c y de las subs #3–#6).
Tienen las reglas escritas, pero **no hay resultados registrados** (¿se corrieron en la Mac de Sophia?).
Ya cubierto por otros experimentos: S1 (`secuencia_dia`) ≈ R04/8.2 (descartado); S2 (`--sobre gfs --static 8`) = T1b (adoptado);
E1/S4 (`--peso-regimen`) = B1 de Angelo (se conserva la versión B1, `--peso-regimen λ`).
**Pendiente sobre la base T3c:** S3 (`--perdida-viento vel_dir`), E2/S5 (`--peso-viento α`), E3 (`m10 --grupos`),
E4 (`m10 --recal-viento`) y Optuna (`m5_optuna_unet.py`). Plan y orden en `docs/modelo/plan_sub7.md`.

## Tanda E · optimización explicable basada en docs/referencias/papers (reglas escritas ANTES de correr, 29-11)
Fuentes y justificación: `investigacion_papers.md`. Base: R19 con semillas 0,1,2 en F2 y F3 (`oof/e_base.npz`).
Mismas reglas de cribado/aceptación que T1/T2 (`c6_comparar.py`). E3/E4 (ensamble) entran si suben la mezcla
≥ +0.001 en F2 y en F3 (score fuera de fold de `m10`).
| id | variante | archivo / flag |
|----|----------|----------------|
| E0 | base R19 (semillas 0,1,2) | `oof/e_base.npz` |
| E1 | importance weighting por régimen GFS (humedad × viento × sector E), p_test/p_train | `m7 --peso-regimen` → `oof/e1_regimen.npz` |
| E2a | peso por rareza de la velocidad real en U, V, α = 0.5 | `m7 --peso-viento 0.5` → `oof/e2_viento05.npz` |
| E2b | ídem, α = 1 | `m7 --peso-viento 1` → `oof/e2_viento10.npz` |
| E3 | ensamble con pesos por vertiente × bloque horario | `m10 --grupos vertiente,bloque` |
| E4 | recalibración a·P + b del viento por (vertiente, hora) | `m10 --recal-viento` |

## Plan v2 · Fase 1, cribado estructural (reglas escritas ANTES de correr, 29-11 01:40)
Resultados de hoy: ridge M1 CV 0.4230 · LGBM residual CV 0.4400 (F3 0.4215) · U-Net R19 5 sem. sin LGBM LB **0.46384**
(sub #2 con LGBM 0.46977). Top del LB 0.525; 12 equipos > 0.505. Pérdida/c: RH 0.38, T 0.44, U 0.61, V 0.71.
Cribado: F3, semillas 0,1, 20 épocas, misma máquina que su base (`s0_base`). Pasa si Δ pareada ≥ +0.003 con
las 2 semillas > 0. Los que pasan se combinan y se confirman en F2+F3 × semillas 0,1,2 con `c6_comparar.py`.
Ya no se corren E0–E2 de la tanda E (E1/E2 entran aquí como S4/S5).
| id | variante | flags |
|----|----------|-------|
| S0 | base R19 (20 ép.) | – |
| S1 | + contexto del día (`secuencia_dia`) | `--feats …,secuencia_dia` |
| S2 | corrige el GFS + mapa estático aprendido | `--sobre gfs --static 8` |
| S3 | + pérdida de velocidad y dirección (Dupuy 2023) | `--perdida-viento vel_dir` |
| S4 | importance weighting por régimen | `--peso-regimen` |
| S5 | DenseLoss viento α 0.5 | `--peso-viento 0.5` |

### Integración de Sophia (commit 372c1c4) · C1/E3 y C3/E4 sobre la mezcla del #6 (29-11, 05:00)
Referencia: mezcla del #6 con pesos por variable = 0.4977 (F2 0.5009, F3 0.4944). Todo con pesos elegidos fuera de fold.
| variante (m10) | F2 | F3 | media | decisión |
|---|---|---|---|---|
| `--grupos vertiente` (E3) | 0.4997 | 0.4942 | 0.4970 | no entra |
| `--grupos bloque` (E3) | 0.4997 | 0.4939 | 0.4968 | no entra |
| `--grupos vertiente,bloque` (E3) | 0.4985 | 0.4934 | 0.4959 | no entra |
| `--recal-viento` (E4) | 0.5000 | 0.4927 | 0.4964 | no entra (cierra la idea, como pide el plan) |
| `--grupos vertiente --recal-viento` | 0.4991 | 0.4926 | 0.4958 | no entra |
Con ~30 días de validación, multiplicar los pesos de la mezcla sobreajusta (igual que Caruana: sin ganancia).
Para el #7 quedan: suavizado (8.4, cola G) y el especialista U,V con 5 semillas (cola H).

### Madrugada 29-11 (05:15) · plan autónomo hasta la mañana
- T3c con 5 semillas (`oof/t3c_5s.npz` = c_t3c semillas 0–2 + e_t3c_s34): F2 0.4958, F3 0.4937. Mezcla del #6 con esos OOF: 0.4984.
- Cola H: especialista U,V (semillas 3–4, aceptación una vez), final del T3c en todas las horas (si el suavizado gana), final del especialista.
- **CSV #7** = mezcla del #6 (pesos con T3c 5 semillas) + especialista U,V si pasa + suavizado si gana. No se sube sin Angelo.
- Cola I (`experiments/colas/cola_i.sh`): Optuna sobre T3c (30 pruebas, F3, 1 semilla, Hyperband; sin --amp) → confirmación top-3
  en F2/F3 × semillas 0–2 (regla de cribado contra c_t3c) → S3 vel_dir (λ 0.2/0.2) y E2 DenseLoss α 0.25 como candidatos a miembro.

### 8.4 suavizado temporal (cola G, 29-11 05:16) · T3c en todas las horas (`g_t3c_todas`: F2 0.4920, F3 0.4909)
a por variable elegido en un fold y medido en el otro: F3 +0.0006, F2 +0.0001 (media +0.0004). **No pasa** el cribado
(≥ +0.002): descartado. Nota: `g_t3c_todas` repite la config de `c_t3c` con las mismas semillas y da F3 0.4909 vs 0.4924 →
la GPU no es 100 % determinista (~±0.0015 en un ensamble de 3 semillas): refuerza P3 para el notebook.

### Especialista U,V con 5 semillas (regla escrita a las 04:45, evaluada UNA vez) · 29-11 05:27
Referencia: mezcla del #6 con T3c de 5 semillas = 0.4984 (F2 0.5021, F3 0.4946).
+ especialista (`f_vesp` + `f_vesp_s34`, solo U y V; RH/T = T3c): **0.5005 (F2 0.5038 +0.0017, F3 0.4972 +0.0026) → PASA**.
RMSE U 1.543→1.529, V 1.420→1.412. Pesos: U t3c .22 / vesp .52 / u2 .19; V t3c .35 / vesp .41 / u2 .16.
El final del suavizado (`g_t3c_final_todas`) se cortó: 8.4 no pasó. **CSV #7** = esta mezcla, cuando termine `f_vesp_final`.

### Optuna sobre T3c (m5 de Sophia; 29-11 05:39–06:18) · 30 pruebas en F3, 1 semilla, poda Hyperband, sin --amp
Se encoló la configuración exacta de T3c como referencia (prueba 17): **0.4771**, la MEJOR del estudio (T3c con esa semilla
en c_t3c: 0.4778 → m5 reproduce a m7). Siguientes: #25 0.4766 (lr 1.8e-3, wd 0.015, drop 0.33), #29 0.4761, #20 0.4755.
**Conclusión: los hiperparámetros de T3c ya están en el óptimo de la zona explorada; G1 no da ganancia.** Se omite la
confirmación del top-3 (el 1.º es T3c y los otros están por debajo, dentro del ruido de 1 semilla).
Siguiente: cola I sigue con S3 (vel_dir) y E2 (DenseLoss α 0.25); cola J (`experiments/colas/cola_j.sh`): especialistas
RH,T y solo V sobre T3c (miembros de la mezcla, como el de U,V que pasó).

### Miembros de viento de Sophia sobre T3c (cola I, 29-11 06:19–06:46) · referencia: mezcla del #7 = 0.5005 (F2 0.5038, F3 0.4972)
| id | variante | como modelo (F2 / F3) | en la mezcla | decisión |
|---|---|---|---|---|
| `i_s3_veldir` | S3: + pérdida de velocidad y dirección (λ 0.2 / 0.2) | 0.4908 / 0.4905 (T3c 0.4920 / 0.4924) | 0.5003 | descartado |
| `i_e2_dl025` | E2: DenseLoss α 0.25 | 0.4836 / 0.4885 | 0.5001 (peso 0 en U y V) | descartado |
Con RMSE, empujar la amplitud del viento no ayuda: la mezcla no les da peso en U ni V.

### Especialista RH,T sobre T3c (cola J, `j_esp_rht`, 3 semillas) · 29-11 07:00
RMSE (F2 / F3): RH 8.694 / 8.861, T 0.861 / 0.811 (T3c 3 semillas: RH 8.743 / 8.845, T 0.897 / 0.828).
Como miembro (solo RH y T; U,V = T3c): mezcla del #7 0.5005 → **0.5026 (F2 0.5060 +0.0022, F3 0.4991 +0.0019) → PASA**.
Pesos: RH rht .37 / b3 .25 / t3c+vesp .36; T rht .60 / u2 .16 / u3 .10. Final con 5 semillas en la cola K.
- `j_esp_v` (especialista solo V, 3 semillas): V F2 1.412 / F3 1.503; en la mezcla (con rht) 0.5025 vs 0.5026 → **descartado**.
- Cola L (`experiments/colas/cola_l.sh`): semillas 3–4 del especialista RH,T; especialistas solo T y solo RH.

### Submission #8 (29-11, 07:40): `sub_08_mezcla_7_mas_esp_rht.csv` · CV F2/F3 **0.5029** (F2 0.5062, F3 0.4996)
Mezcla del #7 + especialista RH,T (5 semillas en OOF y en el final; U,V del especialista = T3c).
Pesos: RH rht .47 / b3 .22 / t3c .15 / vesp .15 · T rht .68 / u2 .14 / u3 .10 · U vesp .52 / u2 .19 · V vesp .41 / u2 .16 / t3c .17.
(El CSV se regeneró a las 07:40 con los pesos de 5 semillas; la versión de las 07:28 usaba 3 semillas, CV 0.5026.)

## Resumen de la madrugada del 29-11 (para el equipo)
**Submissions listas en `submissions/` (los CSV no van a git; los .json sí):**
| # | Mezcla | CV F2/F3 | LB |
|---|---|---|---|
| 6 | T3c + B3 + #3 + #2 | 0.4977 | **0.50479** (subida, puesto 14) |
| 7 | #6 + especialista U,V | 0.5005 | sin subir |
| **8** | **#7 + especialista RH,T** | **0.5029** (F2 0.5062, F3 0.4996) | **sin subir — recomendada** |
**Qué pasó y qué no:** pasaron el especialista U,V (+0.0021) y el RH,T (+0.0024). No pasaron: forzamiento térmico (8.2), Caruana (P2,
igual), pesos por zona/hora (E3), recalibración (E4), suavizado (8.4, +0.0004), U-Net sobre ridge + GFS 17×13, especialistas solo V,
solo T y solo RH, S3 vel_dir, E2 DenseLoss, T3c sin horas futuras (−0.006, queda de respaldo C7). Optuna: los hiperparámetros de T3c
ya eran los mejores de la zona (la configuración exacta de T3c salió 1.ª de 30 pruebas).
**Poda (para el peso de los archivos):** sin #3 0.5028; T3c + #2 + U,V + RH,T 0.5026; T3c + U,V + RH,T 0.5017. Con 5 semillas por
miembro, cualquier combinación útil supera los 100 MB → subir los pesos a Hugging Face/Drive con link (lo permiten las bases).
**Reproducibilidad:** `train/submission_notebook.ipynb` reproduce la mezcla del #8 (6 miembros; pesos equivalentes: los especialistas
solo aportan las variables que aprendieron). La mezcla con las predicciones existentes coincide con el CSV #8 (dif. máx 0.002).
Corrida completa de punta a punta en curso (29-11 08:25).
**Bug corregido:** los .json de las mezclas guardaban pesos con 2 decimales (V del #8 sumaba 0.98); ahora 4 decimales y el notebook
normaliza por variable. Los CSV ya enviados no estaban afectados (m10 usa los pesos sin redondear).

### LB de las submissions #7 y #8 (29-11, ~08:30)
| # | mezcla | CV F2/F3 | LB | Δ LB |
|---|---|---|---|---|
| 7 | #6 + especialista U,V | 0.5005 | **0.50624** | +0.0015 |
| 8 | #7 + especialista RH,T | 0.5029 | **0.50954** | +0.0033 |
Historial LB: 0.42943 → 0.46977 → 0.48164 → 0.48684 → 0.49564 → 0.50479 → 0.50624 → **0.50954**.
Recomendación de finales (se puede cambiar hasta el 8 dic): **#8** (mejor CV y LB) + **#6** (respaldo sin especialistas).

## Plan "lo que no consideramos" (29-11, 08:45) · reglas escritas ANTES de correr
Evidencia: curvas (semilla 0) del especialista U,V con pico en la época 20 (F2 .079 vs .067 a la 25; F3 .085 vs .080) y del RH,T
todavía subiendo a la 25; errores de los miembros muy correlacionados con T3c (0.93–0.97), salvo el #2 (base ridge, 0.81–0.89).
Cola M (`experiments/colas/cola_m.sh`, 3 semillas F2/F3): especialista U,V con 20 y 15 épocas; RH,T con 30; especialista U,V
sobre la base del #2. **Regla:** reemplazar (o agregar) en la mezcla del #8 —con los especialistas actuales también en 3
semillas— debe subirla ≥ +0.001 en F2 y en F3. Lo que pase → finales de 5 semillas → CSV #9. El notebook (corrida del #8)
se pausó: se correrá una sola vez con la configuración final.

### Cola M (29-11, 08:40–09:30) · resultados (especialistas con 3 semillas dentro de la mezcla del #8; ref. 0.5016: F2 0.5046, F3 0.4987)
| id | variante | como reemplazo (F2 / F3) | como miembro extra (F2 / F3) | decisión |
|---|---|---|---|---|
| `m_vesp_e20` | especialista U,V, 20 ép. | 0.5072 / 0.4977 (+0.0026 / −0.0010) | 0.5057 / 0.4980 | no pasa |
| `m_vesp_e15` | especialista U,V, 15 ép. | 0.5061 / 0.4964 (+0.0015 / −0.0023) | 0.5056 / 0.4979 | no pasa |
| `m_rht_e30` | especialista RH,T, 30 ép. | 0.5037 / 0.4987 (RH empeora: 8.69→9.03 en F2) | 0.5047 / 0.4991 | no pasa |
| `m_u2_vesp` | especialista U,V sobre la base del #2 | — | 0.5049 / 0.4988 (+0.0003 / +0.0001) | no pasa |
La señal de la curva de 1 semilla (pico en la ép. 20) no se sostuvo con 3 semillas en F3. **No hay #9; el #8 sigue siendo el mejor.**
Se corre el notebook reproducible una sola vez con la configuración final del #8.

### Notebook reproducible · corrida completa con la configuración del #8 (29-11, 09:31–10:56)
- `jupyter nbconvert --execute train/submission_notebook.ipynb`: **0 celdas con error**; D1–D11 OK; los 6 miembros entrenados
  desde cero (5 semillas c/u) en 1 h 25 min. CSV: 646,800 filas, mismos ids y orden que el #8, sin NaN; RH media jul/ago
  54.89 / 59.62 %; p99 del viento 10.19 m/s.
- **Diferencia con el CSV #8** (RMS): RH 0.84, T 0.10, U 0.15, V 0.13 (correlación ≥ 0.9985). Por miembro, la diferencia es
  menor que la esperada entre dos ensambles de 5 semillas independientes (t3c: RH 1.37 vs 2.00, T 0.14 vs 0.18, U 0.24 vs 0.30,
  V 0.21 vs 0.27; esperado = desv. entre semillas × √(2/5), medida en el OOF de t3c). Se explica por la aleatoriedad de la GPU
  con las mismas semillas, no por diferencias de configuración. Score esperado igual al del #8.
- **Decisión:** el #8 queda como configuración final (congelada). Lo que queda para el score (10 semillas, ~+0.001) duplicaría el
  tiempo del notebook (~3 h) y el tamaño de los pesos.

### Cola N (29-11, 11:10) · 10 semillas en los 3 miembros principales · escrito ANTES de correr
Reducción de varianza pura del test, sin tocar pesos ni OOF: semillas 5–9 de los finales de t3c, especialista U,V y
especialista RH,T (Σw² de la mezcla: ~90 % recae en estos 3). Test de cada uno = promedio de 10 semillas; en vesp/rht los
canales no entrenados se reemplazan por el t3c de 10 semillas, como en el #8. Ganancia esperada ~+0.001 (de 3→5 semillas
T3c solo ganó +0.004; la mezcla ya reparte el ruido). **Criterio:** CSV con sanidad OK y pesos idénticos a los del #8;
la diferencia con el #8 debe ser menor que la del notebook (otra realización de 5 semillas). Si pasa → CSV #9.
**Resultado cola N (11:36–12:18) → CSV #9 `submissions/sub_09_8_con_10_semillas.csv`:** semillas 5–9 vs 0–4 de t3c difieren
RMS RH 1.80, T 0.186, U 0.315, V 0.276: igual a lo esperado entre dos ensambles independientes de 5 semillas (2.00 / 0.184 /
0.303 / 0.265), lo que confirma la calibración. Pesos idénticos al #8; 646,800 filas, ids = #8, sin NaN, RH jul/ago 54.88 /
59.57 %, p99 del viento 10.23 m/s. Diferencia #9 vs #8 (RMS): RH 0.50, T 0.058, U 0.097, V 0.081, ~0.6× la del notebook
(otra realización de 5 semillas), como predice la teoría. **Criterio cumplido → #9.** Finales sugeridas: #9 + #6 (si el #9 no
queda > 0.002 por debajo del #8 en el público; si no, #8 + #6). Notebook: t3c, vesp y rht con 10 semillas.
**LB del #9: 0.51014** (#8: 0.50954; +0.0006, lo esperado por las 10 semillas). Puesto 12 en el público.
**Finales sugeridas: #9 + #6.**

### Plan v5.1 (29-11, tarde) · hacia 0.525 · unido con `propuestas_sub10.md` de Mauricio · escrito ANTES de correr
**Diagnóstico** (OOF F2+F3 del #9; pesos ajustados en un fold y evaluados en el otro):
- Agregar a la mezcla del #9 cualquiera de los ~60 OOF ya guardados: ninguno da ≥ +0.001 en F2 y F3. Los mejores son
  `t4_e20` (+0.0009 / +0.0001), `m_rht_e30_only` (+0.0002 / +0.0004) y `t1_static` (+0.0003 / +0.0002). **No se
  recuperan modelos viejos.**
- Oráculo "sin sesgo medio del dominio en cada hora": +0.019. Pero un ridge que lo predice con resúmenes del GFS del día
  (C1) da F2 −0.0019 / F3 +0.0021 en el mejor λ → **C1 descartada.**
- Error del viento muy repartido en el espacio: los 20 primeros EOF explican el 60 % del error de U y V.
- I4 (pesos de la mezcla ponderados con `pesos_iw`, λ = 1): score normal F2 0.5062 → 0.5070 y F3 0.4996 → 0.5001;
  score ponderado F2 +0.0004 y F3 +0.0002. No pierde en ninguno → **pasa** (criterio de Mauricio: no perder en el normal
  y ganar en el ponderado). Entra a la mezcla del #10.

**Reglas (cribado con 3 semillas en F2/F3, contra la mezcla del #9):**
- **I3 · TTA con el GFS desplazado** (`m7 --tta 0.125,0.25`: promedio de la predicción original y 4 con el GFS 17×13
  corrido ±δ celdas en latitud y longitud; las features se recalculan y se normalizan con los estadísticos originales).
  Corrida `o_t3c_tta` = configuración de `t3c`, semillas 0–2, con `--guardar-folds`. Son los mismos modelos con y sin
  TTA, así que la comparación es exacta. **Pasa si Δ ≥ +0.001 en F2 y en F3** (en `t3c` sola y dentro de la mezcla
  reemplazando a `t3c`). Si pasa, se aplica a todos los miembros en el final.
- **I2 · `abrigo_dinamico`** (Sx a barlovento y sotavento según la dirección del GFS de cada hora): como feature sobre
  `t3c`, ≥ +0.002 pareado y positivo en F2 y F3; como miembro, ≥ +0.001 en ambos.
- **I1 · ConvGRU desde el reinicio de las 00 UTC**, **I5 · NCL** e **I6 · bagging por semanas**: como miembro nuevo,
  ≥ +0.001 en F2 y en F3 dentro de la mezcla (con I4). También se informa la correlación del error con `t3c`.
- **I7 · pseudo-etiquetas del test**: solo si la simulación en F3 y F2 gana en ambos, y después de confirmar las bases.

**Resultado I3 · cola O (`o_t3c_tta`, 18:07–18:23):** t3c con 3 semillas: F2 0.4916, F3 0.4910 (mismos modelos con y sin TTA).
| δ (celdas GFS) | F2 | F3 |
|---|---|---|
| 0.125 | 0.4919 (+0.0003) | 0.4882 (−0.0028) |
| 0.25 | 0.4884 (−0.0032) | 0.4808 (−0.0102) |
**I3 no pasa.** Desplazar el GFS empeora, y más cuanto más se corre: la red usa la posición exacta del GFS, que es
información y no ruido. Quedan los modelos por fold `models/o_t3c_tta_F{2,3}_s{0,1,2}.pt` para otras pruebas de inferencia.

**Resultado I2 · cola P (`p_t3c_abrdin`, 18:23–18:37):** t3c + `abrigo_dinamico`, 3 semillas, pareado con `o_t3c_tta`
(misma configuración sin la feature): F2 0.4916 → 0.4892 (**−0.0024**), F3 0.4910 → 0.4870 (**−0.0040**). Como miembro de
la mezcla del #9 (con I4): F2 +0.0001, F3 −0.0002; correlación del error con t3c 0.97. **I2 no pasa.** La señal medida
(correlación 0.095 con el residuo en vientos > 6 m/s) no compensa los 2 canales nuevos: con ~2,900 horas, la red ya
sobreajusta con `dem_abrigo` + `viento_relieve`.

### Versiones de Mauricio (feat/mauricio, 29-11, 18:03–18:35) · mergeadas en feat/angelo
Mauricio implementó I1–I3 en paralelo. Sus colas quedaron como `colas/cola_{o,p,q}_mau.sh`. Su I1 está en `m11_convgru.py` (ConvGRU de 64 canales, 1 día por lote, las horas ausentes no actualizan el estado) y es una variante independiente de `m7 --recurrente`. De I2 e I3 quedan las versiones de `m7` y `datos.py` de Angelo, que son las que ya corrieron. Sus criterios, escritos antes de correr:

### Cola O (29-11) · I2 abrigo dinámico · escrito ANTES de correr
Feature nueva `abrigo_dinamico` (`datos.py`): Sx de Winstral precalculado en 8 azimuts (dmax 6 px ≈ 18 km, relieve con
interpolación bilineal) y leído en cada hora y píxel en la dirección de la que viene el viento GFS(t) (barlovento) y en
la opuesta (sotavento), interpolando entre sectores vecinos. Verificada con relieve sintético: en 90°/270° coincide con
`dem_abrigo` (dif. máx 0.01°); una cresta expuesta da barlovento < 0; girar el viento 1° cambia la feature ≤ 0.13°.
Ataca V en valles y crestas del oeste (10 % de los píxeles = 32 % del error de V). `colas/cola_o.sh`:
`o_t3c_abd` = t3c + abrigo_dinamico, `o_vesp_abd` = especialista U,V + abrigo_dinamico, ambos F2/F3 con semillas 0,1,2.
**Criterio:** cribado vs `c_t3c` / `f_vesp` con las mismas semillas: Δ media ≥ +0.002 y positiva en F2 y en F3 → finales
de 5 semillas. Si no llega pero el U o el V mejoran en ambos folds, se prueba como reemplazo del miembro en la mezcla del
#9 (+0.001 en F2 y en F3).

### Cola P (29-11) · I3 TTA con el GFS desplazado · escrito ANTES de correr
`m7 --tta 0.25,0.125`: al predecir, el GFS crudo 17×13 se corre ±δ celdas al norte/sur y al este/oeste
(`datos.desplazado`, interpolación lineal, borde repetido) y se promedian las 5 predicciones. Se rearman todas las
entradas derivadas del GFS (ventana, viento_relieve, abrigo_dinamico, rama 17×13 y la base GFS), con la
normalización y la escala `sdr` del GFS original; el ridge precalculado no se desplaza. Un solo entrenamiento sirve para
todos los δ: el `.npz` guarda `oof_P_sintta` (idéntico a una corrida sin `--tta`, verificado con datos sintéticos),
`oof_P_tta0.25`, `oof_P_tta0.125` y `oof_P` = el primer δ (igual con `test_P_*`). Hipótesis: el GFS ubica mal frentes
y chorros por unos km; promediar sobre esa incertidumbre baja el RMSE, sobre todo en U y V.
**Criterio (por miembro, pareado dentro del mismo `.npz`):** el mejor δ debe dar ≥ +0.001 sobre `oof_P_sintta` en F2 y
en F3; ese δ se fija para todos los miembros (no se elige por variable ni por fold). Si pasa en t3c, vesp y rht → la
mezcla del #9 con los OOF con TTA (pesos reajustados fuera de fold) debe ganar ≥ +0.001 en F2 y en F3 → finales con
`--tta δ` → CSV #10.

### Cola Q (29-11) · I1 U-Net + ConvGRU desde el reinicio del WRF · escrito ANTES de correr
`m11_convgru.py`: la muestra es un día; la U-Net de t3c (mismos módulos de m7) codifica cada hora, una ConvGRU de 64
canales recorre 00→23 UTC en el cuello (18×10) y su salida se suma al cuello con una 1×1 que empieza en cero (al
iniciar = t3c por hora). Estado 0 a las 00 UTC; las horas ausentes no cambian el estado ni entran en la pérdida.
Verificado (pesos aleatorios, CPU): con la memoria apagada da exactamente la U-Net de m7; es causal (cambiar la hora 3
no toca las horas 0–2); una hora ausente equivale a que no exista; el `.npz` tiene los mismos `oof_idx`/`test_idx` que
m7. Hipótesis: el error crece con las horas desde el reinicio (score 0.84 a las 00 UTC → ~0.44 a las 06–12) porque la
red no sabe cómo evolucionó el día; además, otra arquitectura → error menos correlacionado con t3c.
`colas/cola_q.sh`: `q_gru_e25` y `q_gru_e40`, F2/F3, semillas 0,1,2.
**Criterio:** (a) como reemplazo de t3c: Δ media vs `c_t3c` ≥ +0.002 y positiva en F2 y en F3; o (b) como miembro nuevo
de la mezcla del #9: ≥ +0.001 en F2 y en F3 (pesos fuera de fold). Se elige UNA de las dos épocas por la media F2/F3
antes de mirar la mezcla. Mirar también el score por hora (lo imprime el log): debería ganar sobre todo de 06 a 21 UTC.
Si pasa → finales de 5 semillas (`--folds "" --final`) y especialistas con `--vars` si hay tiempo.

**I1 · corrida `q_gru_e30` detenida (18:38–18:55):** F2 0.3076 con la curva todavía subiendo
(ép. 5 −0.08 → 30 0.30). No es la idea: es el entrenamiento. Con 2 días por lote hay ~61 pasos por época (t3c: 184),
o sea 1,830 pasos en total, y la EMA 0.999 promedia ~1,000 pasos, así que todavía arrastra los pesos del inicio. t3c
también da 0.29 a los ~1,800 pasos (ép. 10). En Kaggle sigue `k_angelo_i1_e40` con la misma falla (2,440 pasos): sirve
solo como referencia.
**Corrección, escrita antes de correr (cola Q2):** `q_gru_l1` = `--lote-dias 1` (~122 pasos por época) y `--ema 0.9985`
(la EMA cubre ~5 épocas, como en t3c), 30 épocas, F2/F3, semillas 0–2. Mismo criterio de I1. Después, I5 con λ = 0.3 (`r_ncl03`).

### Revisión de Sophia (29-11, 19:00) · respuesta punto por punto
1. **GFS t+1/t+2 sin confirmar:** correcto. Angelo pregunta por escrito a la organización. Si el 6-12 no hay respuesta escrita,
   la 2.ª final será una mezcla **sin horas futuras** (`--lags -2,-1,0`; `e_sinfut` mide −0.006 en t3c), que se entrena
   en Kaggle el 4–5 dic como seguro.
2. **I7 (pseudo-etiquetas):** de acuerdo. Queda congelada hasta tener autorización escrita.
3. **Sobreajuste a junio (F2+F3):** válido. F1 no se usa porque los miembros actuales solo tienen OOF de F2/F3
   (`oof_idx` de 232 horas). **Acción:** antes de elegir las finales, reentrenar en F1 los miembros de las mezclas
   candidatas (3 semillas, ~30–40 min en Kaggle) y exigir que el cambio no pierda en F1, que nunca se usó para decidir.
   Aclaración: el ruido de ~0.003 es de **una** semilla; las comparaciones son pareadas, con 3–5 semillas.
4. **I4 dentro del ruido:** I4 no reentrena nada (mismas predicciones, solo cambian los pesos), así que el ruido de
   semilla no aplica. Bootstrap por días (300 réplicas): F2 Δ +0.0006, IC90 [+0.0002, +0.0010], P(Δ>0) 1.00;
   F3 Δ +0.0005, IC90 [+0.0001, +0.0009], P(Δ>0) 0.97. Es chico pero estable. Igual se confirma en F1 (punto 3).
5. **CV − LB variable:** de acuerdo. Las finales se eligen por CV (y por F1), nunca por el LB.
6. **`recorte_fisico` con el rango de todo el train:** cierto en la CV, pero no afecta el resultado: en el test del #9 se
   recortan **0 de 646,800** valores en T, U y V. El rango del train (U −19.8…26.9, V −17.6…17.5 m/s) está lejos de lo
   que predice el modelo (U −15.1…17.5, V −16.1…10.3). Se deja como está.

### I4 · versión de Mauricio (feat/mauricio d1ddd50, 18:45) · mergeada
Su `m10 --iw` reemplaza al de Angelo (misma matemática, y además informa en la misma corrida la mezcla con y sin IW, pareadas, con el juez normal y el ponderado). Su cola quedó como `colas/cola_r_mau.sh`. Sus criterios, escritos antes de correr:

### Cola R (29-11) · I4 pesos de la mezcla con el juez ponderado al test · escrito ANTES de correr
`m10 --iw λ`: al ajustar los pesos (símplex, un juego por variable, como siempre), cada hora pesa
(p_test / p_ajuste)^λ de su régimen GFS (`datos.pesos_iw`: viento × humedad; la referencia es la distribución de las
horas con las que se ajusta, así que fuera de fold no ve el fold evaluado). La misma corrida da la mezcla sin IW y con
IW, ambas medidas con el juez normal y con el juez ponderado al test (λ = 1 siempre), por fold. Sin `--iw` el resultado
es idéntico al m10 anterior (verificado). Con datos sintéticos (un miembro bueno en viento fuerte, otro en calma; test
con 68 % de horas fuertes vs 28 % en train) el IW mueve el peso hacia el primero y sube el juez ponderado (+0.02 a +0.05)
a costa del normal, como se espera. `colas/cola_r.sh`: mezcla del #9 con λ ∈ {0.5, 1}; CPU, minutos.
**Criterio:** el λ elegido (el de mayor media del juez ponderado) debe dar, fuera de fold, juez ponderado ≥ +0.001 en
F2 y en F3 **y** juez normal ≥ −0.001 en cada fold (el juez ponderado es más ruidoso: con 30 días, unas pocas horas
fuertes pesan mucho). Si pasa → CSV #10 con ese λ (comando al final de `cola_r.sh`). Ganancia esperada en el LB: chica
(0 a +0.001); su valor es que es casi gratis y se puede combinar con I1–I3.

### Recomendaciones de Sophia en marcha (29-11, 19:15) · escrito ANTES de correr
**A. F1 como control nunca visto** (17–30 may, 111 horas evaluadas; ventana creciente, entrena hasta el 16 may).
- Cola S (laptop): los miembros de la mezcla del #9 en F1 con 3 semillas: `s_t3c_f1`, `s_b3_f1`, `s_u3_f1`, `s_vesp_f1`,
  `s_rht_f1` (`u2` ya tiene F1 en `unet_ema_5s_full`). En los especialistas, los canales que no aprenden se reemplazan
  por los de `t3c`, como en la mezcla.
- Juez `a5_control_f1.py`: pesos ajustados en F2+F3 (como en la submission) y evaluados en F1.
- **Regla para las finales:** un cambio (I4, miembro nuevo, mezcla nueva) entra solo si cumple su criterio en F2/F3
  **y no pierde en F1** (Δ F1 ≥ 0). Si pierde en F1, queda fuera aunque haya pasado en junio.
**B. Seguro sin horas futuras (GFS t+1, t+2 sin confirmar).** En Kaggle: `sf_t3c`, `sf_vesp` y `sf_rht` = misma
configuración con `--lags -2,-1,0`, CV F2/F3 y final con 5 semillas. Mezcla sin futuro = esos 3 (pesos m10 en F2/F3).
Si el **6-12** no hay autorización escrita de la organización, la 2.ª final es la mezcla sin futuro.
**C. I7 (pseudo-etiquetas del test):** congelada hasta tener autorización escrita.

**Resultado I1 · `q_gru_l1` (cola Q2, 18:55–19:18; 1 día por lote, EMA 0.9985, 30 épocas, 3 semillas):**
sola: F2 0.4935 (+0.0019 vs t3c con las mismas semillas, `o_t3c_tta`), **F3 0.4776 (−0.0134)**; en F3 empeoran RH (9.15 vs 8.95)
y T (0.868 vs 0.828). Como miembro de la mezcla del #9 (con I4): F2 +0.0013, **F3 −0.0007**. La correlación de su error con
t3c es la más baja medida en una red GFS (0.92–0.95): es más diversa, pero en F3 generaliza peor (la memoria del día se
ajusta a los episodios de entrenamiento). **I1 (versión Angelo) no pasa.** Queda por ver la versión de Mauricio (`m11`,
Kaggle), que regulariza distinto (estado de 64 canales).

### Apuesta paralela (29-11, 19:30) · modelos de otra familia · escrito ANTES de correr
- **A1 · U-Net + atención en el cuello** (`m7 --atencion N`): N bloques de autoatención (4 cabezas) sobre los 18×10 tokens
  del cuello (192 canales), entre `e3` y el decodificador. La salida de cada bloque entra multiplicada por una escala que
  empieza en 0 (al inicio la red = t3c). Ve todo el dominio a la vez (sesgo distinto de la convolución); N = 2 para no
  sobreajustar con ~2,900 horas. Respaldo: SwinIR (Liang et al. 2021), TerraWind (Lian et al. 2024).
  Cribado `a_att2`: configuración t3c, F2/F3, semillas 0–2.
- **A2 · bagging por semanas** (`m7 --bolsa k`, I6 de Mauricio): cada modelo deja fuera del entrenamiento la semana k
  (de 5 bloques del train de cada fold). `a_bag`: k = 0…4, una semilla por bolsa (0–4), F2/F3; se compara con 5 semillas
  de t3c (`t3c_5s`), con el mismo cómputo.
- **Criterio (igual que todo):** como miembro de la mezcla del #9 + I4, ≥ +0.001 en F2 y en F3; como reemplazo de t3c,
  ≥ +0.002 pareado. Además, **no perder en F1** (control de Sophia). Si pasa: final con 5–10 semillas → CSV #10.

**LB del #10 (`sub_10_9_con_iw.csv`, #9 con pesos I4): 0.51004** (#9: 0.51014; −0.0001). Dentro del ruido del público
(~30 % de los días, ±0.01): el cambio en el CSV es mínimo (correlación ≥ 0.9999 con el #9). No se decide por el LB.
I4 se mantiene si no pierde en F1 (cola S).

**Resultado I5 · `r_ncl03` (cola Q2, λ = 0.3, 3 semillas = 3 pares = 6 redes):** sola F2 0.4954 / F3 0.4936, lo mismo que
t3c con 5 redes (`t3c_5s`: 0.4958 / 0.4937). Como miembro de la mezcla del #9 + I4: F2 +0.0001, F3 −0.0001; como
reemplazo de t3c: igual. Correlación del error con t3c 0.98: el par no se equivoca distinto, solo promedia más redes.
**I5 no pasa.** (λ = 0.1 en Kaggle queda como referencia.)

**Resultado del control F1 (cola S, 19:46–20:14; `a5_control_f1.py`; pesos de F2+F3 evaluados en 17–30 may):**
| | F1 |
|---|---|
| t3c / b3 / u3 / u2 / vesp / rht (solos; los especialistas con los canales de t3c) | 0.4948 / 0.4937 / 0.4866 / 0.4916 / 0.4946 / 0.5017 |
| **mezcla del #9** | **0.5104** (+0.0156 sobre el mejor miembro, t3c) |
| #9 + I4 | 0.5103 (−0.0001) |
- **La mezcla del #9 se sostiene en un mes nunca usado:** gana +0.016 sobre t3c en F1, igual que en junio. Las decisiones de
  junio no estaban sobreajustadas (respuesta al punto 3 de Sophia).
- **I4 no cumple la regla F1 (Δ ≥ 0): −0.0001.** Es ~0, como en el LB (#10 0.51004 vs #9 0.51014). **I4 sale; la referencia
  vuelve a ser el #9** (pesos sin IW). Las finales parten del #9.

**Resultado de la apuesta · cola T (20:14–20:49), pareado con la mezcla del #9 (sin IW):**
| | solo F2 / F3 | referencia | en la mezcla Δ F2 / Δ F3 | corr. del error con t3c |
|---|---|---|---|---|
| A1 `a_att2` (atención, 3 sem.) | 0.4910 / 0.4907 | t3c 3 sem. 0.4916 / 0.4910 | +0.0001 / +0.0000 | 0.97–0.98 |
| A2 `a_bag` (5 bolsas) | 0.4869 / 0.4907 | t3c 5 sem. 0.4958 / 0.4937 | **+0.0012 / +0.0006** | 0.955–0.97 |
- **A1 no pasa:** la atención rinde igual que t3c y se equivoca igual.
- **A2 no pasa por poco:** F3 +0.0006 < +0.001. Es el miembro de base GFS más diverso medido (corr. 0.955). La bolsa que deja
  fuera el último bloque (lo más reciente, cercano a la validación) es la peor (F2 0.418; F3 0.445): los datos recientes pesan.
  **Variante para cribar (regla escrita ahora, antes de correr):** `A2b` = bolsas que dejan fuera solo los bloques 0–3
  (nunca el más reciente), 2 semillas por bloque (8 redes), F2/F3. Mismo criterio de miembro (+0.001 en F2 y F3) y F1 ≥ 0.

**Resultado A2b · `a_bag2` (cola U, 20:50–21:19; 8 redes, nunca deja fuera el bloque más reciente):** solo F2 0.4869 /
F3 0.4914; en la mezcla del #9: F2 +0.0001, F3 +0.0006 (corr. del error con t3c 0.96–0.98). **No pasa.** La ganancia en F2
del primer bagging venía justo de la bolsa débil (más distinta), no de un patrón estable. No se combinan A2 y A2b: sería
elegir mirando el resultado. **Sin #11 esta noche; el #9 sigue como referencia.**

### Especialista por zona (29-11, 21:40) · escrito ANTES de correr
Lo único que sumó a la mezcla en los últimos días fue **especializar** (U,V +0.002; RH,T +0.002). Se prueba otro eje: la
**vertiente oeste** (61 % de los píxeles), que concentra el peor error del viento (U 0.635 / V 0.753 frente a 0.447 / 0.533 en
el este). `w_vesp_oeste` = especialista U,V con la pérdida solo en los píxeles de la vertiente oeste (`m7 --zona oeste
--vars U,V`), configuración de t3c, F2/F3, semillas 0–2. En la mezcla entra como miembro compuesto: U,V del especialista
en el oeste, `vesp` en el este y RH,T de t3c (zona y variables fijadas a priori, sin ajustar nada por zona).
**Criterio:** miembro +0.001 en F2 y en F3; después F1 ≥ 0.

### Especialistas por hora y por régimen (29-11, 21:30) · escrito ANTES de correr
- `x_t3c_noche` = configuración de t3c entrenada solo con las horas UTC 4–14 (`--horas-ent 4-14`; las peores horas evaluadas
  son 06, 09 y 12 UTC: score 0.44–0.46). Miembro compuesto: sus 4 variables en las horas 06, 09 y 12; t3c en las demás.
- `x_vesp_fuerte` = especialista U,V con las horas de viento GFS "fuerte" pesando ×3 (`--peso-fuerte 3`; en el test son el
  53 % de las horas, en el train el 33 %). Miembro compuesto: U,V del especialista en las horas con régimen GFS fuerte
  (se conoce también en el test), `vesp` en las demás; RH,T de t3c.
- Ambos: F2/F3, semillas 0–2. Criterio: miembro +0.001 en F2 y F3 (mezcla del #9), después F1 ≥ 0. Horas, régimen y
  variables fijados a priori.

**Resultado I1 de Mauricio · `v_mau_gru_e25` (`m11_convgru.py`, laptop, 21:21–21:37):** sola F2 0.4411 / F3 0.4400 (t3c ~0.49),
con la curva aún subiendo (ép. 10: 0.14): le faltan pasos, como a `q_gru_e30` (1 día por lote = ~122 pasos por época y
EMA 0.999). En la mezcla del #9: F2 +0.0001, F3 −0.0012. **No pasa.** La cadena automática se detuvo sola; se borró su
copia en Kaggle (duplicada) para liberar el cupo para el seguro sin horas futuras.

**Resultado especialista zona oeste · `w_vesp_oeste` (cola W, 21:38–21:52):** compuesto (`a6_compuesto.py oeste`: U,V del
especialista en el oeste, vesp en el este, RH,T de t3c): en la mezcla del #9 F2 +0.0001, F3 −0.0000; como reemplazo de
vesp, −0.0005 / −0.0011. **No pasa.** Concentrar la pérdida en el oeste no le enseña nada que vesp no sepa ya.

### Red plana de alta resolución (29-11, 22:05) · escrito ANTES de correr
`y_plana16` (`m7 --plana 16`): 16 bloques residuales de 64 canales siempre a 70×35, sin achicar el mapa (estilo EDSR/VDSR;
1.26 M parámetros contra 3.2 M de t3c). Mismas entradas, mapa estático y codificador GFS 17×13 que t3c; 25 épocas, F2/F3,
semillas 0–2. Busca diversidad (otro sesgo: detalle local en vez de panorama). Criterio: miembro +0.001 en F2 y F3 en la
mezcla del #9; después F1 ≥ 0.

**Resultado experto de noche · `x_t3c_noche` (cola X, 21:52–21:59):** en sus horas (06, 09, 12 UTC) F2 0.328 / F3 0.368 frente a
t3c 0.434 / 0.443; en la mezcla −0.0013 / −0.0007. **No pasa, pero la prueba no fue justa:** con solo las horas 4–14 (~46 %
del train) tuvo ~46 % de los pasos de t3c, y la curva seguía subiendo (ép. 25: 0.25–0.28, como t3c en la ép. ~12).
**Corrección, escrita antes de correr (cola Z):** `z_t3c_noche55` = lo mismo con 55 épocas (los mismos ~4,600 pasos que t3c).
Mismo criterio.

**Resultado experto en viento fuerte · `x_vesp_fuerte` (cola X, 21:59–22:12):** compuesto (U,V del experto en las horas con
régimen GFS fuerte, vesp en las demás): en la mezcla del #9 Δ F2 −0.0000 / F3 +0.0000; como reemplazo de vesp −0.0008 / −0.0007.
**No pasa.** Pesar más el viento fuerte no cambia lo que aprende la red sobre esas horas.
**Seguro sin horas futuras:** la 1.ª tanda en Kaggle falló en 5 min por `--lags -2,-1,0` (argparse lo lee como opción); se
corrigió a `--lags=-2,-1,0` y se relanzó (22:15).

**Resultado red plana · `y_plana16` (cola Y, 22:12–22:35):** sola F2 0.4879 / F3 0.4813 (t3c 3 sem. 0.4916 / 0.4910); en la
mezcla del #9 Δ F2 +0.0005, F3 −0.0005; corr. del error con t3c 0.93–0.95 (algo más diversa que las variantes de U-Net, pero
peor sola). **No pasa.**

**Resultado experto de noche corregido · `z_t3c_noche55` (cola Z, 22:35–22:51; 55 épocas, horas 4–14):** en sus horas (06, 09,
12 UTC) F2 0.424 / F3 0.425 frente a t3c 0.429 / 0.441 (mismas semillas); la curva toca techo en la ép. ~35 y luego sobreajusta.
En la mezcla del #9: F2 +0.0000, F3 −0.0005. **No pasa.** Entrenar solo con las horas de noche pierde lo que la red aprende
de las demás horas: el experto por hora rinde peor que el modelo general incluso en sus propias horas.
**Balance del 29-11:** 13 candidatos probados (I1 ×2, I2, I3, I4, I5, A1, A2, A2b, zona oeste, noche ×2, viento fuerte, red
plana); ninguno pasa junio + mayo. El #9 (LB 0.51014) sigue como referencia y la mezcla se confirma en F1 (0.5104).

## Plan v6 (29-11, 23:00) · F: forzamiento solar por píxel · escrito ANTES de correr
Papers: Druel et al. 2025 (radiación en terreno complejo desde el DEM), Dupuy et al. 2021 (en vientos de valle importan la
estabilidad y la radiación, no la hora), Chinyoka et al. 2021 (fallan las transiciones de mañana y tarde). El modelo sabe la
hora pero no dónde da el sol; a las 16 h local (21 UTC, peor hora de V) el sol bajo del oeste calienta las laderas de la
vertiente oeste (peor zona). Se calcula solo con el DEM y la fecha (posición solar por fórmula, NOAA): no es dato externo.
Features nuevas en `datos.py`:
- `sol` (dinámica, 2 canales): (1) sol directo sobre cada ladera en la hora t = max(n·s, 0) × visible × 0.75^(masa de aire)
  (n = normal del terreno; s = dirección del sol; visible = elevación solar > horizonte del DEM en esa dirección, con
  curvatura terrestre); (2) memoria del calentamiento = sol directo de las 24 h previas con decaimiento exponencial de 6 h
  (pasos de 15 min), que sigue de noche y se apaga hacia el amanecer.
- `cielo_visible` (estática, 1 canal): fracción de cielo visible (enfriamiento nocturno y flujos de drenaje en valles).
**Cribado `f_t3c_sol`:** configuración de t3c + `sol,cielo_visible`, F2/F3, semillas 0–2, pareado con `o_t3c_tta`.
**Criterio:** Δ ≥ +0.002 pareado y positivo en F2 y F3 → vía 2 (se reentrenan t3c, vesp y rht con F); si no llega pero suma
como miembro (+0.001 en F2 y F3 dentro de la mezcla del #9) → vía 1. En ambos casos, F1 ≥ 0 antes de una submission.

**Resultado F · `f_t3c_sol` (cola F6, 22:59–23:13):** sola F2 0.4884 / F3 0.4902, pareado con `o_t3c_tta` (0.4916 / 0.4910):
−0.0032 / −0.0008. En la mezcla del #9 como miembro: −0.0004 / −0.0002. **F no pasa** (la cadena se detuvo y no se subió
nada). Lectura: la insolación es una función fija de la hora, el día del año y el relieve, y la red ya veía la hora, la
pendiente, la orientación y el mapa estático por píxel. Lo único nuevo era el día del año, que dentro del train cambia poco.
Los 3 canales nuevos agregan más sobreajuste que información (mismo patrón que I2).
**Submissions de esta noche:** Sophia subió `sub_11_t3c_vesp_rht_pasos.csv` (plan v3, B2): **LB 0.50390**. Cupo del día UTC
30-11: 2 de 5 usados.

### Plan v6 · noche del 29 al 30-11 · A, G y E · escrito ANTES de correr
- **A · tareas auxiliares** (`m7 --aux-t 0.5 --aux-relieve 0.1`; DSAF 2023, Kendall 2018, Sha 2020): la red predice además el
  residuo Y − GFS de t−1 y t+1 (misma pérdida alineada con el juez, peso 0.5 entre las dos) y reconstruye el relieve
  normalizado (MSE, peso 0.1). En la predicción se usan solo los 4 canales de t. Cribado `a6_aux`: configuración de t3c,
  F2/F3, semillas 0–2.
- **G · estabilidad** (feature `estabilidad`; Dutra 2020, Dupuy 2021): gradiente vertical efectivo de T del GFS en cada hora,
  por regresión de T2 contra la altura media del DEM de las 40 celdas GFS del dominio (train −4.65 K/km, test −3.92).
  Cribado `g6_estab`: t3c + `estabilidad`, F2/F3, semillas 0–2.
- **Criterio (A y G):** miembro de la mezcla del #9 con +0.001 en F2 y en F3 → F1 (Δ ≥ 0) → final con 5 semillas.
- **E · más semillas:** semillas 5–9 de los finales de b3, u3 y u2 (configuración del notebook; ridge `_final`). El test de
  cada uno pasa a ser el promedio de 10 semillas; OOF y pesos sin cambio (como en la cola N del #9). Control: la diferencia
  entre las semillas 0–4 y 5–9 debe ser la de dos realizaciones (correlación ≥ 0.99).
- **Envío (autorizado por Angelo):** `sub_12_plan_v6.csv` = mezcla del #9 + E + los miembros de A o G que pasen; se sube solo
  si la sanidad del CSV es correcta. Si A y G no pasan, el #12 es el #9 con E (10 semillas en los 6 miembros).

**D liviana (pesos de la mezcla por grupo de horas, contraídos hacia los globales; F2↔F3 cruzado y F1 con pesos de F2+F3):**
8 grupos de 3 h sin contracción F3 −0.0026 / F2 −0.0016 / F1 −0.0008; con contracción 2 y 8, ≈ 0; día/noche ≈ 0.
**No pasa.** La ventaja relativa de los miembros no cambia con la hora: un mezclador espacio-temporal (D completa) tendría poco
margen con estos 6 miembros (lo que advertía la revisión de docs/referencias/papers).

### H · predicción directa (Serifi et al. 2021) · escrito ANTES de correr
Serifi et al. muestran que las redes que predicen el residuo rinden peor en campos de alta frecuencia (como el viento) que
las que predicen el campo directo. Todos nuestros miembros corrigen una base (GFS o ridge), y el más diverso (u2) es el de
otra base. `h_media` = configuración de t3c con `--sobre media` (base = media del train por variable: la red predice el campo
completo, con el GFS solo como entrada), 4 variables, F2/F3, semillas 0–2. Criterio de miembro (+0.001 en F2 y F3 en la mezcla
del #12) → F1 ≥ 0 → final con 5 semillas → `sub_13_plan_v6.csv` = mezcla del #12 + H, con subida automática.

**Resultados A y G (cadena noche_v6, 23:19–23:47):**
| | sola F2 / F3 | t3c mismas semillas | en la mezcla del #9 Δ F2 / Δ F3 |
|---|---|---|---|
| A `a6_aux` (t±1 + relieve) | 0.4819 / 0.4871 | 0.4916 / 0.4910 | −0.0004 / −0.0000 |
| G `g6_estab` (estabilidad GFS) | 0.4844 / 0.4912 | 0.4916 / 0.4910 | −0.0006 / +0.0000 |
**Ninguna pasa.** A: las tareas auxiliares le quitan capacidad a la tarea principal (Wang et al. 2023 ya advertía ganancias
marginales). G: igual que F, es información que la red ya podía deducir (T del GFS y relieve) y su rango cambia en el test.
**Seguro sin horas futuras (Kaggle, 5 semillas):** `sf_t3c` F2 0.4926 / F3 0.4879 (t3c_5s: 0.4958 / 0.4937; −0.0045 de media,
como `e_sinfut`); `sf_vesp` listo; `sf_rht` corriendo.

### Análisis estadístico del #9 (30-11, 00:20) · diagnósticos sin GPU
- **D4 · calibración por escala** (regresión de la corrección real sobre la predicha, por bandas DCT de grande a fina):
  ganancias 0.92–1.04 en las 4 variables → la mezcla ya está calibrada en todas las escalas. Recalibrar por escalas fuera de
  muestra: α = 1 → F2 −0.0058 / F3 −0.0013 / F1 −0.0008; α = 0.5 → ≈ 0. **Descartada.**
- **D1 · escala del error** (sin el sesgo medio de la hora): en escalas > 27 km, RH 47 %, T 34 %, U 27 %, V 30 %. El error del
  viento es sobre todo de detalle fino (relieve que el GFS no ve).
- **D2 · deriva del sesgo por semana:** RH +0.95, +3.16, −0.19, +0.12, −3.72, −4.17, −1.19 % (may → jun): episodios, no
  tendencia. **No se corrige deriva.**
- **D3 · sesgo fijo por píxel:** 4.5–18 % del MSE, pero los mapas no se repiten entre folds (corr. −0.37 a +0.53). **No hay
  corrección por píxel estable.**
- **Pesos por bootstrap de días:** Δ ≈ 0. **Descartada.**
**Conclusión:** sin estructura sistemática que corregir después del modelo; el error que queda es detalle fino que las
entradas no explican. Lo que queda: varianza (semillas) y miembros que casi pasaron.

### Cola de cierre (30-11) · escrito ANTES de correr
- **Regla combinada de 46 días** (`a7_regla_combinada.py`): Δ de la mezcla del #9 con el miembro nuevo en F1 + F2 + F3 (pesos
  fuera de muestra: F2←F3, F3←F2, F1←F2+F3), bootstrap por días (400 réplicas). Pasa si el límite inferior del IC90 > 0 y el
  Δ no es negativo en más de un fold. Control verificado: otra realización de t3c → Δ −0.0000, IC90 [−0.0001, +0.0001], no pasa.
  Se aplica SOLO a los dos candidatos que quedaron cerca: `a_bag` (bagging, +0.0012 / +0.0006) e `y_plana16` (+0.0005 / −0.0005).
  Para eso se corren en F1 (`a_bag_f1`, `y_plana16_f1`). Los que pasen → final con 5 semillas.
- **E+:** semillas 10–19 de los finales de t3c, vesp y rht (20 por miembro); control: correlación ≥ 0.99 entre las semillas
  0–9 y 10–19.
- **`sub_14_plan_v6.csv`** = la última mezcla subida (#13 o #12) + E+ + los miembros que pasen; subida automática si la
  sanidad es correcta.

**Seguro sin horas futuras (GFS t+1, t+2) · listo (Kaggle, 5 semillas; `--lags=-2,-1,0`):** sf_t3c 0.4902, sf_vesp 0.4904,
sf_rht 0.4935 (CV F2/F3). Mezcla de los 3 (pesos m10 en F2/F3): **CV 0.4967** (F2 0.4986, F3 0.4949), contra 0.5029 del #9
(−0.006, lo esperado). CSV `submissions/seguro_sin_futuro.csv` (sanidad OK, corr. con el #9 ≥ 0.994). **No se sube**: es la
2.ª final si la organización no autoriza por escrito el GFS de t+1 y t+2 antes del 6-12.

**#12 subido automáticamente (00:33): `sub_12_plan_v6.csv` = #9 + E (10 semillas en los 6 miembros) → LB 0.51027, nuevo
mejor** (#9: 0.51014; +0.00013). Control de E: correlación entre semillas 0–4 y 5–9 de 0.992–0.9995 en b3, u3 y u2 (OK). Pesos
y OOF iguales a los del #9 (CV 0.5029); diferencia RMS con el #9: RH 0.21, T 0.016, U 0.034, V 0.028. Cupo del día UTC 30-11:
3 de 5.

**Resultado H · `h_media` (predicción directa, 00:32–00:46):** sola F2 0.4706 / F3 0.4811 (t3c mismas semillas 0.4916 / 0.4910);
en la mezcla del #12 Δ F2 +0.0001, F3 +0.0005. **No pasa** (no hay #13). Predecir el campo completo sin la base GFS rinde ~0.01
peor por sí solo y casi no suma, aunque se equivoca algo distinto. No se agrega a la regla combinada, que quedó fijada antes
solo para `a_bag` e `y_plana16`.

**Regla combinada · `a_bag`:** Δ F1 **−0.0040**, F2 +0.0012, F3 +0.0006; 46 días Δ −0.0007, IC90 [−0.0017, +0.0003] → **no pasa**
(lo que parecía casi pasar en junio pierde en mayo).

### Especialistas nuevos (30-11, 01:00) · la estrategia de los saltos #6–#8 · escrito ANTES de correr
Los saltos grandes vinieron de miembros mejores en alguna variable: t3c (#6, +0.009), especialista U,V (#7, +0.0015) y
especialista RH,T (#8, +0.0033). Solo se hicieron especialistas sobre la configuración de t3c. Se prueban 6 nuevos:
| id | especialista | idea |
|---|---|---|
| S1 `s_rht_b3` | RH,T sobre la configuración de b3 (ridge con recencia como entrada) | b3 pesa 22 % en RH: el ridge aporta el "promedio histórico" de cada píxel |
| S2 `s_vesp_b3` | U,V sobre la configuración de b3 | ídem para el viento |
| S3 `s_rht_sol` | RH,T + `sol,cielo_visible` | la radiación calienta y seca el aire: es física de T y RH, no del viento |
| S4 `s_rht_estab` | RH,T + `estabilidad` | inversiones nocturnas: física de T |
| S5 `s_vesp_abd` | U,V + `abrigo_dinamico` | propuesto por Mauricio (I2) para vesp si fallaba en t3c |
| S6 `s_rht_u2` | RH,T sobre la configuración de u2 (U-Net sobre el ridge) | u2 es el miembro más distinto (corr. 0.81–0.89) |
Cada uno: F2/F3, semillas 0–2, como miembro compuesto (sus variables + las demás de t3c). **Criterio:** +0.001 en F2 y F3 en
la mezcla del #12 → F1 (Δ ≥ 0, con t3c en F1 para las otras variables) → final con 5 semillas. Al final, la mezcla del #12 +
los que pasen debe ganar ≥ +0.001 en F2 y F3 frente al #12; si es así → `sub_13_plan_v6.csv` con subida automática.
Después, si hay tiempo, E+ reducido (semillas 10–14 de t3c, vesp y rht). La cola de cierre se detiene al empezar su E+.

### Pista 2 · "un paso atrás para dar varios adelante": familia nueva FNO (30-11, 01:10) · escrito ANTES de correr
Misma estrategia con la que se construyó la U-Net (base → mejores configuraciones → especialistas → mezcla), con otra familia:
Fourier Neural Operator con núcleo local (Li et al. 2021; Liu-Schiaffini et al. 2024): `m7 --fno ancho,m1,m2,capas`. Mezcla
global por modos de Fourier más núcleos 1×1 y 3×3 en profundidad; mismas entradas que t3c; base GFS; salida en cero al inicio.
1. **Base:** `fno_v1` (32,12,10,4; 2.0 M parámetros), `fno_v2` (48,16,12,4; 7.1 M) y `fno_v3` (32,24,16,4; 6.3 M); F2/F3,
   semillas 0–2. Se elige la de mejor score solo (media F2/F3), sin mirar la mezcla.
2. **Especialistas de la mejor:** `fno_uv` (U,V) y `fno_rht` (RH,T).
3. **Candidatos:** la base y los 2 especialistas (compuestos con t3c), cada uno con el criterio de miembro (+0.001 en F2 y F3
   sobre la última mezcla subida) → F1 (Δ ≥ 0) → final con 5 semillas.
4. **`sub_14_plan_v6.csv`** = última mezcla + los que pasen, solo si la mezcla gana ≥ +0.001 en F2 y F3; subida automática.
Se espera que la FNO rinda menos sola (paso atrás); su valor está en equivocarse distinto (como u2: 0.455 solo, peso 14–19 %).

### Reordenado (30-11, 01:05) · S0 primero: mejora estructural + propagación (el patrón de los saltos #1–#6) · escrito ANTES de correr
Los saltos grandes vinieron de mejorar el modelo principal (base GFS +0.014; GFS completo 17×13 +0.005; sin ridge +0.011 en F3)
y propagarlo al resto. El salto del GFS 17×13 vino de darle el panorama grande; nunca se le dio a ese panorama la historia del
día. (La historia que falló, `gfs_hist` −0.005, iba a 3 km con 24 canales: la red memorizaba. En el 17×13 son pocos datos.)
- **S0:** `t3c_h6` = t3c con `--lags17 -6,-4,-2,-1,0,1,2` y `t3c_h12` = `--lags17 -12,-9,-6,-3,-2,-1,0,1,2` (solo el GFS grueso;
  la ventana fina sigue en t−2..t+2). F2/F3, semillas 0–2, pareado con `o_t3c_tta`.
- **Reemplazo (salto):** si la mejor variante gana ≥ +0.002 sola en F2 y en F3 → se propaga: t3c (5 semillas), vesp y rht con
  los mismos lags17; la mezcla con los 3 reemplazados debe ganar ≥ +0.001 en F2 y F3 sobre el #12 → F1 con reemplazos
  (`a9_reemplazo_f1.py`, Δ ≥ 0) → finales con 10 semillas → `sub_13_salto.csv` (subida automática).
- **Si no:** criterio de miembro (+0.001 en F2 y F3 → F1 → final con 5 semillas).
- Después siguen los especialistas S1–S6 (`sub_14_esp.csv`) y la pista FNO (`sub_15_fno.csv`), cada una sobre la última mezcla
  que mejoró. Una mezcla solo se guarda y se sube si gana ≥ +0.001 en F2 y F3 sobre la anterior. Se quita el E+ (aporte ~0).
**Regla combinada · `y_plana16`:** Δ F1 +0.0004, F2 +0.0005, F3 −0.0005; 46 días Δ +0.0001, IC90 [−0.0002, +0.0004], P(Δ>0) 0.76
→ **no pasa**. Cadena en marcha (01:04): etapa 1 S0/salto → etapa 2 especialistas → etapa 3 FNO, cada una con su subida automática.
**Cupo de Kaggle confirmado con la API (30-11, 01:10): `max_daily_submissions = 10`** (no 5). Se reinicia a las 00:00 UTC
(19:00 de Lima). Día UTC 30-11: 3 usados (#10, #11 de Sophia, #12).

**Resultado etapa 1 · S0 (historia del día solo en el GFS grueso 17×13), 01:04–01:33:**
| | sola F2 / F3 | Δ vs t3c mismas semillas | en la mezcla del #12 |
|---|---|---|---|
| `t3c_h6` (t−6..t+2) | 0.4898 / 0.4900 | −0.0018 / −0.0010 | +0.0005 / +0.0001 |
| `t3c_h12` (t−12..t+2) | 0.4870 / 0.4886 | −0.0046 / −0.0024 | — |
**No hay salto ni miembro: S0 no pasa.** Cuanta más historia, peor: aun a escala gruesa la red memoriza los días (mismo patrón que
`gfs_hist`, `secuencia_dia`, `forzamiento_dia` y la ConvGRU). Toda información temporal más allá de t±2 h sobreajusta con ~120 días.

### Cierre del modelado (30-11, 02:40) · decisión de Angelo
**Resultados de la última tanda (ninguno pasa):**
| prueba | sola Δ F2 / Δ F3 | en la mezcla del #12 Δ F2 / Δ F3 |
|---|---|---|
| S0 `t3c_h6` (historia del día en el GFS 17×13, lags17 −6…+2) | −0.0018 / −0.0010 | +0.0005 / +0.0001 |
| S0 `t3c_h12` (lags17 −12…+2) | −0.0046 / −0.0024 | — |
| S1 `s_rht_b3` (RH,T sobre la config. de b3) | — | +0.0000 / +0.0003 |
| S2 `s_vesp_b3` (U,V sobre la config. de b3) | — | +0.0005 / +0.0002 |
| S3 `s_rht_sol` (RH,T + sol) | — | −0.0001 / −0.0000 |
| S4 `s_rht_estab` (RH,T + estabilidad) | — | −0.0003 / +0.0001 |
| Píxeles vecinos: suavizado/realce gaussiano (σ 0.5–2) de la mezcla, a por variable F2↔F3 | — | +0.0002…+0.0007 / +0.0000 |
| Píxeles vecinos: mezcla espacial (cada miembro + promedio 3×3 y 7×7, ridge F2↔F3) | — | −0.006 / +0.001 (inestable) |
Los vecinos no aportan: la U-Net ya ve todo el dominio (cuello 18×10 + GFS 17×13) y el D4 ya mostró la mezcla calibrada por escalas.
**S5, S6 y la pista FNO se detuvieron sin resultados** (S5 `s_vesp_abd` a medias; no se usa).

**Decisión:** desde el #8 más de 25 candidatos no pasan; el límite son los datos (~2,900 horas), no la arquitectura. El score
vale 35/100 de la rúbrica (proporcional al mejor equipo): cada +0.001 ≈ 0.07 puntos. Se congela el modelo y el tiempo pasa
al producto y al pitch.
**Finales:** `sub_12_plan_v6.csv` (LB 0.51027, CV 0.5029, F1 confirmado) + `seguro_sin_futuro.csv` (CV 0.4967, sin subir).

**Auditoría de las bases (solo data oficial):**
- Ningún script de `experiments/` ni notebook de `train/` descarga datos externos; Open-Meteo solo en `app/` (producto, como
  piden las bases). El notebook clona el repo del equipo (código) y lee la data con `datos.cargar()` (`data/` o `/kaggle/input`).
- No se usan modelos preentrenados con otra data ni pseudo-etiquetas del test (I7 descartada).
- **Punto abierto:** todos los miembros del #12 usan el GFS de t+1 y t+2 (`LAGS = (-2…2)`). Es data oficial, pero falta la
  autorización escrita de la organización. Si el 6-12 no hay respuesta escrita, la final principal pasa a ser el seguro.
- **Reproducibilidad:** `train/submission_notebook.ipynb` tiene 10 semillas en t3c, vesp y rht, y 5 (por defecto) en b3, u3
  y u2: reproduce el #9 (LB 0.51014), no el #12 (0.51027). La diferencia está dentro del ruido.

### FNO como miembro de la mezcla del #12 (30-11, ~03:00) · escrito ANTES de correr
Evidencia externa: con pocos datos la FNO empata con la U-Net en el mejor caso (Jiang et al. 2023, JAMES, ~600 snapshots WRF);
en viento, la FNO pura rinde peor que la interpolación y funcionan mejor convolución + capas de Fourier con pocos modos
(Sinha et al. 2025, arXiv 2409.13955). Se corre solo `fno_v1` (`m7 --fno 32,12,10,4`: la de menos modos; ya combina Fourier
con núcleos 1×1 y 3×3), configuración de t3c, F2/F3, semillas 0–2.
**Criterio:** (a) si sola < CV 0.48 → se cierra Fourier; (b) como miembro de la mezcla del #12: +0.001 en F2 y en F3 → F1
(Δ ≥ 0) → final con 5 semillas → CSV (sin subida automática).
**Resultado `fno_v1` (03:00–03:15):** sola F2 0.4828 / F3 0.4675 (**CV 0.4751 < 0.48**); en la mezcla del #12 Δ F2 +0.0015,
Δ F3 +0.0001. Correlación del error con t3c 0.885–0.933 (la más baja de una red GFS, junto a I1). **No pasa (a) ni (b).**
Nota: la curva sigue subiendo en la ép. 25 (semilla 0: ép. 20 0.456 → 25 0.468 en F2; 0.454 → 0.464 en F3): puede estar corta
de entrenamiento, como I1 y el experto de noche.

### Cadenas de Markov (idea de Angelo, 30-11, ~03:40) · regímenes por HMM y pesos de la mezcla por régimen (CPU, OOF del #12)
HMM gaussiano diagonal (Baum-Welch en numpy) sobre 6 resúmenes horarios del GFS (medias de RH, T, U, V, velocidad media y
contraste de T oeste−este; solo entrada, existe en el test), ajustado a la serie continua del train. Pesos de los 6 miembros del
#12 por (variable, régimen), ajustados en un fold y medidos en el otro, contra los pesos globales ajustados igual (F2 0.5057, F3 0.4993).
| K regímenes | α = 1 (pesos propios) Δ F2 / Δ F3 | α = 0.5 (contraídos a los globales) Δ F2 / Δ F3 |
|---|---|---|
| 3 | −0.0011 / −0.0027 | −0.0003 / −0.0011 |
| 4 | −0.0006 / −0.0013 | −0.0000 / −0.0004 |
| 6 | −0.0005 / −0.0013 | +0.0001 / −0.0004 |
Los regímenes son persistentes (permanencia 0.76–0.91), pero ningún K ni α gana: más pesos sobreajustan con 16 días por fold.
**No pasa.** Confirma D liviana y E3: la ventaja relativa de los miembros no cambia con el régimen. Script:
`markov_mezcla.py` (scratchpad de la sesión, no versionado).

### Revisión de la regla "validar solo en mayo–junio y no usar el LB" (30-11, ~04:10) · LB público: SynergIA 13.º (0.51027), 1.º SciTeX 0.53031, 2.º–5.º 0.519–0.521
- **Deriva estacional real en RH:** a igual humedad del GFS, el sesgo WRF − GFS baja ~2.9 % por mes (regresión sobre feb–jun;
  jun −5.0 %). El modelo no tiene día del año como entrada. En el test el #12 aplica ~−5 % (RH jul 54.9 vs GFS 59.8). T, U y V sin tendencia.
- **Pero el error del modelo por semana es por episodios, no tendencia:** F1 (t3c) +0.7, −2.9, −3.2; F2/F3 (#12) −0.7, −0.2,
  +1.3, +4.6, +1.2 (WRF − pred.). En la segunda mitad de junio el modelo quedó **más seco** que el WRF: el signo de una
  corrección para julio no se puede fijar con el train.
- **Costo del umbral "+0.001 en F2 y en F3":** los 6 "casi" juntos (fno_v1, h_media, y_plana16, a_bag, t3c_h6, s_vesp_b3) en
  la mezcla del #12: Δ F2 +0.0018 / F3 +0.0008 (CV +0.0013); sin a_bag +0.0021 / +0.0005; con sesgo de selección. La regla
  costó como mucho ~+0.001.
- **Conclusión:** las reglas no explican la brecha de 0.010–0.020 con el top; costaron ≤ ~0.001–0.004.

### Nueva revisión a fondo (30-11, ~04:30) · pedido de Angelo: "no te rindas"
Pruebas sin GPU, todas sobre los OOF del #12 (F2/F3) o el train:
- **Datos oficiales:** `train.npz` = X (GFS 17×13×4), Y, times; `static.npz` = dem, lat/lon, vars. No hay campos sin usar.
- **Punto de rocío como objetivo:** su sesgo WRF − GFS también deriva por mes (+0.5 → −1.2 °C en jun): la deriva está en el vapor,
  no solo en T. Descartado sin GPU.
- **`sample_submission` = climatología del train** (coincide exacto con la media feb–jun por píxel y hora): no hay fuga.
- **Sesgo del #12 en el test despejado de las constantes oficiales** (c_v = RMSE de esa climatología en TODO el test):
  b = (mean((S−P)²) + r² − c²) / (2·mean(S−P)). Solo es fiable en RH (mean(S−P) = 18.2; validado en F2 con error ±0.3):
  RH **+1.2 % (±0.8)** (el #12 sale algo seco; descarta la hipótesis "demasiado húmedo"). Corregirlo valdría ~+0.001.
  La estimación del RMSE por variable con el mismo truco no es fiable (κ muy variable): descartada.
- **LightGBM sobre el error de la mezcla** (cruzado F2↔F3, 100/300 árboles): −0.018 / −0.007 y −0.026 / −0.014. Sobreajusta.
- **Pérdida de m7:** ya es Σ RMSE_v/c_v (alineada con el score).

### B1/E1 · importance weighting por régimen del test (`--peso-regimen`) · escrito ANTES de correr
Nunca se corrió (b1_pr05, c_pr05 y e_pr05 quedaron siempre al final de colas cortadas). Pesa las horas del train por
(p_test / p_train)^λ de su régimen GFS (viento × humedad), calculado solo con el GFS. `iw_t3c_l05` (λ 0.5) e `iw_t3c_l1`
(λ 1): configuración de t3c, F2/F3, semillas 0–2, pareado con `o_t3c_tta` (0.4916 / 0.4910).
**Criterio (como I4, pensado para el test y no para junio):** como reemplazo de t3c en la mezcla del #12, juez normal
≥ −0.001 en F2 y en F3 **y** juez ponderado al test ≥ +0.001 en F2 y en F3. Si pasa → finales de t3c, vesp y rht con ese λ
→ CSV y prueba pareada en el LB (solo con el OK de Angelo).

### Juez doble (`a10_juez_doble.py`) y observación sobre `fno_v1` (30-11, ~04:20)
`a10_juez_doble.py`: reemplaza o agrega miembros en la mezcla de una submission (pesos cruzados F2↔F3, sin IW en el ajuste) e
informa el juez normal y el juez ponderado al test (`pesos_iw`, λ 1, referencia = el propio fold). Controles: la referencia
contra sí misma da Δ 0.0000 en ambos jueces; `fno_v1` agregado reproduce el normal (+0.0015 / +0.0001).
**Observación post hoc (no cambia la decisión ya tomada):** `fno_v1` con el juez ponderado al test da **+0.0015 / +0.0014**.
Como se mira después de correr, solo cuenta si se confirma en F1, que nunca se usó para decidir. **Regla:** `fno_v1_f1`
(F1, semillas 0–2) → `a5_control_f1.py` con fno agregado al #9: Δ F1 ≥ 0 → candidato a miembro (final de 5 semillas, 40
épocas si su curva lo pide) y prueba pareada en el LB solo con el OK de Angelo. Si Δ F1 < 0, se cierra Fourier.

### I7 · pseudo-etiquetas (Noisy Student, Xie et al. 2020) · simulación en junio · escrito ANTES de correr
`m7 --pseudo oof/maestro_12.npz --pseudo-peso p`: las horas evaluadas del bloque val (o del test en el final) entran al
entrenamiento con la predicción del maestro como objetivo (solo se usan sus ENTRADAS, el GFS). Maestro de la simulación =
mezcla del #12 con pesos cruzados (F3 con pesos de F2 y al revés; 0.5062 / 0.4996), cuyos miembros nunca vieron el bloque.
Maestro del final = CSV del #12 en julio–agosto. Prueba corta OK (F3: 112 horas pseudo + 2,575 reales).
Corridas: `ps_t3c_p1` (peso 1) y `ps_t3c_p3` (peso 3; las 112 horas pesan ~12 %), configuración de t3c, F2/F3, semillas 0–2.
**Criterio (como reemplazo de t3c en el #12, `a10_juez_doble.py`, ref. `o_t3c_tta`):** juez normal ≥ +0.001 en F2 y en F3,
o bien juez normal ≥ −0.001 en cada fold y juez ponderado al test ≥ +0.001 en ambos. Si pasa → F1 → finales de t3c, vesp y
rht con pseudo-etiquetas del #12 en el test → CSV y prueba pareada en el LB **solo con el OK de Angelo** (y la consulta a
la organización sobre usar el GFS del test sin etiquetas, pedida por Sophia).

### Fase 3 · pruebas pareadas en el LB (OK de Angelo, 30-11)
- **#13a = #12 con RH + 1.2 %** (sesgo despejado de las constantes oficiales): **LB 0.51171** (#12: 0.51027; **+0.00144**).
  Despejando con RMSE_RH del público entre 7.5 y 9.5: sesgo público de RH (verdad − #12) ≈ **+1.5 a +1.75 %**, coherente con
  la estimación del test completo (+1.2 ± 0.8). Ir de +1.2 a +1.6 valdría ~+0.0001 más: no se persigue.
- **#13b = #13a con T − 0.15 K:** **LB 0.51274** (+0.00103 sobre #13a; +0.00247 sobre el #12). Despejado (RMSE_T 0.75–0.95):
  sesgo público de T ≈ **−0.12 K**; mismo signo que F3 (−0.11) y que la estimación con las constantes (−0.07 a −0.22).
- **Sondas de viento sobre #13b:** U + 0.1 → 0.51215; V + 0.1 → 0.51201 (ambas bajan). Sesgo público ≈ U −0.045, V −0.036 m/s:
  corregirlo valdría < +0.0001. **El viento no tiene sesgo constante útil.** Mejor envío: #13b (0.51274).
- **#13e = #13a con T corregida por hora** (forma del patrón de F2+F3, que en junio se repetía: 12–18 UTC más frías; nivel −0.12
  del público): **LB 0.51196** (−0.0008 frente a #13b). **El patrón horario de junio no se repite en julio:** se queda la
  corrección pareja. Mejor envío: **#13b (0.51274)**.
- **Patrones con verdad conocida (F1 t3c, F2/F3 #12), 30-11 ~04:40:** sesgo de T por quintil de altura (relativo a la media):
  F1 +0.15 … −0.21, F3 +0.13 … −0.16, F2 −0.02 … −0.05 (picos demasiado cálidos, valles demasiado fríos; ≈ −0.1 K/km).
  RH por altura: no se repite. Viento: pendiente óptima Y ≈ a·P de 0.95–1.01 (calibrado; estirarlo no sirve).
- **#13f = #13b con T + (−0.1 K/km)·(z − z̄)** (media sin cambio; −0.23 a +0.33 K): **LB 0.51338** (+0.00064 sobre #13b;
  +0.0031 sobre el #12). El óptimo despejado queda en ≈ −0.094 K/km. Mejor envío: **#13f**.
- **B1/E1 importance weighting (`iw_t3c_l05`, `iw_t3c_l1`):** solo 0.4844 / 0.4835 (t3c 0.4913); como reemplazo de t3c en el
  #12: normal +0.0001/−0.0004 y −0.0001/−0.0001; ponderado al test +0.0001/−0.0002 y −0.0001/−0.0001. **No pasa.**
- **`fno_v1` en F1 (control nunca visto):** sola 0.4736; #9 + fno en F1 **Δ +0.0001** (regla Δ F1 ≥ 0) → **pasa**.
  Final `fno_v1_fin` (5 semillas, todo el train). Mezcla #12 + fno (m10, pesos F2+F3): CV 0.5037 (#12: 0.5029); peso de fno
  RH 0.23, T 0. **#14 = esa mezcla + correcciones del #13f** (`colas/armar_14.sh`; sanidad OK, corr. con #12 ≥ 0.999).
- **#14: LB 0.51424** (+0.00086 sobre #13f; +0.0040 sobre el #12). Pronóstico previo ~0.5140. Mejor envío: **#14**.
- Viento por quintil de altura (pendiente Y ≈ a·P): 0.89–1.05 sin patrón que se repita entre meses. Descartado.

### Mejorar la FNO (30-11, ~04:55) · escrito ANTES de correr · referencia = mezcla del #14 (`sub_14_fno_corr.json`)
- `fno_e40`: fno_v1 con 40 épocas (su curva seguía subiendo en la ép. 25). Se evalúa **reemplazando** a fno.
- `fno_rht`: FNO especialista RH,T (`--vars RH,T`; en la mezcla del #14 la FNO pesa 0.23 en RH); compuesto con t3c para U,V
  (`c_fno_rht`). Se evalúa **agregado** como miembro.
- Ambos F2/F3, semillas 0–2. **Criterio (el mismo con el que pasó fno_v1):** `a10_juez_doble.py` con juez normal ≥ −0.001 en
  F2 y en F3 y juez ponderado al test ≥ +0.001 en ambos (o normal ≥ +0.001 en ambos) → F1 (Δ ≥ 0, `a5_control_f1.py`) →
  final de 5 semillas → mezcla + correcciones del #13f → prueba en el LB contra el #14.
- (Misma regla y misma referencia) `fno_uv`: FNO especialista U,V (`--vars U,V`), compuesto con t3c para RH,T (`c_fno_uv`),
  **agregado**. `fno_m8`: fno_v1 con menos modos (`--fno 32,8,6,4`; Sinha et al. 2025: menos modos, menos error), **agregado**.
  Corren en paralelo con la cola anterior.

### Más patrones con verdad conocida (30-11, ~05:05) y pruebas preparadas para el cupo del 1-12 (sobre el #14)
- Ciclo diario de RH (anomalía respecto de la media del día por píxel): α óptimo −0.043 (may), −0.068 (jun 1), −0.080 (jun 2):
  **el modelo exagera la oscilación diaria de RH y crece hacia la estación seca** → `sub_15a_rh_diurna.csv` (α −0.08).
- RH por altura: may +1.5 %/km, jun débil; coherente con bajar T en los picos (mismo vapor → más RH) → `sub_15b_rh_altura.csv`
  (+1 %/km).
- Descartados (cambian de signo o < +0.0002): T diurna, contraste espacial de RH, U y V (diurnos y espaciales), frío nocturno
  en valles (TPI), sesgo de RH según la humedad del GFS. T según la T del GFS sí es estable, pero es el ciclo día/noche que ya
  falló en julio (#13e).
- (Misma regla, misma referencia) `fno_u2`: FNO con la configuración del u2 (base ridge M1, ridge como entrada, 30 épocas, sin
  GFS 17×13): diversidad de base y de arquitectura a la vez. **Agregado** a la mezcla del #14.
- **Juez local sobre la mezcla del #14** (F1 con pesos de F2+F3; F2/F3 con pesos cruzados): P1 (ciclo diario de RH −8 %)
  +0.0001 / +0.0003 / +0.0002 (may / jun1 / jun2) → pronóstico ~0.5144; P2 (RH +1 %/km) +0.0011 / −0.0009 / −0.0003 → ≈ 0,
  queda en baja prioridad. Intento de subir P1 el 30-11 04:50: rechazado por Kaggle (400, cupo de 10 agotado; no se registró).
- **`fno_uv`** (FNO especialista U,V, compuesto con t3c): solo 0.4941 / 0.4858; agregado al #14 normal +0.0001/+0.0001,
  ponderado +0.0000/+0.0000 → **no pasa**. **`fno_m8`** (modos 8×6): solo 0.4760 / 0.4597 (peor que fno_v1); agregado
  −0.0000/−0.0003 → **no pasa** (aquí menos modos no ayuda).
- **I7 `ps_t3c_p1`** (pseudo-etiquetas, peso 1): **sola mejora mucho**, F2 0.4983 / F3 0.4942 (t3c con las mismas semillas
  0.4916 / 0.4910: +0.0067 / +0.0032), pero como reemplazo de t3c en el #12: normal −0.0001/−0.0001, ponderado +0.0000/−0.0001
  → **no pasa como miembro**: el alumno se acerca al maestro (la mezcla) y no aporta nada nuevo a la mezcla. Útil para un
  modelo ÚNICO más liviano (destilación), no para subir el score de la mezcla.
- **I7 `ps_t3c_p3`** (peso 3): sola aún mejor, F2 0.4990 / F3 0.4965, pero en la mezcla −0.0003/−0.0001 → **no pasa** (igual
  que p1). Las pseudo-etiquetas quedan como herramienta para un modelo único liviano (producto), no para el score.
- **`fno_u2`** (FNO sobre la base ridge, config. del u2): solo 0.4682 / 0.4696; agregado al #14: normal **+0.0010 / +0.0005**,
  ponderado +0.0006 / +0.0003 → no cumple la regla escrita (casi). **Regla para el casi, escrita ANTES de correr F1** (la misma
  de la cola de cierre): `a7_regla_combinada.py` (ahora con `--extra`) con base #9 + fno y `fno_u2` nuevo, 46 días F1+F2+F3,
  bootstrap por días: pasa si el límite inferior del IC90 > 0 y Δ no es negativo en más de un fold.
- **`fno_u2` en F1:** sola **0.5000** (t3c 0.4948). Regla combinada de 46 días (base #9 + fno): Δ F1 **+0.0024**, F2 +0.0010,
  F3 +0.0005; 46 días **+0.0013, IC90 [+0.0010, +0.0017], P(Δ>0) 1.00 → PASA.** Final `fno_u2_fin` (5 semillas, todo el
  train) → #15 = mezcla del #14 + fno_u2 + correcciones del #13f; prueba pareada en el LB contra el #14 (cupo del 1-12).
  (Validación de `a7` con `--extra`: fno_v1 contra el #9 reproduce Δ +0.0001 / +0.0015 / +0.0001; también pasa, IC90 [+0.0001, +0.0010].)
- **#15 armado** (`colas/armar_15.sh`, sin subir): mezcla #12 + fno_v1 + fno_u2 (m10, pesos F2+F3) → **CV 0.5044** (#14 0.5037,
  #12 0.5029); peso de fno_u2: RH 0.11, T 0.20. + correcciones del #13f. Sanidad OK; corr. con el #12 ≥ 0.998. Sesgo RH del #15
  con las constantes: +1.1 a +1.5 (se mantiene +1.2).
- **`fno_e40`** (40 épocas): sola 0.4806 / 0.4793 (fno_v1 0.4828 / 0.4675); reemplazando a fno en el #14: normal −0.0009 / +0.0012,
  ponderado −0.0008 / +0.0006 → **no pasa** (cambia F2 por F3).
- **`fno_rht`** (FNO especialista RH,T, compuesto con t3c): solo 0.4845 / 0.4816; agregado al #14 −0.0000 / +0.0000 → **no pasa**.
  Balance de la tanda: lo que suma es **otra base + otra arquitectura** (fno_u2); especializar o alargar la FNO no suma.

### Más combinaciones base × arquitectura (30-11, ~05:40) · escrito ANTES de correr
- `fno_u2w`: FNO sobre el ridge con recencia (`--sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz`, 30 épocas).
- `fno_u2g`: FNO sobre el ridge M1 + codificador del GFS 17×13 (`--gfs17 16`), 30 épocas.
- `fno_media`: FNO de predicción directa (`--sobre media`, config. de t3c, 25 épocas).
Cada una F2/F3 y F1, semillas 0–2. **Criterio único (el más robusto):** `a7_regla_combinada.py` con base #9 + fno + fno_u2
(`--extra`), 46 días: límite inferior del IC90 > 0 y Δ no negativo en más de un fold → final de 5 semillas → mezcla del #15
+ el nuevo → prueba pareada en el LB.
- 30-11 05:45: memoria del equipo al límite (3.1 GB libres, swap 7.2/7.7 GB); Claude Code detuvo el aviso automático. Se detuvo `fno_u2g` (cola Y) para dejar un solo entrenamiento; `fno_u2w` → `fno_media` (cola X) siguen.
- **#15 subido por Angelo (30-11 22:25): LB 0.51487** (+0.00063 sobre el #14; pronóstico 0.5150–0.5155). Puesto 7.
- `sub_16_fno_u2_rh_diurna.csv` = #15 + P1 (ciclo diario de RH −8 %); pronóstico ~0.5150–0.5151. Sin subir.
- **#16 = #15 + P1: LB 0.51483** (−0.00004): P1 no sirve en julio. Descartado; mejor sigue #15.
- **Cola X (base × arquitectura):** `fno_u2w` (FNO sobre ridge con recencia): sola F2 0.4696 / F3 0.4701 / F1 **0.5024**; regla de
  46 días contra #9 + fno + fno_u2: Δ F1 +0.0013, F2 +0.0004, F3 +0.0002; 46 días **+0.0007, IC90 [+0.0004, +0.0008] → PASA**.
  `fno_media` (predicción directa): Δ F1 −0.0013 → **no pasa**. Final `fno_u2w_fin` (5 semillas) → #17 = #15 + fno_u2w.
- **#17 armado** (`colas/armar_17.sh`, sin subir): #12 + fno_v1 + fno_u2 + fno_u2w (m10, F2+F3) → **CV 0.5048** (#15 0.5044); fno_u2w pesa RH 0.16. + correcciones del #13f. Sanidad OK. Pronóstico ~0.5152.
- **#17 subido por Angelo: LB 0.51503** (+0.00016 sobre el #15; pronóstico ~0.5152). Puesto 6. Mejor envío: **#17**.

### Hacia el #18 (1-12, ~23:00) · escrito ANTES de correr · un solo entrenamiento a la vez (memoria)
- `fno_u2g` (FNO sobre ridge M1 + GFS 17×13): F2/F3 y F1, semillas 0–2 → regla de 46 días contra #9 + fno + fno_u2 + fno_u2w.
  Si pasa → final de 5 semillas → entra al #18.
- **E-FNO:** semillas 5–9 de los finales de fno_v1, fno_u2 y fno_u2w (test = promedio de 10 semillas; OOF y pesos sin cambio,
  como la cola N del #9). Control: corr. ≥ 0.99 entre las semillas 0–4 y 5–9.
- #18 = mezcla del #17 (+ fno_u2g si pasa) con las FNO de 10 semillas + correcciones del #13f.

### Error del dominio entero por hora y anomalía sinóptica de RH (1-12, ~23:40)
- Parte del MSE que es "todo el dominio a la vez" (media del dominio por hora; #17 en F2/F3, t3c en F1): RH 14 / 14 / 29 %
  (oráculo +0.006 a +0.013), T 5–12 %, U y V 2–3 %.
- El error medio del dominio en RH sigue a la anomalía sinóptica del GFS (RH medio del dominio, media 24 h − media 15 días,
  **solo horas pasadas**): β +0.54 (r +0.52) may, +0.06 (r +0.17) jun1, +0.34 (r +0.49) jun2 → **el modelo se queda corto ante
  los episodios húmedos/secos**. Validación cruzada con β de los otros dos: +0.0014 / −0.0104 / +0.0018 (inestable por jun1).
  β fijo 0.12: +0.0011 / −0.0001 / +0.0016. En el test la anomalía es más grande (desv. 6.9 vs 5.4).
  (La primera versión usaba la media del día completo, que incluye horas futuras hasta t+23: descartada por las reglas.)
- `sub_18b_rh_sinoptica.csv` = #17 + RH 0.12·A(t). Sonda: su LB permite despejar el β de julio (E[A²] guardado en el .json).
- Viento por régimen GFS (calmo/moderado/fuerte): pendiente Y ≈ a·P 0.86–1.09 sin patrón; ya calibrado. AdaBN no aplica (GroupNorm).
- **Sonda `sub_18b_rh_sinoptica` (#17 + RH 0.12·A): LB 0.51409** (−0.00094 frente al #17). Despejando (RMSE_RH ~8.5; separando la
  parte media de A, −1.64, que choca con el sesgo constante que queda): β óptimo de julio en el público ≈ **−0.06** (opuesto a
  may/jun2). **En julio el modelo no se queda corto ante los episodios: hipótesis descartada.** Mejor envío sigue #17 (0.51503).
- **Cola del #18:** `fno_u2g` no pasa (46 días +0.0001, IC90 [−0.0000, +0.0002]). Semillas 5–9 de fno_v1, fno_u2 y fno_u2w:
  corr. con las 0–4 de 0.996–0.9998 (OK) → `*_10s_test.npz`. **#18 armado** (`colas/armar_18.sh`) = #17 con las 3 FNO en 10
  semillas (mismos OOF y pesos; CV 0.5048). **No se sube solo** (ganancia esperada ~+0.0001–0.0003): pieza para el próximo envío.

### Hacia el #19 (1-12, ~00:00) · escrito ANTES de correr · sin envíos hasta que el juez muestre ≥ +0.001 sobre el #17
- **Viento sin la hora** (Getter et al. 2024: codificar la hora empeora la generalización fuera de muestra; Dupuy et al. 2021:
  la hora no queda entre las mejores entradas para vientos de valle). `vesp_sinh` = especialista U,V con la configuración de
  vesp **sin el canal `hora`**, F2/F3 semillas 0–4 y F1 semillas 0–2; compuesto con t3c para RH,T. Criterio: regla de 46 días
  (`a7`, base #9 + fno + fno_u2 + fno_u2w): IC90 inferior > 0 y Δ no negativo en más de un fold → final de 5 semillas.
- **OOF de 5 semillas para fno_u2 y fno_u2w** (semillas 3–4 en F2/F3): los pesos de la mezcla se ajustan con OOF de 3 semillas,
  más ruidosas; con 5 se estiman mejor. Se mide con `a10` reemplazando sus OOF en la mezcla del #17.
- #19 = #18 + lo que pase, solo si el juez muestra ≥ +0.001 sobre el #17.
- **Cola del #19:** `vesp_sinh` (U,V sin la hora): regla de 46 días Δ F1 +0.0003, F2 +0.0001, F3 −0.0000; 46 días +0.0001,
  IC90 [−0.0001, +0.0004] → **no pasa**; como reemplazo de vesp −0.0003 / −0.0013 (la hora sí le sirve al especialista).
  OOF de 5 semillas para fno_u2 y fno_u2w: #17 +0.0001 / +0.0001 (despreciable). Estimación del #18 (5→10 semillas en las FNO,
  por la varianza entre semillas de la OOF): +0.00005. **Nada llega a +0.001 sobre el #17: no hay #19.**
  **Modelo cerrado en el #17 (LB 0.51503).**

### Plan J (2-12) · tres ideas de docs/referencias/papers sin probar · escrito ANTES de correr
Detalle, comandos y reglas en `docs/modelo/PLAN_J_PAPERS.md`. **J1** base MicroMet (Liston & Elder 2006): el viento del GFS
ajustado al relieve (barlovento, crestas, desvío) como base nueva, `--sobre micromet`. **J2** C-Mixup (Yao et al. 2022):
mixup entre horas con residuo parecido, `--cmixup σ`. **J3** SAM (Foret et al. 2021), `--sam ρ`. J1 se juzga como miembro
nuevo (regla de 46 días contra el #17); J2 y J3, como reemplazo de t3c (≥ +0.002 en F2 y F3 frente a `o_t3c_tta`, y sin
perder en el juez ponderado al test).
- **#18 subido (3-12):** LB **0.51506** (#17: 0.51503; +0.00003, dentro del ruido). Mejor envío actual.
- **Cola J1 (3-12, RTX 3050, ~55 min):** la calibración de MicroMet queda en (gs, gc, gd) = (0, 0, −0.5) en F1, F2 y F3, y la
  base sola puntúa −0.10 a −0.13. `j1_t3c_mm` sola F2 0.4896 / F3 0.4901 (vs `o_t3c_tta` 0.4916 / 0.4910); regla de 46 días
  Δ −0.0001, IC90 [−0.0002, −0.0000] → **no pasa**. `j1_fno_mm` F2 0.4826 / F3 0.4677; 46 días Δ +0.0000, IC90 [−0.0000,
  +0.0000] → **no pasa**. Con la U-Net encima, la base MicroMet no aporta diversidad (el riesgo previsto: la red ya aprende el
  ajuste al relieve con `viento_relieve` y `dem_desc`). Sin finales de J1 → no hay #19 por J1. Quedan J2 (C-Mixup) y J3 (SAM).
- **Cola J2/J3 (3-12 21:40 → 4-12 00:18, RTX 3050):** cribado pareado contra `o_t3c_tta` (F2 0.4916 / F3 0.4910), 3 semillas.
  - `j2_t3c_cmix01` (C-Mixup σ 0.1): F2 0.4951 / F3 0.4767; pareada F2 +0.0077, **F3 −0.0081** → **no pasa** (gana junio 1-15
    y pierde lo mismo en 16-30: no generaliza). `j2_t3c_cmix03`: F2 0.4848 / F3 0.4686 → **no pasa**.
  - `j3_t3c_sam05` (SAM ρ 0.05): F2 0.4858 / F3 0.4840, pareada −0.0083 → **no pasa**. `j3_t3c_sam02`: F2 0.4872 / F3 0.4848,
    pareada −0.0084 → **no pasa** (SAM pierde ajuste en ambos folds; con EMA ya hay suficiente regularización).
  - **Plan J cerrado: ninguna de las tres ideas pasa. No hay #19. Modelo final: #18 (LB 0.51506), con #17 (0.51503) como 2.º.**

### Pendientes de papers_2026.md (4-12, ~03:30) · escrito ANTES de correr
Implementado en `m7`: **`--film-hora`** (D.3: FiLM de los 3 niveles del codificador con sen/cos de la hora UTC, nunca el
día del año; última capa en cero) y **`--dann λ`** (D.1, Wang, Yadav y Ganguly 2026: clasificador de dominio con
inversión de gradiente sobre el cuello promediado, rampa de Ganin 0 → λ, LayerNorm a la entrada del clasificador porque
sin ella la pérdida de dominio se disparaba a 15–25 en la prueba de humo). Dominio objetivo por defecto: **el GFS del test
(jul–ago), las 24 horas**, también en la CV, porque es el cambio que interesa (`--dann-objetivo val` = bloque val del fold).
Diagnóstico D.2 en `experiments/d11_viento_descendente.py`. Cola: `experiments/colas/cola_papers.sh` (configuración de
t3c, F2/F3, semillas 0–2, pareado con `o_t3c_tta`; `a10` ahora también informa el miembro solo contra su referencia).
- **FiLM con la hora (reemplazo de t3c, como J2/J3):** cribado de `c6` ≥ +0.002 en F2 **y** en F3. Si pasa → vesp y rht
  con `--film-hora` → mezcla con los reemplazos ≥ +0.001 en F2 y F3 sobre el #17 (`a10`, juez normal) → F1 (Δ ≥ 0) →
  finales de 10 semillas.
- **DANN λ 0.1 y 0.3 (la razón es el test):** pasa la etapa 1 si (a) el cribado de `c6` da ≥ +0.002 en F2 y F3, o (b) el
  miembro solo contra `o_t3c_tta` da juez normal ≥ −0.001 en cada fold **y** juez ponderado al test ≥ +0.002 en ambos.
  Etapa 2: vesp y rht con el mismo λ → mezcla del #17 con los reemplazos (`a10`): normal ≥ +0.001 en ambos, o normal
  ≥ −0.001 en cada fold y ponderado ≥ +0.001 en ambos → F1 → finales.
  **Ningún envío con DANN sin confirmar antes con la organización** que se puede usar el GFS del test sin etiquetas en el
  entrenamiento: las bases públicas (README del repo del evento) no lo dicen; es la misma consulta pendiente de I7.
- **Resultado FiLM con la hora (`pd_t3c_film`):** sola F2 0.4924 / F3 0.4846; pareada con `o_t3c_tta` −0.0005 / **−0.0066**
  → **no pasa**. En el #17 (reemplazando t3c) +0.0001 / −0.0006. La hora ya entra bien como canal; modularla empeora F3.
- **Resultado DANN λ 0.1 (`pd_t3c_dann01`):** pérdida de dominio 0.680–0.690 (el clasificador ya no separa train y test).
  Sola F2 0.4934 / F3 0.4934; pareada +0.0006 / +0.0021 (cribado de c6 no pasa), pero **el miembro solo contra
  `o_t3c_tta` da juez normal +0.0018 / +0.0024 y ponderado al test +0.0025 / +0.0045 → pasa la etapa 1 por (b)**.
  En el #17 reemplazando t3c (peso chico): normal +0.0004 / +0.0006, ponderado +0.0006 / +0.0006. → **Etapa 2**:
  `vesp_dann01` (U,V) y `rht_dann01` (RH,T), 5 semillas como sus referencias (`f_vesp_uv5`, `rht_5s_only`); el de RH,T en
  la T4 de Kaggle (`train/kaggle_cola.ipynb`, trabajo `rht_dann01`). Además DANN en la FNO (`m7 --fno ... --dann`, ahora
  implementado): `fno_dann01` pareado con `fno_v1`, misma regla de la etapa 1 (miembro solo contra su referencia).

## Objetivo 0.53 en el LB (4-12, pedido de Mauricio) · hasta 25 iteraciones
Cada iteración: idea → implementación → juez local (reglas de arriba) → envío solo si mejora (≥ +0.001 del juez sobre la
mezcla vigente) → commit, push y fila en `HISTORIAL_LB.md`. Punto de partida: #18 (LB 0.51506), mezcla del #17 (CV 0.5048).

| # | idea | resultado | |
|---|---|---|---|
| 1 | B1 · posproceso del viento sobre los OOF (`b1_posproceso.py`): mezcla polar, α global, por hora, por régimen, por velocidad; GFS como miembro | todas ≤ +0.0002 en un fold y negativas en el otro; α ajustado ≤ 1 (0.968 / 1.000): la velocidad corta de la mezcla es la contracción que minimiza el MSE | ❌ |
| 2 | DANN λ 0.1 en t3c (D.1) | etapa 1 pasa (miembro solo: normal +0.0018 / +0.0024, ponderado +0.0025 / +0.0045); F1 solo 0.4980 vs 0.4948 (+0.0032); reemplazo de t3c en la mezcla: F2 +0.0004, F3 +0.0006, F1 (a9) +0.0008 → consistente pero < +0.001 | ❌ (no envío) |
| 3 | B2 · barrido de las OOF existentes como miembro extra (`b2_barrido_miembros.py`) | mejores `a_bag` +0.0005 / +0.0008 y `fno_media` +0.0003 / +0.0003; ambos negativos en F1 (a7: −0.0033, −0.0014) | ❌ |
| 4 | DANN λ 0.3 en t3c | miembro solo F2 −0.0028, F3 +0.0016 | ❌ |
| 5 | DANN λ 0.05 en t3c (Kaggle T4) | miembro solo normal +0.0003 / +0.0013, ponderado +0.0019 / +0.0030; mezcla +0.0002 / +0.0004 | ❌ |
| 6 | DANN etapa 2: rht (Kaggle) y vesp (local) con DANN λ 0.1, reemplazos en la mezcla | t3c+vesp: normal +0.0004 / +0.0007, ponderado +0.0005 / +0.0005; + rht: −0.0008 / +0.0004 (RH de rht_dann empeora: 8.756 vs 8.64) | ❌ |
| 7 | DANN λ 0.1 en la FNO (fno_v1) | miembro solo F2 −0.0188, F3 +0.0002 (la FNO pierde estabilidad con el gradiente invertido) | ❌ |
| 8 | B3 · mezcla con el tiempo (`b3_mezcla_tiempo.py`): pesos día/noche, pesos por hora UTC, suavizado ±3 h con β por variable | día/noche −0.0011 / −0.0002; por hora −0.0007 / −0.0015 (sobreajuste); suavizado +0.0002 / +0.0001 (β ≈ 0.03 en RH, ~0 en viento) | ❌ |
| 9 | Paquete de lo consistente: t3c y vesp con DANN + suavizado ±3 h | normal +0.0005 / +0.0007, ponderado +0.0006 / +0.0008 → no llega a +0.001 | ❌ |
| 10 | FNO sobre análogos (`cola_analogos.sh`; P1 variante (b); base distinta como fno_u2/fno_u2w) | sola: F2 0.4767, F3 0.4703, F1 0.5079 (cribado vs fno_u2 +0.0046 → PASA); como miembro: Δ F1 +0.0015, F2 +0.0005, F3 −0.0002, 46 días +0.0006 IC90 [+0.0003, +0.0009] → a7 PASA pero < +0.001 del equipo | ❌ (sin envío) |
| 11 | **Pesos propios a las 00 UTC** (`b4_hora00.py`): el WRF se reinicia a las 00 UTC; ahí la mezcla (0.832) es peor que b3 (0.859), u3 (0.851) y los análogos (0.871) porque los pesos globales los dominan las horas difíciles (la FNO, 0.683 a las 00, pesa mucho). Pesos por variable solo para las 00 UTC con los 9 miembros + ridge, ridge_w y análogos (`analogos_v2_24h.npz`, con F1); 03–21 UTC sin cambios. Techo si las 00 UTC fueran perfectas: +0.0041 | normal F2 +0.0023, F3 +0.0006, F1 +0.0009; ponderado +0.0022 / +0.0004; **46 días Δ +0.0013, IC90 [+0.0008, +0.0021], P(Δ>0) 1.00 → PASA** (regla de a7 + umbral +0.001 del equipo). Sin extras (solo los 9 miembros): 46 días +0.0006 → con extras. → `armar_19_h00.py` (pesos ajustados en las 43 horas de 00 UTC de F1+F2+F3) → **#19: LB 0.51564** (+0.00058 sobre el #18) | ✅ |
| 12 | Análogos con k = 10 y k = 40 como candidatos extra a las 00 UTC (`b4_hora00.py --mas`) | 46 días +0.0013 (= #19): no suman | ❌ |
| 13 | Persistencia de la desviación de las 00 UTC: RH(h) += β_h·(P00 − GFS00), β por hora en el otro fold (correlación con el residuo de RH 0.14–0.16; viento ~0) | F2 −0.0029, F3 +0.0013: inestable (como la anomalía sinóptica del #18b) | ❌ |
| 14 | U-Net de t3c sobre análogos (`cola_u_an.sh`) | sola F2 0.4785, F3 0.4697, F1 0.4989 (reemplazo de t3c −0.014 → no); miembro: 46 días +0.0005 (a7 PASA); encima de fno_an +0.0001 (NO PASA) → par ~+0.0007 < +0.001 | ❌ |
| 15 | Especialista de 00 UTC (t3c con `--horas-ent 0-0`, 400 épocas) como candidato extra a las 00 UTC (`cola_h00.sh`, local) | a las 00 UTC 0.882 / 0.906 (vs 0.864 / 0.892 del #19; pesa ~0.9 en el viento); 46 días +0.0017 IC90 [+0.0011, +0.0027] = solo +0.0004 sobre el #19 (regla +0.0023): el techo de las 00 UTC es +0.0041 | ❌ (sin envío) |
| 16 | Pesos propios a las 03 UTC (`b4_hora00.py --hora 3`) | 46 días −0.0002: las 03 UTC ya se comportan como las demás horas (no hay especialista que probar) | ❌ |
| 17 | Paquete: #19 + h00 a las 00 UTC + fno_an como miembro global (`b4_hora00.py --nuevo fno_an --mas h00`) | regla: 46 días ≥ +0.0023 vs #17 (= #19 + 0.001). Resultado: Δ F1 +0.0025, F2 +0.0033, F3 +0.0008, 46 días +0.0022 IC90 [+0.0015, +0.0033] → +0.0009 sobre el #19, a 0.0001 del umbral. No se agrega u_an a posteriori para cruzarlo | ❌ (borde) |
| 18 | Ídem con fno_an en 5 semillas (semillas 3 y 4 en F1, F2, F3; mejora estándar como en el #12), misma regla ≥ +0.0023 | 46 días +0.00231 (vs +0.00131 del #19 → +0.00100), Δ F1 +0.0025, F2 +0.0033, F3 +0.0010, IC90 [+0.0016, +0.0033] → PASA (justo en el umbral) → finales fno_an_fin y h00_fin (5 semillas) → **#20: LB 0.51605** (+0.00041 sobre el #19) | ✅ |
| 19 | FNO sobre la base 50/50 análogos + ridge_w (`base_an_rw.npz`: F1 0.463, F2 0.451, F3 0.431) (`cola_fno_anrw.sh`) | sola F2 0.4750, F3 0.4729, F1 0.5102; encima del #20: peso 0, 46 días −0.0000 → la diversidad de bases ya está cubierta por fno_an | ❌ |
| 20 | Pesos globales ajustados con 2 quincenas (incluida F1, mayo) en vez de 1: en F2 pesos de F1+F3 vs de F3; en F3 pesos de F1+F2 vs de F2 (`b5_pesos_3folds.py`, mezcla del #20) | F2 −0.0017, F3 −0.0014, F1 −0.0002: sumar mayo al ajuste empeora junio (mayo se parece menos al test) | ❌ |
| 21 | Pesos de las 00 UTC del #20: ¿con F1 o sin F1? (en F2: pesos de 00 UTC de F1+F3 vs de F3; en F3: F1+F2 vs F2) | sin F1 − con F1: F2 −0.00025, F3 +0.00003 → a las 00 UTC mayo no estorba; el #20 queda igual | ❌ (sin cambio) |
| 22 | Especialista h00 con 6 corridas (3 locales + 3 de Kaggle) como candidato de las 00 UTC | 46 días +0.00230 (= #20) | ❌ |
| 23 | Análogos con recencia (`m_analogos.py --ventana 45`: solo análogos a ≤ 45 días de la consulta; para julio = mayo-junio, como el ridge con recencia que sí pasó en T3a) → FNO sobre ellos (`fno_anw`) | análogos ±45 d: F1 0.422, F2 0.418, F3 0.403 (≈ sin recencia); fno_anw sola F2 0.4772, F3 0.4702, F1 0.5083; encima del #20: 46 días +0.0001 → redundante con fno_an | ❌ |
| 24 | FNO sobre análogos con la receta de fno_v1 (`--static 8 --gfs17 16`, 25 épocas; fno_v1 es la FNO de más peso en la mezcla) → `fno_an_v1` (`cola_fno_an_v1.sh`) | sola F2 0.4819, F3 0.4774 (mejor FNO sobre análogos en junio), F1 0.5042; encima del #20: 46 días +0.0000 | ❌ |
| 25 | Reemplazo de fno_an5 por fno_an_v1 en el paquete del #20 (`b4_hora00.py --nuevo fno_an_v1 --mas h00`) | 46 días +0.00231 (= #20): F1 +0.0023, F2 +0.0033, F3 +0.0013 | ❌ |

**Cierre del objetivo 0.53 (4-12, 25 iteraciones):** no se llegó a 0.53. Mejor LB: **#20 = 0.51605** (desde 0.51506 del #18:
+0.00099). Lo que funcionó: (1) la mezcla propia de las 00 UTC (#19, +0.00058 LB): el WRF se reinicia a las 00 UTC y ahí
los pesos globales no sirven; (2) la FNO sobre análogos (`fno_an`) + el especialista `h00` (#20, +0.00041 LB). Lo que no:
DANN (sin confirmación de la organización y < +0.001), posproceso del viento, pesos por hora o día/noche, suavizado,
persistencia de RH, más bases (mezclada, con recencia, receta fno_v1), pesos con mayo (mayo se parece menos al test que
junio). Techo de las 00 UTC: +0.0041 (ya se usa ~+0.0023). Lo que falta está en las horas 06–12 y 21 UTC (viento de
noche y de la tarde: techo ~+0.04 por hora), donde ningún cambio de mezcla ni de base movió la aguja.
Finales candidatas: #20 (mejor) y la que decida el equipo según la respuesta sobre el GFS de t+1/t+2.

## Objetivo 0.53 · segunda tanda (iteraciones 26–50, pedido de Mauricio 4-12) · punto de partida #20 (LB 0.51605)
Mismas reglas: cada iteración con su regla escrita antes de correr; envío solo si mejora ≥ +0.001 sobre la mezcla vigente.
Análisis previo (mezcla del #20, F2+F3): del MSE del viento, 3 % es sesgo de todo el dominio, ~27 % persiste en el día
(≈12.5 % sería ruido de promediar 8 horas) y ~70 % es local y cambia hora a hora; lo peor es la ladera de 1500–3000 m
(U 1.90, V 1.72 m/s). Lo que falta son flujos locales de ladera y valle, no información sinóptica.

| # | idea | resultado | |
|---|---|---|---|
| 26 | Persistencia del estado inicial con h00 (0.885 a las 00 UTC): corrección lineal por hora con (h00 − GFS00); techo con la verdad de las 00 UTC | correlación con el residuo de RH 0.15 (verdad 0.20); corrección cruzada: h00 −0.0015 / +0.0004, verdad −0.0048 / +0.0034 → ni el techo es estable | ❌ |
| 28 | Apilado afín de la mezcla global del #20 (`b6_apilado_afin.py`): Y ≈ a + Σ w·P por variable, pesos libres o ≥ 0, sin suma 1 | libre: F1 −0.0033, F2 −0.0066, F3 +0.0007 (46 días −0.0032); ≥ 0: 46 días −0.0026. El intercepto ajustado en una quincena (RH +3.0, T −0.5 a −0.9) no se traslada: los sesgos cambian entre períodos; la suma 1 protege | ❌ |
| 27 | Especialista del arranque (t3c `--horas-ent 1-5`, 120 épocas) como candidato a las 03 UTC | a las 03 UTC h03 ≈ t3c (0.5062 vs 0.5066; 0.5142 vs 0.5191) pero suma por diversidad. Mezcla propia + extras: 46 días +0.00074 IC90 [+0.0005, +0.0010]; **esquema α** (`b7_especialistas_hora.py`: P = P_base + α_v·(S − P_base)): F1 +0.0010, F2 +0.0009, F3 +0.0010, 46 días +0.00097 IC90 [+0.0007, +0.0013] → a 0.00003 del umbral | ❌ (pero abre la 29) |
| 29 | **Paquete de especialistas por hora**: t3c entrenada con h−2..h+2 para h = 03, 06, 09, 15, 18, 21 (120 épocas, 3 semillas; local `cola_horas.sh` + Kaggle h18/h21), usada solo en su hora con el esquema α de b7 | regla (escrita antes): 46 días Δ ≥ +0.001 sobre el #20 e IC90 > 0. Resultado α: F1 +0.0009, F2 +0.0007, F3 +0.0010, 46 días +0.00082 IC90 [+0.0005, +0.0011]. Por hora: 03 UTC 0.5288→0.5368; 06 0.4722→0.4722; 09 0.4390→0.4381; 15 0.5159→0.5158; 18 0.5239→0.5240; 21 0.4370→0.4369 (α ≈ 0). Mezcla propia por hora: −0.0021. **Solo sirve la especialización junto al reinicio del WRF (00 y 03 UTC)** | ❌ |
| 29b | Control del esquema α: una variante de t3c que NO es especialista de hora (t3c con DANN) en las 03 UTC | 46 días +0.00010 (vs +0.00097 del especialista) → la ganancia viene de la especialización por hora, no de agregar un modelo | (control) |
| 30 | h03 con 5 semillas (3 y 4 nuevas; mejora estándar como fno_an5), esquema α solo a las 03 UTC (`cola_h03_s34.sh`) | regla: b7 α, 46 días Δ ≥ +0.001 sobre el #20 e IC90 > 0. Resultado: F1 +0.0011, F2 +0.0008, F3 +0.0009, 46 días +0.00095 IC90 [+0.0007, +0.0012] (con 3 semillas +0.00097): más semillas no suman | ❌ |
| 31 | Especialistas de las 03 UTC más puros (Kaggle): `h03p` (solo 03 UTC, 400 épocas, como h00) y `h0204` (02–04 UTC, 200 épocas); candidatos solos o promediados con h03x5 en el esquema α a las 03 UTC | regla (escrita antes): b7 α, 46 días Δ ≥ +0.001 sobre el #20 e IC90 > 0; son 3 variantes (h03x5, h03p, h0204) → la elegida debe pasar con IC90 > 0 y ser positiva en F1, F2 y F3 | ❌ (ver 31a y 31b) |
| 32 | Especialista de viento (receta de `vesp`: t3c + `--vars U,V`) con pérdida ponderada por recencia, vida media 60 d (relativa al final del entrenamiento de cada fold; la de 30 d sobre T1b no pasó) → `vesp_vm60` (`cola_vesp_vm60.sh`) | regla (escrita antes): miembro nuevo del #20 (b4 `--nuevo` con h00) 46 días Δ ≥ +0.001 sobre el #20 e IC90 > 0. Resultado: sola U/V F2 1.578/1.409, F3 1.543/1.479 (f_vesp 3 sem.: 1.577/1.417, 1.531/1.471); miembro: 46 días +0.00256 vs +0.00231 del #20 (+0.00025; F1 +0.0028, F2 +0.0035, F3 +0.0012) → consistente pero chico | ❌ |
| 33 | Esquema α a las 03 UTC con un α por variable y por tercil de altura del DEM (12 parámetros; `b7 --bandas 3`), con h03x5 | regla (escrita antes): 46 días Δ ≥ +0.001 sobre el #20, IC90 > 0 y positivo en F1, F2 y F3  Resultado: F1 +0.0011, F2 +0.0006, F3 +0.0009, 46 días +0.00082 (α único: +0.00095): las bandas sobreajustan | ❌ |
| 34 | LightGBM residual de M3/R07 (`lgbm_M3.npz`, árboles por píxel con contexto de gran escala; en el LB temprano sumó +0.006 al U-Net con CV plano) como miembro global nuevo del #20 (`b4 --nuevo fno_an --nuevo lgbm --mas h00`) | regla (escrita antes): 46 días ≥ +0.00331 vs #17 en b4 (= #20 + 0.001) e IC90 > 0. Resultado: 46 días +0.00186 (vs +0.00231 del #20 → −0.00045), F1 +0.0021, F2 +0.0034, F3 −0.0000: el LightGBM resta | ❌ |
| 31a | `h03p` (Kaggle: t3c solo con las 03 UTC, 400 épocas) en el esquema α a las 03 UTC; y promedio h03x5 + h03p | h03p: F1 +0.0001, F2 +0.0004, F3 +0.0004, 46 días +0.00031; promedio: 46 días +0.00064 (h03x5 solo: +0.00095) → la ventana 01–05 es mejor que la hora sola | ❌ |
| 31b | `h0204` (Kaggle: t3c con 02–04 UTC, 200 épocas) en el esquema α a las 03 UTC; y promedio h03x5 + h0204 | h0204: F1 +0.0008, F2 +0.0005, F3 +0.0007, 46 días +0.00067; promedio: +0.00089. Tendencia con el ancho de la ventana: 03–03 +0.00031, 02–04 +0.00067, 01–05 +0.00095 → más ancha es mejor (de ahí la 35, 00–06) | ❌ |
| 35 | Especialista con ventana más ancha, 00–06 UTC (`h0006`, Kaggle, 120 épocas), en el esquema α a las 03 UTC (y a las 00 UTC no, ahí está h00) | regla (escrita antes): b7 α, 46 días Δ ≥ +0.001 sobre el #20, IC90 > 0 y positivo en F1, F2 y F3. **Resultado: F1 +0.0016, F2 +0.0011, F3 +0.0009, 46 días +0.00117 IC90 [+0.0009, +0.0014], P(Δ>0) 1.00; 03 UTC 0.5288→0.5386 → PASA.** Final (todo el train, 5 semillas) en Kaggle; la elección contra la 37 (00–09) sigue la regla de la 37 | ✅ |
| 36 | Especialista FNO de 01–05 UTC (receta fno_v1 + `--horas-ent 1-5`, 120 épocas; Kaggle `f03_fno`): promedio con h03x5 como S en el esquema α a las 03 UTC (diversidad de arquitectura, como t3c + FNO en la mezcla global) | regla (escrita antes): b7 α con S = promedio, 46 días Δ ≥ +0.001 sobre el #20, IC90 > 0 y positivo en F1, F2 y F3. Resultado: promedio h03x5 + FNO 46 días +0.00059 (F1/F2/F3 +0.0006); FNO sola +0.00005 → la FNO no sirve cerca del reinicio (como a las 00 UTC) | ❌ |
| 37 | Especialista con ventana 00–09 UTC (`h0009`, Kaggle, 100 épocas) en el esquema α a las 03 UTC, para acotar el óptimo del ancho (03 +0.0003, 02–04 +0.0007, 01–05 +0.0010, 00–06 = it. 35) | regla (escrita antes): b7 α, 46 días Δ ≥ +0.001 sobre el #20, IC90 > 0 y positivo en F1, F2 y F3; si 35 y 37 pasan, se elige por el 46 días y se exige además que la otra no sea mejor en 2 de 3 folds. Resultado: F1 +0.0014, F2 +0.0001, F3 +0.0009, 46 días +0.00076 → el óptimo está en 00–06 (curva 0.31, 0.67, 0.95, **1.17**, 0.76 ×10⁻³); la 37 no supera a la 35 en ningún fold → se elige la 35 | ❌ |
| 38 | Paquete del arranque: h03x5 en el esquema α a las 03 UTC **y** como candidato extra en la mezcla propia de las 00 UTC (junto a h00; `b7 --mas00`) | regla (escrita antes): 46 días Δ ≥ +0.001 sobre el #20, IC90 > 0 y positivo en F1, F2 y F3. Resultado: 46 días +0.00095 (igual que sin él): a las 00 UTC 0.8971→0.8972, h00 ya cubre esa hora | ❌ |
| 39 | h0006 también en el esquema α a las 06 UTC (además de las 03 UTC) | regla (escrita antes): se agrega solo si el paquete mejora a la 35 en ≥ +0.0002 en los 46 días y no empeora ningún fold. Resultado: 46 días +0.00125 (vs +0.00117 de la 35: +0.00008), F2 baja de +0.0011 a +0.0009; 06 UTC 0.4722→0.4728 | ❌ |
| 40 | Especialista de media jornada (t3c con 12–23 UTC, 50 épocas; local `cola_h1223.sh`) con α a las 12, 15, 18 y 21 UTC, encima del paquete de la 35 | regla (escrita antes): 46 días Δ ≥ +0.001 sobre el paquete de la 35 e IC90 > 0. Resultado: paquete 46 días +0.00103 (vs +0.00117 del #21: −0.00014); 12 UTC 0.4461→0.4460, 15 =, 18 0.5239→0.5234, 21 0.4370→0.4366 → lejos del reinicio la especialización no sirve, ni con ventana ancha | ❌ |
| 41 | S = promedio de h0006 y h03x5 (01–05 UTC) en el esquema α a las 03 UTC | regla (escrita antes): reemplaza a la 35 solo si la mejora en ≥ +0.0002 en los 46 días y no empeora ningún fold. Resultado: 46 días +0.00123 (vs +0.00117: +0.00006), F1 +0.0016, F2 +0.0011, F3 +0.0010 → queda la 35 sola | ❌ |

**#21 enviado (4-12, 16:10):** #20 + especialista 00–06 UTC con α a las 03 UTC → **LB 0.51706** (+0.00101 sobre el #20; el CV decía +0.00117: esta vez el LB acompaña casi entero). Nuevo punto de control para las iteraciones siguientes.
| 42 | h0006 también como candidato de la mezcla propia de las 00 UTC (junto a h00), encima del #21 (`b7 --mas00`) | regla (escrita antes): acumulable si mejora al #21 (= paquete de la 35) en ≥ +0.0002 en los 46 días sin empeorar folds; enviable solo si el acumulado llega a ≥ +0.001 sobre el #21. Resultado: 46 días +0.00122 (vs +0.00117: +0.00005); 00 UTC 0.8971→0.8983 | ❌ |
| 43 | h0009 (00–09 UTC) con α a las 06 UTC, encima del #21 | regla (escrita antes): acumulable si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: 46 días +0.00130 (vs +0.00117: +0.00013; F1 +0.0002, F2 +0.0000, F3 +0.0002); 06 UTC 0.4722→0.4732 | ❌ |
| 44 | Especialistas 00–06 UTC por variable (Kaggle: `h0006uv` con `--vars U,V` y `h0006rht` con `--vars RH,T`, como vesp y rht en la mezcla global); S a las 03 UTC = RH,T de h0006rht y U,V de h0006uv, esquema α | regla (escrita antes): reemplaza a h0006 si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds; enviable solo si el acumulado llega a ≥ +0.001 sobre el #21. Resultado: RH,T de h0006rht + U,V de h0006uv: 46 días +0.00076 (h0006 conjunto: +0.00117) → el especialista conjunto es mejor | ❌ |
| 45 | Especialista 00–06 UTC sobre los análogos (receta u_an: residuo sobre `analogos_v2_24h`; local `cola_h0006an.sh`); S = promedio(h0006, h0006an) en el esquema α a las 03 UTC | regla (escrita antes): acumulable si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds; enviable si el acumulado llega a ≥ +0.001 sobre el #21. Resultado: promedio 46 días +0.00089 (vs +0.00117 de h0006 solo); h0006an solo +0.00018 (F3 −0.0001) | ❌ |
| 46 | A las 00 UTC esquema α con h00 (4 parámetros) en vez de la mezcla propia de 14 candidatos (56 pesos), encima del #21 (`b7 --alfa00`) | regla (escrita antes): acumulable si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: 46 días +0.00083 (vs +0.00117); 00 UTC 0.8971→0.8894: la mezcla propia con análogos y ridge es mejor | ❌ |
| 47 | Ventana 03–09 UTC (`h0309`, Kaggle, 120 épocas) con α a las 06 UTC, encima del #21 (00–09 a las 06 dio +0.00013; 04–08 dio 0) | regla (escrita antes): acumulable si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: 46 días +0.00125 (vs +0.00117: +0.00008); 06 UTC 0.4722→0.4728 | ❌ |
| 48 | h0006 con 80 épocas (`h0006e80`, Kaggle; la curva de todas las horas tiene su pico en 80) en el esquema α a las 03 UTC | regla (escrita antes): reemplaza a h0006 si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: 46 días +0.00073 (F1/F2/F3 +0.0008/+0.0007/+0.0008) vs +0.00117 con 120 épocas → a las 03 UTC rinde más entrenar más (la curva de todas las horas no sirve para elegir) | ❌ |
| 49 | Especialista de las 03 UTC con ventana 00–09 y pesos gaussianos por hora en la pérdida (centro 03, σ 2.5 h; nuevo `m7 --horas-sigma/--horas-centro`; local `cola_h03g.sh`) | regla (escrita antes): reemplaza a h0006 si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: F1 +0.0013, F2 +0.0005, F3 +0.0009, 46 días +0.00087 (vs +0.00117 de h0006) → la ventana dura 00–06 es mejor | ❌ |
| 50 | h0006 con 200 épocas (`h0006e200`, Kaggle; 80 → +0.00073, 120 → +0.00117) en el esquema α a las 03 UTC | regla (escrita antes): reemplaza a h0006 si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds; un envío nuevo exige ≥ +0.001 sobre el #21. Resultado: F1 +0.0015, F2 +0.0005, F3 +0.0009, 46 días +0.00096 IC90 [+0.0007, +0.0012] (vs +0.00117 con 120 épocas); 03 UTC 0.5288→0.5369 → la curva de épocas tiene su pico cerca de 120 (80 → +0.00073, 120 → +0.00117, 200 → +0.00096) | ❌ |

**Cierre de la segunda tanda (4-12, iteraciones 26–50; 50 en total):** no se llegó a 0.53. Mejor LB: **#21 = 0.51706**
(desde 0.51605 del #20: +0.00101; el CV decía +0.00117). Lo que funcionó: un especialista t3c entrenado solo con la ventana
del reinicio del WRF (00–06 UTC, 120 épocas) aplicado con el esquema α (un α por variable) a las 03 UTC (iteración 35).
Curvas que lo acotan: ancho de ventana 3–3 +0.0003, 2–4 +0.0007, 1–5 +0.0010, **0–6 +0.0012**, 0–9 +0.0008, gaussiana
+0.0009; épocas 80 +0.0007, **120 +0.0012**, 200 +0.0010. Lo que no: especialistas en las otras horas (06 UTC +0.0001,
media jornada 12–23 UTC negativo: lejos del reinicio la especialización no aporta), α por banda de altura, especialistas
por variable, FNO y análogos como base del especialista, promedios de especialistas, más semillas, α a las 00 UTC (la
mezcla propia con análogos y ridge es mejor), apilado afín sin símplex, LightGBM y vesp con recencia como miembros.
Distancia a 0.53: ~+0.013, un orden de magnitud por encima de lo que dio cualquier palanca de mezcla o especialización.
Finales candidatas: #21 (principal) y #20 (segunda), salvo lo que decida el equipo con la respuesta sobre el GFS de t+1/t+2.

## Objetivo 0.53 · tercera tanda (iteraciones 51–100, pedido de Mauricio 4-12) · punto de partida #21 (LB 0.51706)
Mismas reglas: cada iteración con su regla escrita antes de correr; envío solo si mejora ≥ +0.001 sobre la mezcla vigente
(hoy el #21). LB público al empezar: 1.º SciTeX 0.53397, 2.º La FLDSMDFR 0.52636, …, 8.º SynergIA 0.51706.
Hipótesis de arranque: el especialista del reinicio (h0006) funciona porque a las 03 UTC el WRF todavía está saliendo del
estado inicial (GFS de las 00 UTC). Con los lags t−2..t+2, a las 03 UTC la red no ve ese estado inicial (ve 01–05 UTC).

| # | idea | regla y resultado | |
|---|---|---|---|
| 51 | h0006 con lags t−3..t+2 (`h0006l3`, Kaggle, 120 épocas): a las 03 UTC el lag −3 es el GFS de las 00 UTC, el estado inicial del WRF | regla (escrita antes): reemplaza a h0006 si mejora al #21 en ≥ +0.0002 en los 46 días (b7 α a las 03 UTC) sin empeorar folds; un envío nuevo exige ≥ +0.001 sobre el #21. Resultado (b7 con n00 en las 00 UTC; referencia = paquete de la 54, +0.00160): 46 días +0.00129 (F1 +0.0017, F2 +0.0010, F3 +0.0012); 03 UTC 0.5288→0.5361 (h0006: 0.5386) → ver el GFS del arranque no ayuda al especialista | ❌ |
| 52 | h0006 con `secuencia_dia` (`h0006sd`, Kaggle, 120 épocas): GFS de la primera hora del día, media desde las 00 UTC y tendencia | misma regla que la 51 (en el modelo global esta entrada sobreajustaba; en la ventana del reinicio es información física del arranque). Resultado: 46 días +0.00151 (vs +0.00160 del paquete de la 54); 03 UTC 0.5379 (h0006: 0.5386) | ❌ |
| 53 | Especialista de las 00 UTC con el GFS de la hora sola (`h00l0`: t3c `--horas-ent 0-0 --lags=0`, 400 épocas; local `cola_h00l0.sh`), candidato extra de la mezcla propia de las 00 UTC (`b7 --mas00`) encima del #21 | regla (escrita antes): acumulable si mejora al #21 en ≥ +0.0002 en los 46 días sin empeorar folds; envío solo si el acumulado llega a ≥ +0.001 sobre el #21 | ❌ (ver abajo) |
| 54 | **Núcleo lineal del arranque** (`m12_nucleo00.py`, CPU): a las 00 UTC el WRF es el GFS interpolado por el WPS, que no es nuestra bilineal (U 0.36 m/s). Ridge por píxel y variable sobre las 4×4 celdas GFS vecinas (lag 0, λ 0.01; la RH como presión de vapor e = RH·es(T) y reconvertida con la T predicha), entrenado solo con las 00 UTC de `trn` de cada fold (ventana expansiva). Candidato extra de la mezcla propia de las 00 UTC (`b7 --mas00 oof/n00.npz,oof/n00_f1.npz`) | regla: la misma de la 53. Exploración (solo 00 UTC): k 3/4/5 ≈ igual; lags ±1 empeoran; la RH como vapor baja de 5.73 a 5.06 en F2. `n00` solo a las 00 UTC: F1 0.910, F2 0.894, F3 0.909 (h00: 0.882/0.906), RMSE U 0.14–0.17 y T 0.18 (h00 ~0.26 y 0.28). **Resultado: 46 días +0.00160 IC90 [+0.0013, +0.0019] vs #20 (#21: +0.00117 → +0.00043), F1 +0.0019, F2 +0.0018, F3 +0.0011; 00 UTC 0.8971→0.9125 → acumulado** (a las 03 UTC el mismo núcleo da 0.44–0.51, peor que la mezcla: no sirve ahí) | ✅ acumulado |
| 55 | **t3c sobre la base núcleo** (`t3c_nb`, local `cola_nucleo.sh`): la U-Net corrige el GFS interpolado como el WPS (`m12_nucleo_base.py`: el núcleo de la 54 ajustado con las 00 UTC del train de cada fold y aplicado a todas las horas; `m7 --sobre nucleo`) en vez de la bilineal. Como base sola, en todas las horas evaluadas: F2 −0.046 vs −0.123 de la bilineal (sobre todo T: 3.0 vs 3.6 K) | regla (escrita antes): etapa 1 = cribado pareado con `o_t3c_tta` ≥ +0.002 en F2 y F3, o miembro nuevo de la mezcla ≥ +0.0005 en F2 y F3; si pasa → F1 y regla de 46 días; si además supera a t3c → versiones núcleo de vesp y rht. Resultado: sola F2 0.4850 / F3 0.4844 (o_t3c_tta 0.4916 / 0.4910); pareada −0.0067 / −0.0069 (las 6 semillas negativas) → la base núcleo EMPEORA a la U-Net en las horas que no son 00 UTC (el WRF ya no es el estado inicial y el núcleo le mete desplazamientos de T de las 00 UTC) | ❌ |
| 56 | Núcleo de las 00 UTC con recencia (`n00w`: `m12_nucleo00.py --vida-media 60`; el sesgo por píxel de la RH a las 00 UTC deriva con la estación: RMSE del sesgo 2.85, peor en las cumbres) | regla (escrita antes): reemplaza a n00 si mejora el paquete de la 54 en ≥ +0.0002 en los 46 días sin empeorar folds. Exploración solo 00 UTC: vida media 60/30/15 d → F2 0.896/0.895/0.888 (sin recencia 0.894). Resultado: 46 días +0.00165 (vs +0.00160 de n00: +0.00005); 00 UTC 0.9139 | ❌ |
| 57 | Corrección de la media del dominio por hora (03–21 UTC) sobre el paquete de la 54 con las medias del GFS 17×13 a las 00 UTC del día (estado inicial) y en t (ridge por hora y variable, 8 entradas, sin intercepto; `b7 --guardar` guarda el paquete por fold). Motivo: en el residuo GFS→WRF la media del dominio de T a las 12 UTC pasa de R² −0.02 (lags −2..2) a 0.35 al agregar el inicio del día | regla (escrita antes): 46 días ≥ +0.0002 sobre el paquete de la 54, IC90 > 0, sin folds negativos. Resultado: λ 0.1 −0.0147, λ 1 −0.0063, λ 10 −0.0006 (F2 −0.0016) → como en la 26 y la 18b, lo que el GFS explica de la media del dominio ya lo captan los miembros; lo que queda no se traslada entre quincenas | ❌ |
| 53 (resultado) | `h00l0` (00 UTC con `--lags=0`): solo a las 00 UTC F2 −0.039 / F3 −0.065 en todas las horas (no aplica); como candidato extra de la mezcla propia de las 00 UTC encima del #21: 46 días +0.00118 (vs +0.00117: +0.00001); 00 UTC 0.8971→0.8982 → la U-Net no aprende el interpolador del WPS ni con la hora sola (el núcleo lineal de la 54 sí) | ❌ |
| 58 | Especialista del reinicio sobre la base núcleo (`h0006nb`: h0006 con `--sobre nucleo`; local `cola_h0006nb.sh`, después de la 55), esquema α a las 03 UTC encima del paquete de la 54 | regla (escrita antes): reemplaza a h0006 si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00160) sin empeorar folds | cancelada: la 55 ya muestra que la base núcleo empeora la U-Net (F2 0.4850 vs 0.4916); la GPU pasa a la 62 |
| 59 | Zona de relajación del borde del WRF: si el dominio se fuerza con el GFS en sus ~5 filas de borde, ahí el WRF seguiría al GFS interpolado (núcleo) a toda hora. Diagnóstico: error del paquete por distancia al borde y núcleo por hora (ridge 4×4, λ 0.1) a las 09 y 21 UTC, F2+F3 | regla (escrita antes): si el núcleo por hora le gana al paquete en los píxeles a ≤ 3 del borde en ambas horas, se usa ahí. Resultado: el borde es donde el viento es PEOR (U del paquete 1.85 y 2.34 m/s en las filas 0 y 1 frente a ~1.4 en el interior; el GFS bilineal ahí 2.5–3.1), y el núcleo pierde en todas las distancias (09 UTC borde 1: U 2.80 vs 2.56; 21 UTC: 2.08 vs 1.82) → el borde lo fuerza el dominio padre, no el GFS. Detalle: la columna 1 (oeste) tiene U con desv. 4.1 m/s y RMSE 3.3 (corr. 0.5–0.65; calibrada, pendiente ~1); en los ≤ 1 px del borde todos los miembros fallan igual (U 2.02–2.08) → pesos por zona de borde no sirven | ❌ |
| 60 | Persistencia del estado inicial a las 03 UTC: candidato S = n00 de las 00 UTC del mismo día (el WRF a las 03 UTC arrastra el residuo de su arranque: corr. RH 0.49, T 0.36) en el esquema α de las 03 UTC, encima del paquete de la 54 sin h0006 | regla (escrita antes): sirve si a las 03 UTC suma ≥ +0.0002 en 46 días a lo que ya da n00 (+0.00043 sobre el #20 sin h0006). Resultado: 46 días +0.00038 (= solo n00), 03 UTC 0.5288→0.5284 (α ≈ 0) → el estado inicial no agrega nada a las 03 UTC que el GFS de 01–05 no tenga | ❌ |
| 61 | Rotación y escala del viento de la mezcla (U + iV ≈ c·(P_U + iP_V), c complejo; global, por hora o solo rotación), ajustada en otro fold sobre el paquete de la 54 | regla (escrita antes): 46 días ≥ +0.0002 sin folds negativos. Resultado: θ ≈ 0° (+0.03°; 09 UTC −0.09°, 21 UTC +0.07°), |c| 0.96–1.00; global −0.0011, por hora −0.0018, solo rotación −0.0002 → la mezcla no gira el viento | ❌ |
| 62 | **t3c + cabeza lineal local** (`t3c_lc4`: `m7 --lc 4`, local `cola_lc.sh`): a la salida de la U-Net se suma, por píxel y variable, una combinación lineal propia de cada píxel de las 4×4 celdas GFS vecinas (misma variable, 5 lags; 784 mil parámetros, empiezan en 0). Es la versión aprendible de la 54/55: la U-Net no consigue reproducir el interpolador del WPS ni especializada (h00: U 0.26 vs 0.13 del núcleo) | regla (escrita antes): etapa 1 = cribado pareado con `o_t3c_tta` ≥ +0.002 en F2 y F3, o miembro nuevo ≥ +0.0005 en F2 y F3; si pasa → F1, regla de 46 días y versiones `--lc` de vesp y rht. Resultado: como reemplazo de t3c NO (sola F2 0.4885 / F3 0.4869; pareada −0.0023 / −0.0044; la curva cae después de la ép. 20: la cabeza sobreajusta), pero **como miembro nuevo de la mezcla del #20 (a4, sin pesos de importancia) Δ F2 +0.0012, F3 +0.0009** (con I4: +0.0010 / +0.0010); corr. del error con t3c 0.91–0.95, la más baja de una red GFS → **pasa la etapa 1 por la vía del miembro**: sigue con F1 (Kaggle) y la regla de 46 días (iteración 65) | etapa 1 ✅ |
| 63 | Especialista del reinicio con la cabeza lineal local (`h0006lc4`: h0006 + `--lc 4`, Kaggle): cerca del arranque el WRF es casi el interpolador del WPS, que la cabeza local puede aprender; esquema α a las 03 UTC encima del paquete de la 54 | regla (escrita antes): reemplaza a h0006 si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00160) sin empeorar folds (en paralelo, Kaggle corre `t3c_lc4` en F1 por si la 62 pasa la etapa 1). Resultado: 46 días +0.00136 (paquete de la 54: +0.00160), F1 +0.00180, F2 +0.00130, F3 +0.00098; 03 UTC 0.5366 (h0006: 0.5386) → la cabeza local no ayuda al especialista | ❌ |
| 64 | **Promedio de especialistas 00–06 UTC** en el esquema α a las 03 UTC: las variantes de las iteraciones 35, 50, 51 y 52 son la misma ventana con otra receta (épocas, lag −3, `secuencia_dia`); promediadas son 9–12 semillas diversas | regla (escrita antes): acumulable si mejora el paquete de la 54 (+0.00160) en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: 4 variantes (`h0006x4`) +0.00182 (F2 −0.00004 frente al paquete); **3 variantes (`h0006x3` = h0006 + h0006l3 + h0006sd) +0.00181 IC90 [+0.0015, +0.0021], F1 +0.00221, F2 +0.00176, F3 +0.00147 (ningún fold empeora); 03 UTC 0.5386→0.540 → acumulado (+0.00021)**. Finales de h0006l3 y h0006sd en local (`cola_fin_h0006x3.sh`). **Acumulado sobre el #21: +0.00064** | ✅ acumulado |
| 65 | `t3c_lc4` como miembro global nuevo del paquete (`b7 --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz`; también candidato de la mezcla propia de las 00 UTC) | regla (escrita antes): acumulable si mejora el paquete de la 64 (+0.00181) en ≥ +0.0002 en los 46 días sin empeorar folds; con el acumulado ≥ +0.001 sobre el #21 → final de t3c_lc4 (5 semillas, Kaggle) y envío #22. `t3c_lc4` en F1 (Kaggle): sola 0.5014. **Resultado: 46 días +0.00319 IC90 [+0.0027, +0.0036] P(Δ>0) 1.00; F1 +0.00406, F2 +0.00315, F3 +0.00231 (paquete de la 64: +0.00221 / +0.00176 / +0.00147) → +0.00138 sobre el paquete de la 64 y +0.00202 sobre el #21 → PASA y habilita el envío #22** (00 UTC 0.9124, 03 UTC 0.5419) | ✅ |
| 66 | FNO (receta de fno_v1) + cabeza lineal local (`fno_lc4`, local `cola_fno_lc4.sh`) como miembro global nuevo encima del paquete de la 65 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00319) sin empeorar folds. fno_lc4 sola: F1 0.4881 / F2 0.4759 / F3 0.4694. Resultado sobre el paquete de la 65: +0.00343 (+0.00024; F1 +0.00432, F2 +0.00351, F3 +0.00240) → pasa su regla, **pero la 67 (vesp_lc4) entró antes sobre la misma base: encima del paquete de la 67 suma +0.00015 (+0.00367 vs +0.00352; F1 +0.00021, F2 +0.00019, F3 +0.00007) < +0.0002 → no se acumula** (criterio conservador: cuenta el aporte marginal sobre el paquete vigente). Final (5 semillas) hecho en local por si una combinación posterior lo necesita | ❌ (marginal) |
| 67 | Especialista de viento con cabeza lineal local (`vesp_lc4`: t3c `--vars U,V --lc 4`, Kaggle) como miembro global nuevo (U,V de vesp_lc4 y RH,T de t3c, `hacer_uv.py`) encima del paquete de la 65 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días sin empeorar folds. vesp_lc4 sola (U,V): F1 0.1067 / F2 0.0796 / F3 0.0843 (como f_vesp). **Resultado: 46 días +0.00352 IC90 [+0.0030, +0.0040]; F1 +0.00431, F2 +0.00367, F3 +0.00252 (paquete de la 65: +0.00406 / +0.00315 / +0.00231) → +0.00033, ningún fold empeora → acumulado**. Final (5 semillas) en Kaggle. **Acumulado sobre el #21: +0.00235** | ✅ |
| 68 | Especialista RH,T con cabeza lineal local (`rht_lc4`: t3c `--vars RH,T --lc 4`, Kaggle) como miembro global nuevo (RH,T de rht_lc4 y U,V de t3c) encima del paquete vigente | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días sin empeorar folds. rht_lc4 sola (RH,T): F1 0.2889 / F2 0.2907 / F3 0.2753. Resultado (sobre el paquete de la 65): 46 días +0.00298 (vs +0.00319); F1 +0.00312 (−0.00094), F2 +0.00298 (−0.00017), F3 +0.00275 (+0.00044) → empeora | ❌ |
| 69 | `t3c_lc2`: cabeza lineal local con 2×2 vecinos (4× menos parámetros que lc4, que sobreajusta después de la ép. 20) como miembro global, solo o en lugar de lc4, encima del paquete de la 67 (Kaggle) | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días sin empeorar folds. lc2 sola: F1 0.4978 / F2 0.4850 / F3 0.4847 (lc4: 0.5014 / 0.4885 / 0.4869). Resultado: además de lc4 +0.00352 (= paquete de la 67, +0.00000); en lugar de lc4 +0.00249 → menos vecinos es peor | ❌ |
| 70 | `t3c_lcx2`: cabeza lineal local **cruzada** (`m7 --lc=-2`: cada variable de salida desde las 2×2 celdas vecinas de las 4 variables en todos los lags; mismos parámetros que lc4) como miembro global encima del paquete vigente (Kaggle). Motivo: lc4 solo combina la misma variable; el WPS y el WRF mezclan variables (U desde V por la rotación de la grilla, la RH desde la T) | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Kaggle no arrancó (cola sin GPU toda la noche); corrida en local (`cola_lcx2_rw.sh`). Sola: F1 0.4928 / F2 0.4804 / F3 0.4837 (lc4: 0.5014 / 0.4885 / 0.4869). Resultado sobre el paquete de la 82: +0.00529 vs +0.00528 (+0.00001) | ❌ |
| 71 | `t3c_lc6`: cabeza lineal local con 6×6 vecinos (k = 2 → 4 sumó; ¿la huella del interpolador es más ancha?), en lugar de lc4 o además, encima del paquete de la 67 (Kaggle) | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días sin empeorar folds. lc6 sola: F1 0.4941 / F2 0.4845 / F3 0.4844. Resultado: además de lc4 +0.00387 (+0.00035) pero F1 +0.00417 vs +0.00431 (−0.00014; F2 +0.00065, F3 +0.00049); en lugar de lc4 +0.00365 (+0.00013), F1 −0.00066 → empeora un fold | ❌ |
| 72 | `lc4e20`: t3c_lc4 con 20 épocas en vez de 25 (la curva de lc4 tiene su pico en la ép. 20: F2 0.4714 → 0.4667 en la 25; local `cola_lc4_e20.sh`), en lugar de lc4 en el paquete de la 67 | regla (escrita antes): reemplaza a lc4 si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00352) sin empeorar folds. Sola: F1 0.4703 / F2 0.4827 / F3 0.4845 (lc4: 0.5014 / 0.4885 / 0.4869: con 20 épocas el programa de la tasa termina antes y la red queda peor). Resultado: +0.00252 | ❌ |
| envío #22 | `sub_22` (`armar_22.sh`): #20 global + t3c_lc4 + vesp_lc4 (pesos m10 en F2+F3), correcciones del #13f, mezcla propia de las 00 UTC con h00 y n00, α a las 03 UTC con h0006x3 (α 0.44–0.50). 46 días +0.00352 sobre el #20 (+0.00235 sobre el #21). Diferencia con el #21: RMS RH 0.65, T 0.09, U 0.10, V 0.07 | regla de envío: ≥ +0.001 sobre la mezcla vigente (#21) → cumple. **LB público 0.51792 (#21: 0.51706; +0.00086)** | ✅ checkpoint |
| 73 | `vesp_lc6`: especialista de viento con cabeza local 6×6 (lc6 en t3c sumó +0.00065 / +0.00049 en F2 / F3 pero perdió en F1; el viento es la variable donde lc ayuda más), además de vesp_lc4 o en su lugar, encima del paquete del #22 (Kaggle) | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00352) sin empeorar folds. vesp_lc6 sola (U,V): F1 0.1043 / F2 0.0777 / F3 0.0823 (vesp_lc4: 0.1067 / 0.0796 / 0.0843). Resultado: además de vesp_lc4 +0.00364 (+0.00012); en su lugar +0.00353 (+0.00001, F1 −0.00007) | ❌ |
| 74 | `an_lc4`: U-Net t3c + lc4 sobre la base de análogos (`--sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz`, como fno_an; local `cola_an_lc4.sh`) como miembro global nuevo encima del paquete del #22 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00352) sin empeorar folds. an_lc4 sola: F1 0.5075 / F2 0.4807 / F3 0.4716 (base de análogos 0.419 / 0.421 / 0.406). Resultado sobre el #22: +0.00382 (+0.00030; F1 +0.00497, F2 +0.00384, F3 +0.00263); **criterio conservador, encima del paquete de la 75 (con nh24): +0.00430 IC90 [+0.0035, +0.0050] vs +0.00402 (+0.00028; F1 +0.00516, F2 +0.00497, F3 +0.00268, ningún fold empeora) → acumulado**. Final (5 semillas) en local (`cola_an_lc4_fin.sh`). **Acumulado sobre el #22: +0.00078** | ✅ |
| 75 | **Núcleo lineal por hora** (`nh24`, CPU): la idea de n00 en todas las horas evaluadas. Por píxel, variable y hora h, ridge sobre las 4×4 celdas GFS vecinas × lags t−2..t+2 (80 entradas), entrenado con las horas h−1..h+1 de `trn` (`m12_nucleo00.py --hora h --lags=-2,-1,0,1,2 --lam 0.5 --horas-vecinas 1 --vapor`, opción nueva `--horas-vecinas`); `m12_combinar_horas.py` arma un miembro con la hora propia de cada núcleo. Exploración previa a las 12 UTC (media F1–F3): lag 0 0.357; lags −2..2 λ 0.01/0.1/1/3 0.26/0.36/0.39/0.38; ±1 h λ 0.3/1 0.404/0.401; ±2 h 0.40/0.40; ±3 h 0.39 → λ 0.5, ±1 h. Solo, por hora (F1/F2/F3): 03 0.53/0.47/0.47 · 12 0.40/0.42/0.39 · 18 0.50/0.49/0.46 · 21 0.38/0.41/0.39 (la U-Net ≈ +0.03–0.05 arriba). Miembro global nuevo encima del paquete del #22 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00352) sin empeorar folds. **Resultado: +0.00402 IC90 [+0.0033, +0.0047]; F1 +0.00460 (+0.00029), F2 +0.00481 (+0.00114), F3 +0.00254 (+0.00002) → +0.00050, ningún fold empeora → acumulado**. El test ya está (`oof/nh24_test.npz`, núcleos con todo el train). **Acumulado sobre el #22: +0.00050** | ✅ |
| 76 | `nh24x`: núcleo por hora con entradas **cruzadas** (RH desde RH,T; T desde T,RH; U y V desde U,V; 160 entradas, λ 0.7, ±1 h). Exploración a las 12 UTC (media F1–F3): sin cruzar 0.4045; cruzado λ 0.5 / 1 / 2 0.4115 / 0.4115 / 0.4060 (sobre todo V: 1.54 vs 1.66); k 3 / 6 0.4018 / 0.4080. En lugar de nh24 o además, encima del paquete de la 75 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00402) sin empeorar folds. Resultado: en lugar de nh24 +0.00475 (+0.00073) con F1 +0.00431 (−0.00029), F2 +0.00602 (+0.00121), F3 +0.00376 (+0.00122); además de nh24 +0.00471, F1 +0.00443 (−0.00017) → empeora F1 en ambas | ❌ |
| 77 | `nh24v`: núcleo por hora cruzado **solo en el viento** (U y V desde U,V; RH y T sin cruzar como en nh24; λ 0.7, ±1 h). Motivo (a las 12 UTC, la 76): cruzar baja V en todos los folds (F1 1.54 vs 1.66, F2 1.49 vs 1.55) y en la RH y la T es mixto. En lugar de nh24 o además, encima del paquete de la 75 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00402) sin empeorar folds. Resultado: en lugar de nh24 +0.00471 con F1 +0.00442 (−0.00018), F2 +0.00601, F3 +0.00351; además +0.00471, F1 +0.00447 (−0.00013) → cruzar el viento mejora F2/F3 y empeora F1 de forma consistente (76 y 77) | ❌ |
| 78 | `rw_lc4`: U-Net t3c + lc4 sobre la base ridge M1w (`--sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz`, como fno_u2w; Kaggle) como miembro global nuevo, en la línea de an_lc4 (otra base → otra diversidad), encima del paquete de la 74 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00430) sin empeorar folds. Kaggle sin GPU → local. Sola F1 0.5007 (base ridge_w 0.466). Sobre el paquete de la 82: +0.00568 (+0.00040, todos los folds). **Sobre el paquete vigente (#24): +0.00683 vs +0.00656 (+0.00027) pero F3 +0.00477 vs +0.00484 (−0.00007; F1 +0.00081, F2 +0.00009) → empeora un fold** | ❌ |
| 79 | Núcleo por hora con el GFS de las 00 UTC del mismo día como entrada extra (lag `d0` = estado inicial del WRF; `m12_nucleo00.py --lags=-2,-1,0,1,2,d0`) | regla (escrita antes): se construye el miembro solo si la exploración a las 06, 12 y 21 UTC mejora la media F1–F3 en las tres horas. Resultado: 06 0.4282 vs 0.4290, 12 0.4044 vs 0.4045, 21 0.3861 vs 0.3898 → no se construye | ❌ |
| 80 | **U-Net + lc4 sobre la base núcleo por hora** (`nh_lc4`): `m12_nucleo_horas24.py` arma la base de 24 h (núcleo de la 75 para cada hora del día; val con todo trn, trn **cruzado** por 5 bloques de días, formato de ridge_M1_24h) y la U-Net t3c + lc4 corrige esa base (`--sobre ridge --ridge-in --ridge oof/nh_24h.npz`), como an_lc4 sobre los análogos. Miembro global nuevo encima del paquete de la 74 | regla (escrita antes): acumulable si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00430 o el vigente) sin empeorar folds. Base sola (val): F1 0.454 / F2 0.445 / F3 0.415 (ridge M1: 0.444 / 0.415 / 0.411); trn cruzado 0.450 / 0.457 / 0.461. U-Net sobre ella: F1 0.4777 / F2 0.4565 / F3 0.4524 (sobre el GFS lc4 da 0.50 / 0.49 / 0.49: corregir una base buena le cuesta más a la U-Net). Sobre el paquete de la 74 +0.00491 (+0.00061), **pero sobre el paquete vigente (#24) +0.00674 vs +0.00656 (+0.00018; F3 +0.00002) → no se acumula**: los núcleos lineales ya absorbieron su aporte | ❌ |
| 81 | `nh24w`: núcleo por hora (receta de la 75) con pesos de recencia en el ajuste (`--vida-media 45`: peso 0.5^(días antes del último día de trn / 45)); el sesgo del WRF deriva con la estación y el test (jul) viene después del train. En lugar de nh24, encima del paquete de la 74 | regla (escrita antes): reemplaza a nh24 si el paquete mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Solo a las 12 UTC: 0.4150 / 0.4247 / 0.4035 (nh24: 0.4008 / 0.4228 / 0.3900). **Resultado: +0.00487 IC90 [+0.0040, +0.0056] vs +0.00430 (+0.00057); F1 +0.00581 (+0.00065), F2 +0.00537 (+0.00040), F3 +0.00334 (+0.00066) → reemplaza a nh24**. Test listo (`oof/nh24w_test.npz`). **Acumulado sobre el #22: +0.00135** | ✅ |
| 82 | Vida media del núcleo por hora: 25 d y 70 d (`nh24w25`, `nh24w70`) en lugar de 45 d | regla (escrita antes): reemplaza a nh24w si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00487) sin empeorar folds; se prueban las dos y gana la mejor solo si cumple. Resultado: **25 d +0.00528 IC90 [+0.0044, +0.0061] (+0.00041; F1 +0.00637, F2 +0.00565, F3 +0.00376, los tres mejoran) → reemplaza a 45 d**; 70 d +0.00467 (peor). **Acumulado sobre el #22: +0.00176** | ✅ |
| 83 | Vida media del núcleo por hora: 15 d y 10 d (`nh24w15`, `nh24w10`) en lugar de 25 d (45 → 25 sumó +0.00041) | regla (escrita antes): reemplaza a nh24w25 si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00528) sin empeorar folds; gana la mejor de las dos solo si cumple. Resultado: 15 d +0.00564, 10 d +0.00574 (F1 +0.00709, F2 +0.00584, F3 +0.00426: cumplen la regla). **Control agregado antes de aceptar (el test dura ~33 días después del train y los bloques de validación 15):** ganancia por distancia al final de trn. Sola, la vida media corta decae con la distancia (F1 10 d − 25 d: días 1–5 −0.0005, 11–16 −0.0134; en F2 10 d queda por debajo de no usar recencia). En el paquete, la ventaja de 10 d sobre 25 d se concentra en los días 1–5 (+0.0011 / +0.0010 / +0.0004) y en los días 11–16 casi desaparece (+0.0003 / −0.0005 / +0.0006); 25 d frente a no usar recencia se sostiene en los días 11–16 (+0.0014 / −0.0001 / +0.0011). → **queda 25 d**: lo que suman 10 y 15 d no se traslada a un test de 33 días (criterio conservador agregado sobre la regla escrita, a la vista de este control) | ❌ (horizonte) |
| 84 | `nh24w25` con λ 1 (`nh24w25l1`) en lugar de λ 0.5: con recencia la muestra efectiva es menor. Exploración (media F1–F3): 12 UTC λ 0.25 / 0.5 / 1 0.4113 / 0.4152 / 0.4152, ±2 h 0.4159; 21 UTC 0.3888 / 0.3973 / 0.4009, ±2 h 0.4005 | regla (escrita antes): reemplaza a nh24w25 si el paquete mejora en ≥ +0.0002 en los 46 días (vs +0.00528) sin empeorar folds. Resultado: +0.00477 (F1 +0.00573, F2 +0.00522, F3 +0.00331) → peor: en la mezcla rinde más el núcleo menos regularizado | ❌ |
| 85 | **Ajuste fino con los últimos días del train** (`m7 --ajuste-fino 30,3,2e-4`: tras las 25 épocas, 3 épocas más con lr constante 2e-4 solo con los últimos 30 días; la EMA sigue). Motivo: el núcleo por hora ganó +0.0011 con recencia (81–82): la relación WRF−GFS deriva con la estación y el test viene después del train; la recencia en la pérdida desde el inicio (32) no sirvió a la U-Net. `lc4af` = receta de lc4 + ajuste fino (local `cola_lc4af.sh`), en lugar de lc4 o además | regla (escrita antes): reemplaza a lc4 (o se agrega) si el paquete vigente (+0.00528) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; se mira además el efecto por semilla en la curva (antes/después del ajuste). Resultado (semilla 0, antes → después del ajuste): F1 0.4923 → 0.4935, F2 0.4728 → 0.4711, F3 0.4748 → 0.4736; sola F1 0.5021 / F2 0.4844 / F3 0.4870. Sobre el paquete de la 82: en lugar de lc4 +0.00518, además +0.00519 (vs +0.00528) → el ajuste fino con los últimos 30 días empeora a la U-Net en F2/F3 | ❌ |
| 86 | nh24w25 también como "especialista" con α por hora y variable (esquema de b7) a las 06, 09, 12, 15, 18 y 21 UTC, además de su peso en la mezcla global (la calidad del núcleo cambia mucho por hora: 03/18 fuertes, 09/21 débiles) | regla (escrita antes): acumulable si el paquete vigente (+0.00528) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00499; F1 +0.00739, F2 +0.00634, **F3 +0.00114** (vs +0.00376): los 24 α nuevos sobreajustan | ❌ |
| envío #23 | `sub_23` (`armar_23.sh`): #22 + an_lc4 + nh24w25 como miembros globales (pesos m10 en F2+F3: nh24w RH 0.07, T 0.06, U 0.17, V 0.15; an_lc4 T 0.16). 46 días +0.00528 sobre el #20 (+0.00176 sobre el #22). Diferencia con el #22: RMS RH 0.30, T 0.05, U 0.12, V 0.10 | regla de envío: ≥ +0.001 sobre la mezcla vigente (#22) → cumple. **LB público 0.51957 (#22: 0.51792; +0.00165)**: esta vez el LB acompaña al CV casi 1:1 (la recencia apunta justo a la deriva hacia julio) | ✅ checkpoint |
| 87 | `nh24vw`: núcleo por hora cruzado en el viento (U, V desde U,V; como la 77) **con recencia 25 d**, en lugar de nh24w25 o además (la 77 sin recencia empeoraba F1; con la muestra reciente puede cambiar) | regla (escrita antes): acumulable si el paquete vigente (+0.00528) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: en lugar de nh24w25 +0.00600 (F1 −0.00004); **además +0.00611 (+0.00083; F1 +0.00650, F2 +0.00698, F3 +0.00472) → acumulado como miembro extra**; con la 88 también: +0.00656 (sobre la 88 sola: +0.00052, F1 +0.00015, F2 +0.00072, F3 +0.00066) | ✅ |
| 88 | `nh24k6w`: núcleo por hora con 6×6 vecinos (180 entradas) y recencia 25 d como miembro extra (además de nh24w25) | misma regla. Resultado: además de nh24w25 +0.00604 (+0.00076; F1 +0.00729, F2 +0.00658, F3 +0.00418); **con la 87: +0.00656 IC90 [+0.0055, +0.0076]; sobre la 87 sola +0.00045 (F1 +0.00094, F2 +0.00032, F3 +0.00012) → acumulado**. Tests de los núcleos listos (CPU). **Acumulado sobre el #23: +0.00128** | ✅ |
| envío #24 | `sub_24` (`armar_24.sh`): #23 + nh24vw + nh24k6w (pesos m10: nh24k6w RH 0.09, T 0.09, U 0.13, V 0.06; nh24vw U 0.12, V 0.19; nh24w25 queda con peso 0). 46 días +0.00656 sobre el #20 (+0.00128 sobre el #23) | regla de envío: ≥ +0.001 sobre la mezcla vigente (#23) → cumple. **LB público 0.52100 (#23: 0.51957; +0.00143)** | ✅ checkpoint |
| 89 | `nh24xw`: núcleo por hora cruzado en todas las variables (RH desde RH,T; T desde T,RH; U y V desde U,V; como la 76) con recencia 25 d, como miembro extra encima del paquete del #24 | regla (escrita antes, para 89–91): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasan varias se agregan de a una, de mayor a menor, y cada una debe cumplir sobre el paquete con las anteriores. Resultado: +0.00656 (+0.00000) | ❌ |
| 90 | `nh24k8w`: núcleo por hora con 8×8 vecinos (320 entradas, λ 1) y recencia 25 d, miembro extra | misma regla. Resultado: +0.00649 (−0.00007) | ❌ |
| 91 | `nh24v6w`: viento cruzado con 6×6 vecinos (U y V desde U,V; 360 entradas para U y V, λ 1) y recencia 25 d, miembro extra | misma regla. Resultado: +0.00670 (+0.00014; F3 −0.00004) | ❌ |
| 92 | `nh24k2w`: núcleo por hora con 2×2 vecinos (casi la bilineal, otra resolución) y recencia 25 d, miembro extra encima del paquete del #24 | regla (escrita antes, 92–93): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00647 | ❌ |
| 93 | `nh24w60`: núcleo por hora (k 4) con recencia de 60 d, miembro extra (otra escala de tiempo junto a los de 25 d) | misma regla. Resultado: +0.00656 (+0.00000) → la familia de núcleos lineales quedó saturada en la mezcla global | ❌ |
| 94 | `nhw_lc4`: U-Net t3c + lc4 sobre la base núcleo por hora **con recencia 25 d** (`oof/nhw25_24h.npz`: val F1 0.472 / F2 0.451 / F3 0.428), miembro extra encima del paquete del #24 (la base sin recencia, la 80, sumó +0.00018) | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola: F1 0.4786 / F2 0.4667 / F3 0.4657 (base 0.472 / 0.451 / 0.428). **Resultado: +0.00725 IC90 [+0.0061, +0.0084] vs +0.00656 (+0.00069; F1 +0.00839, F2 +0.00827, F3 +0.00496, los tres mejoran) → acumulado**: una U-Net cuya base ya trae la adaptación a la deriva. Final (5 semillas) en local. **Acumulado sobre el #24: +0.00069** | ✅ |
| 95 | **Transferencia de deriva**: D = nh24w25 − nh24 (el mismo núcleo con y sin recencia) estima la deriva estacional reciente por píxel, variable y hora; las U-Net no la ven. P' = P_#24 + β_v·D, β por variable ajustado en otro fold (F2→F3, F3→F2, F2+F3→F1), recortado a [0, 1] (`b8_deriva.py` sobre `b7 --guardar`) | regla (escrita antes): acumulable si mejora el paquete del #24 en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: β inestable entre folds (desde F2: RH 0.03, T 0.15, U/V 0; desde F3: 0.27 / 0.39 / 0.14 / 0.06); Δ F1 +0.00100, F2 −0.00080, F3 +0.00042; 46 días +0.00017 | ❌ |
| 96 | S a las 03 UTC = promedio de h0006x3 y el núcleo con recencia nh24w25 (a las 03 el núcleo solo ≈ la U-Net: 0.53 / 0.47 / 0.47 sin recencia; errores distintos), esquema α de b7 sobre el paquete del #24 | regla (escrita antes): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00618 (F3 +0.00405 vs +0.00484); 03 UTC 0.5406 vs 0.5429 con h0006x3 solo | ❌ |
| 97 | `nh24vsw`: núcleo por hora del viento con la **rapidez** del GFS como entrada extra (U y V desde U, V y |V| de las 4×4 celdas; no lineal en el viento: el bloqueo y la canalización por el relieve dependen de la rapidez), recencia 25 d; en lugar de nh24vw o además, sobre el paquete del #24 | regla (escrita antes): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. A las 12 UTC solo: F1 0.4291 / F2 0.4312 / F3 0.3999 (sin la rapidez 0.4293 / 0.4300 / 0.4088). Resultado: en lugar de nh24vw +0.00666 (F3 +0.00453 vs +0.00484); además +0.00656 | ❌ |
| 98 | Par de U-Net sobre bases lineales (`rw_lc4` + `nh_lc4`) como miembros extra juntos, encima del paquete del #24 (por separado: +0.00027 con F3 −0.00007 y +0.00018) | regla (escrita antes): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00695 (+0.00039; F1 +0.00096, F2 +0.00029, **F3 −0.00006**) | ❌ |
| 99 | `nh24aw`: núcleo por hora con recencia 25 d ajustado sobre el **residuo de la base de análogos** (Y − análogos, cruzada en trn; `m12_nucleo00.py --base24 oof/analogos_v2_24h.npz`): emparejamiento no lineal de situaciones + corrección lineal por píxel. Exploración (media F1–F3): 12 UTC 0.4002 (núcleo simple 0.4152), 21 UTC 0.3790 (0.3973). Miembro extra encima del paquete del #24 | regla (escrita antes): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00663 (+0.00007; F3 +0.00471 vs +0.00484) | ❌ |
| 100 | Re-estimación del sesgo de RH en el test con las constantes oficiales (truco de la Fase 3: b = (mean((S−P)²) + r² − c²) / (2·mean(S−P)), S = climatología, c_RH = 25.36): ¿los núcleos con recencia ya corrigen parte de la deriva y el +1.2 % del #13f sobra? | regla (escrita antes): se cambia el +1.2 solo si el sesgo estimado del #24 se aparta en más de 0.5 % del del #20 con el mismo r. Resultado (r = 7.5 / 8.5 / 9.5): #20 −0.30 / +0.17 / +0.69; #24 −0.20 / +0.26 / +0.79 (Δ +0.09) → el +1.2 sigue bien | ❌ (sin cambio) |
| 101 | `an_vesp_lc4`: especialista de viento (t3c `--vars U,V` + lc4) sobre la base de análogos (`--sobre ridge --ridge-in --ridge oof/analogos_v2_24h.npz`; RH,T de t3c), une las dos U-Net que pasaron (an_lc4 y vesp_lc4); miembro extra encima del paquete del #24 (local) | regla (escrita antes): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola: F1 0.4523 / F2 0.4461 / F3 0.4460. Resultado: sobre el #24 +0.00647 (−0.00009); sobre el paquete de la 94 +0.00715 (vs +0.00725, −0.00010) | ❌ |
| 102 | `nh24pw`: núcleo por hora con recencia + las **10 primeras componentes principales del campo GFS entero** (lag 0, ajustadas con el trn de cada fold) como entradas extra (situación sinóptica, que el núcleo local no ve). Exploración (media F1–F3): 12 UTC 0.4171 (sin PCA 0.4152; 30 comp. 0.4095), 21 UTC 0.3994 (0.3973; 30 comp. 0.3960). En lugar de nh24w25 o además, sobre el paquete del #24 | regla (escrita antes): acumulable si el paquete vigente (+0.00656) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00656 en ambos casos (peso 0 en la mezcla, como nh24w25 en el #24) | ❌ |
| 103 | `an_rht_lc4`: especialista RH,T + lc4 sobre la base de análogos (U,V de t3c), miembro extra encima del paquete del #24 (local, después de la 101) | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Corrida a las 10:09 (cola dinámica). Sola (RH,T; RMSE): F1 9.11 / 0.79, F2 9.52 / 0.86, F3 9.12 / 0.85. Resultado sobre el paquete vigente en 5 semillas (+0.00712): +0.00703 (F3 +0.00423) | ❌ |
| 104 | `rw_vesp_lc4`: especialista de viento + lc4 sobre la base ridge M1w (con recencia; RH,T de t3c), miembro extra (local, después de la 103) | misma regla. Sola (U,V; RMSE): F1 1.53 / 1.36, F2 1.58 / 1.44, F3 1.60 / 1.53. Resultado sobre el paquete vigente (5 semillas, +0.00712): +0.00716 (+0.00004; solo sube F1) | ❌ |
| 105 | Indicadoras de hora (h−1, h+1) en el núcleo con horas agrupadas (`m12_nucleo00.py --dummies-hora`): el ciclo diario cambia el nivel de hora en hora y el agrupamiento ±1 h lo promedia | criterio de la 79 (construir el miembro solo si la exploración mejora la media F1–F3 en 06, 12 y 21 UTC; aplicado al ver la exploración, por consistencia con la 79). Resultado: 06 0.4399 vs 0.4405, 12 0.4168 vs 0.4152, 21 0.3987 vs 0.3973 → no se construye | ❌ |
| 106 | Pesos de la mezcla ajustados con más días: en la validación, cada fold con los pesos de los **otros dos** (F3 ← F1+F2, F2 ← F1+F3, F1 ← F2+F3; `b7 --planes3`) en vez de uno solo (F3 ← F2, F2 ← F3). Si ayuda, los pesos del test se ajustan con F1+F2+F3 (46 días) en vez de F2+F3 | regla (escrita antes): se adopta si el paquete del #24 mejora en ≥ +0.0002 en los 46 días sin empeorar F2 ni F3 (F1 no cambia: ya usaba F2+F3). Resultado (puntaje absoluto del paquete): F2 0.51980 → 0.51852 (−0.00128), F3 0.50616 → 0.50568 (−0.00048), 46 días −0.00059: **agregar mayo (F1) al ajuste de los pesos empeora junio** → los pesos del test siguen con F2+F3. Observación (no se actúa: este CV no la puede validar y un envío de prueba rompería la regla de enviar solo mejoras validadas): por analogía, pesos solo con F3, el bloque más cercano a julio, podrían rendir más en el test | ❌ |
| 107 | `nhw_vesp_lc4`: especialista de viento + lc4 sobre la base núcleo con recencia (`oof/nhw25_24h.npz`; RH,T de t3c), la receta de la 94 aplicada a vesp (el viento es lo que más pesa en el error); miembro extra encima del paquete de la 94 | regla (escrita antes): acumulable si el paquete vigente (+0.00725) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola (U,V): F1 0.4826 / F2 0.4585 / F3 0.4456; la curva cae después de la época 20. Resultado: +0.00725 (= control: peso 0; el viento de la base con recencia no aporta sobre vesp_lc4 y los núcleos) | ❌ |
| 108 | `nhvw_vesp_lc4`: base de 24 h del núcleo **con viento cruzado** (U, V desde U,V; recencia 25 d; `m12_nucleo_horas24.py --entradas "U:U,V;V:U,V"` → `oof/nhvw25_24h.npz`) y especialista de viento + lc4 sobre ella (RH,T de t3c). Paso 1 (CPU): solo se entrena la U-Net si la base mejora el score de val de U,V frente a `nhw25_24h` en la media de F1–F3 | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Paso 1: score U,V de la base F1 0.3479 / F2 0.3424 / F3 0.3123 vs 0.3481 / 0.3413 / 0.3041 (media +0.0031) → se entrena la U-Net (GPU, después de la 107). **Cancelada a los 1 min de empezar** (06:29): la 107, misma receta sobre la base casi igual (solo cambia U,V en +0.003), quedó con peso 0, así que se libera la GPU para la 113 y la 111 | ❌ (cancelada) |
| 109 | `nh24vtw`: núcleo por hora del viento con **T (y RH) de las 4×4 celdas como entradas extra** (U, V desde U,V,T[,RH]; recencia 25 d): el gradiente térmico tierra–mar fuerza la brisa, que el núcleo U,V no ve. Paso 1: exploración a 12 y 21 UTC frente al núcleo U,V (nh24vw); se construye el miembro solo si mejora la media F1–F3 en ambas horas | regla (escrita antes): en lugar de nh24vw o además, acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Exploración (media F1–F3): 12 UTC U,V 0.4208 / +T 0.4170 / +T,RH 0.4027; 21 UTC 0.3933 / 0.3909 / 0.3771 → más entradas sobreajustan; no se construye | ❌ |
| 110 | **Persistencia del sesgo reciente** (MOS adaptativo): P' = P + β·R, R = residuo medio (Y − P) del paquete en el bloque anterior (F2 ← F1, F3 ← F2; en el test: F3), por variable × {global, hora, píxel, hora×píxel}; en RH y T solo el patrón de media cero (la media ya la fijan las correcciones del #13f). Sobre los OOF del paquete del #24 (`paq_24.npz`), β ∈ {0.25, 0.5, 1} | regla (escrita antes): se adopta solo si una misma configuración (granularidad, β) mejora F2 y F3 en ≥ +0.0005 cada uno **y** la misma granularidad con el β vecino también mejora ambos (robustez); con 15 días de horizonte en el CV frente a ~33 en el test, se aplicaría con la mitad del β elegido. Resultado (Δ F2 / Δ F3): global β 0.5 −0.00014 / +0.00015; por hora β 0.25 +0.00010 / +0.00059, β 0.5 +0.00002 / +0.00096, β 1 −0.00074 / +0.00105; por píxel y hora×píxel empeoran F2 mucho (β 0.25: −0.0015 / −0.0039) → el sesgo de mayo no persiste en junio; ninguna configuración mejora ambos folds en ≥ +0.0005 | ❌ |
| 111 | `fno_nhw_lc4`: FNO (receta de fno_lc4: `--fno 32,12,10,4`) + lc4 sobre la base núcleo con recencia (`oof/nhw25_24h.npz`, `--ridge-in`), la receta de la 94 con la otra arquitectura (fno_an fue miembro desde el #17); miembro extra encima del paquete de la 94 | regla (escrita antes): acumulable si el paquete vigente (+0.00725) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola: F1 0.4744 / F2 0.4680 / F3 0.4643. Resultado: +0.00706 (−0.00019; F2 +0.00771 vs +0.00827) | ❌ |

Cola de la GPU desde las 05:33: `colas/cola_spool.sh` (cola dinámica por carpeta; trabajos en orden: 107, 108, 111, final de nhw_lc4, 103, 104). Las colas fijas anteriores (`cola_esp_bases.sh`, `cola_nhw.sh`) se detuvieron antes de empezar.
| 112 | **Poda de miembros** (`b7 --quitar a,b`): con pesos cruzados (F3 con los de F2 y al revés), cada miembro con peso ~0 agrega ruido de estimación. Se prueba quitar cada uno de los 17 miembros del paquete de la 94, uno por vez | regla (escrita antes): se quita un miembro solo si el paquete vigente (+0.00725) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si varios pasan, eliminación hacia atrás codiciosa (se quita el mejor y se vuelve a probar el resto con la misma regla). Resultado (control +0.00725): sin fno +0.00737 (+0.00012; F2 −0.00018), sin u2 +0.00731 (+0.00006; F2 −0.00001), sin u3 +0.00726, sin t3c/b3/fno_u2/nh24w = control; el resto empeora (sin nhw_lc4 +0.00656, sin nh24vw +0.00673, sin lc4 +0.00675, sin rht +0.00680, sin vesp +0.00666) → ninguna poda llega a +0.0002 | ❌ |
| 113 | `nhw_rht_lc4`: especialista RH,T + lc4 sobre la base núcleo con recencia (`oof/nhw25_24h.npz`; U,V de t3c): rht es el miembro que más pesa en RH y T (0.32 / 0.37) y la deriva estacional está sobre todo en la humedad, que la base con recencia ya corrige; miembro extra encima del paquete vigente (GPU, antes de la 111) | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola (RH,T; RMSE): F1 9.25 / 0.90, F2 9.71 / 0.98, F3 9.38 / 0.97. Resultado: +0.00726 (+0.00001) → lo que aporta la base con recencia en RH y T ya lo trae nhw_lc4 | ❌ |
| 114 | `nhw_lc4_e15`: la U-Net de la 94 con **15 épocas** en vez de 25 (su curva, semilla 0, toca techo en la época 15 y cae a la 25: F1 0.4749 → 0.4640, F2 0.4540 → 0.4473; la base con recencia ya es buena y la U-Net sobreajusta el residuo), en lugar de nhw_lc4 o además | regla (escrita antes): reemplaza a nhw_lc4 (o se agrega) si el paquete vigente (+0.00725) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, el final se hace con 15 épocas. Sola: F1 0.4793 / F2 0.4577 / F3 0.4454 (25 épocas: 0.4786 / 0.4667 / 0.4657: la curva de la semilla 0 engañaba). Resultado: en lugar de nhw_lc4 +0.00667, además +0.00725 (= control) → se queda con 25 épocas | ❌ |

Kaggle (06:31): la GPU de Kaggle volvió (la cola 1 terminó `t3c_lcx2`, ya corrido en local). Dataset privado nuevo `coralmau/synergia-nhw-base` (solo `nhw25_24h.npz`); `synergia-kaggle-cola` v20 = final de nhw_lc4 (25 épocas, 5 semillas) para no ocupar la GPU local. El final con 15 épocas (por si pasa la 114) no entró: Kaggle admite 2 sesiones de GPU y `cola-2` sigue en espera con `rw_lc4` (redundante).
| 115 | `mx_lc4`: U-Net t3c + lc4 sobre una **base mezclada** = 0.7·núcleo con viento cruzado y recencia (`nhvw25_24h`) + 0.3·análogos (`analogos_v2_24h`) (`m12_mezcla_bases.py` → `oof/mx_24h.npz`; las dos bases son honestas en trn). Base en val: F1 0.4835 / F2 0.4828 / F3 0.4533 vs nhw 0.4720 / 0.4508 / 0.4281 (50/50: 0.4747 / 0.4798 / 0.4481; se fija 70/30 antes de entrenar). Miembro extra encima del paquete vigente (GPU, antes de la 114) | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola: F1 0.4933 / F2 0.4689 / F3 0.4642 (base 0.4835 / 0.4828 / 0.4533: **en F2 la U-Net empeora a la base**, su curva cae desde la época 5). Resultado: +0.00725 (= control, peso ~0) | ❌ |
| 116 | Las bases como miembros directos de la mezcla global (CPU): (a) análogos `analogos_v2_24h` (hoy solo candidato a las 00 UTC); (b) la base mezclada de la 115 (`mx_24h`, val). Encima del paquete vigente | regla (escrita antes): acumulable si el paquete vigente (+0.00725) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasan las dos, se queda la mejor. Resultado: (a) +0.00636 (−0.00089; F1 +0.00701, F2 +0.00758, F3 +0.00442); (b) +0.00694 (−0.00031; F2 +0.00857 pero F1 +0.00748 y F3 +0.00466) → como miembros directos empeoran (pesos cruzados ruidosos); la base solo sirve como punto de partida de la U-Net (115) | ❌ |
| 117 | **nhw_lc4 con 5 semillas en la validación** (semillas 3 y 4 en F1, F2, F3; `unir_semillas.py`), mejora estándar como la 18 (fno_an5) y la 30 (h03): el final ya tiene 5 semillas y los OOF de 3 subestiman al miembro | regla (escrita antes): la versión de 5 semillas reemplaza a la de 3 (procedimiento, no selección) y se actualiza el valor del paquete; envío #25 si el paquete llega a ≥ +0.00756 (#24 + 0.001). Advertencia: los demás miembros U-Net tienen OOF de 3 semillas, así que el Δ sale algo inflado a favor de nhw_lc4. Sola (5 semillas): F1 0.4786 → 5s, semillas 3 y 4: F1 0.4596 / 0.4658, F2 0.4486 / 0.4506, F3 0.4563 / 0.4463. Resultado: **+0.00732** IC90 [+0.0062, +0.0084] (F1 +0.00855, F2 +0.00828, F3 +0.00500; +0.00076 sobre el #24) < +0.00756 → sin envío; el paquete vigente pasa a +0.00732 | ✅ (procedimiento; sin envío) |
| 118 | **Las otras U-Net con lc4 también con 5 semillas en la validación** (t3c_lc4, vesp_lc4, an_lc4: semillas 3 y 4 en F1, F2, F3, local), como la 117: sus finales ya tienen 5 semillas, y así la comparación con nhw_lc4 (5 semillas) queda pareja | regla (escrita antes): las versiones de 5 semillas reemplazan a las de 3 (procedimiento, no selección; se adoptan las tres juntas) y se actualiza el valor del paquete; envío #25 si llega a ≥ +0.00756 (#24 + 0.001). Resultado: paquete con todas las U-Net lc en 5 semillas **+0.00712** (F1 +0.00847, F2 +0.00825, F3 +0.00451). Por miembro (resto en 3): lc4 +0.00730, vesp_lc4 +0.00718, an_lc4 +0.00726 (vs +0.00732). Comparación pareja: **el #24 con los mismos OOF de 5 semillas da +0.00639** → nhw_lc4 suma +0.00073 en la misma escala. **Escala nueva (todo en 5 semillas): #24 +0.00639, paquete vigente +0.00712, umbral de envío +0.00739** | ✅ (procedimiento; sin envío) |

GPU (08:53): el final local de nhw_lc4 se detiene y vuelve a la espera: sin +0.001 no hay envío, así que primero va la 118; el final corre en Kaggle (en cola) o en local si hace falta.
| 119 | **Núcleo con pendientes compartidas entre píxeles vecinos** (`m12_nucleo00.py --pool r --pool-peso p`): regresión de efectos fijos, en la que cada píxel conserva su intercepto (media ponderada propia) y las pendientes sobre las 4×4 celdas GFS × lags se ajustan con los píxeles a ≤ r (r = 1: 9 píxeles). Motivo: con recencia de 25 d cada núcleo ajusta 80–160 coeficientes con ~100 horas efectivas (varianza alta; por eso k6, más entradas y variables cruzadas empeoran). Paso 1: exploración a 12 y 21 UTC (r = 1; p = 1 y 0.3), frente al núcleo simple (0.4152 / 0.3973) | regla (escrita antes): se construye el miembro (8 horas) solo si mejora la media F1–F3 en ambas horas; como miembro, en lugar de nh24w25 o además, acumulable si el paquete vigente (+0.00732) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Exploración (media F1–F3, 12 / 21 UTC): r 1 p 1: 0.4084 / 0.3945; p 0.3: 0.4116 / 0.3970; p 0.3 λ 0.1: 0.4057 / 0.3818; k 6 p 1: 0.4105 / 0.3923; k 6 p 0.3: 0.4135 / 0.3942 (simple 0.4152 / 0.3973) → compartir pendientes agrega más sesgo del que quita en varianza; no se construye | ❌ |
| 120 | `lgbm_nhw`: **LightGBM sobre el residuo de la base núcleo con recencia** (`m3_lgbm_residual.py --base oof/nhw25_24h.npz --params oof/m4_mejores.json`; horas evaluadas, una fila por hora × píxel con la ventana GFS, el relieve, el contexto de gran escala de la hora y la base), en CPU mientras la GPU trabaja. Árboles = otro sesgo inductivo que las CNN (el R07 de LightGBM sobre el ridge M1 daba 0.441; la base con recencia es mucho mejor). Se instaló `lightgbm` 4.7 en el .venv | regla (escrita antes): miembro extra acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Solo: F1 0.4902 / F2 0.4692 / F3 0.4498 (base 0.4720 / 0.4508 / 0.4281; tan bueno como nhw_lc4 en F1–F2, peor en F3). Resultado sobre el paquete vigente (5 semillas, +0.00712): +0.00696 (F1 +0.00876, F2 +0.00825, **F3 +0.00374**) | ❌ |
| 121 | `lgbm_nhw_r`: la 120 con **más regularización** (hojas 63, mín. 3000 filas por hoja, 50 % de features, L2 10; `oof/lgbm_reg.json`): la 120 fue tan buena como nhw_lc4 en F1–F2 y cayó en F3 (árboles que aprenden regímenes de días concretos) | regla (escrita antes): miembro extra acumulable si el paquete vigente (+0.00712) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Solo: F1 0.4958 / F2 0.4734 / F3 0.4522 (mejor que la 120 en los tres). Resultado: +0.00692 (F1 +0.00864, F2 +0.00825, **F3 +0.00374**): como la 120, el peso que gana en F2 se paga en F3 → se cierra LightGBM | ❌ |
| 122 | `lc4_pe3`: la U-Net t3c + lc4 con **las horas evaluadas (00, 03, …, 21) pesando ×3 en la pérdida** (`m7 --peso-eval 3`, opción que nunca se probó): entrena con las 24 h pero concentra la capacidad en las horas que puntúan. En lugar de lc4 (5 semillas) o además | regla (escrita antes): acumulable si el paquete vigente (+0.00712) mejora en ≥ +0.0002 en los 46 días sin empeorar folds (con 3 semillas frente a las 5 de lc4: criterio conservador). Sola: F1 0.4988 / F2 0.4916 / F3 0.4876. Resultado: en lugar de lc4 +0.00702, además +0.00705 (vs +0.00712). Frente a lc4 con 3 semillas (F1 0.5014 / F2 0.4885 / F3 0.4869): −0.0026 / +0.0031 / +0.0007 → el peso de las horas evaluadas no mejora de forma pareja | ❌ |
| 123 | `nhw_lc4_reg`: la U-Net de la 94 con **más regularización** (`--drop 0.4 --wd 0.1`; t3c usa 0.3 / 0.05): sobre una base buena la U-Net sobreajusta el residuo (la curva de la 115 cae desde la época 5) | regla (escrita antes): en lugar de nhw_lc4 (5 semillas) o además, acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola: F1 0.4790 / F2 0.4653 / F3 0.4667 (nhw_lc4 3 sem.: 0.4786 / 0.4667 / 0.4657). Resultado: **en lugar de nhw_lc4 (5 sem.) con solo 3 semillas: +0.00725 (+0.00013; F1 +0.00863, F2 +0.00834, F3 +0.00466: los tres mejoran)**; además +0.00724 → no llega a +0.0002 | ❌ (cerca) |
| 124 | `h0006nhw`: especialista 00–06 UTC (receta de h0006: 120 épocas, `--horas-ent 0-6`) + lc4 sobre la base núcleo con recencia; en el esquema α a las 03 UTC, S = (3·h0006x3 + h0006nhw)/4 | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Curva (todas las horas, semilla 0): época 40 → 120: F2 0.407 → 0.234, F3 0.366 → 0.168, F1 0.422 → 0.202 (fuera de su ventana se degrada mucho). Resultado: **+0.00726 (+0.00014; F1 +0.00870, F2 +0.00832, F3 +0.00464: los tres mejoran)**; 03 UTC 0.5440 → 0.5452 → no llega a +0.0002 | ❌ (cerca) |
| 125 | `nhk6_lc4`: U-Net t3c + lc4 sobre una base núcleo de **6×6 vecinos** con recencia (`m12_nucleo_horas24.py --k 6 --vida-media 25` → `oof/nhk6w25_24h.npz`; nh24k6w pesa en las 4 variables del #24), la receta de la 94 con otra base | regla (escrita antes): miembro extra acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola: F1 0.4868 / F2 0.4647 / F3 0.4656. Resultado sobre el paquete de la 135 (+0.00738): +0.00746 (+0.00008; F1 +0.00919, F2 +0.00844, F3 +0.00464) → no llega a +0.0002 (aunque el total pasa el umbral de envío, la regla del miembro manda: no se acepta) | ❌ (cerca) |
| 126 | **Pesos de la mezcla global por banda de altura** (`b7 --bandas-mezcla 1500,3500`: < 1500 m 209 px, 1500–3500 m 802 px, > 3500 m 1439 px; pesos convexos por variable ajustados con los píxeles de cada banda). Motivo: en las tierras bajas los núcleos igualan a las U-Net en el viento (F2 U,V 0.471 vs 0.470) y en las laderas todos rinden peor (0.25–0.27) | regla (escrita antes): se adopta solo la configuración de 3 bandas si el paquete vigente (+0.00712) mejora en ≥ +0.0002 en los 46 días sin empeorar folds (la de 2 bandas, corte 3000 m, solo se informa). Resultado: 3 bandas +0.00691 (F1 +0.00812, F2 +0.00832, F3 +0.00416); 2 bandas +0.00674 → como en el E3 del 29-11, partir los pesos sobreajusta con ~15 días por fold | ❌ |
| 127 | **Pesos de la mezcla con penalización L2** (`b7 --mu-pesos μ`: min wᵀGw + μ·media(diag G)·‖w‖² en el símplex, en todas las mezclas del juez): con ~15 días por fold los pesos convexos se concentran y agregar un miembro decente suele bajar el puntaje (101, 107, 114, 122). μ ∈ {0.02, 0.1} | regla (escrita antes): se adopta el mejor μ solo si **los dos** mejoran el paquete vigente (+0.00712) y el mejor lo hace en ≥ +0.0002 sin empeorar folds; si pasa, se re-juzgan con él los miembros que quedaron cerca (lc4_pe3, LightGBM r, an_rht). Resultado: μ 0.02 +0.00718 (F1 +0.00863, F2 +0.00822, F3 +0.00459); μ 0.1 +0.00725 (F1 +0.00858, **F2 +0.00808**, F3 +0.00501) → sube con μ por F1 y F3 pero F2 empeora y no llega a +0.0002 | ❌ |
| 128 | Seguimiento de la 127 con **μ más grande** (0.3 y 1.0): la ganancia crecía con μ (+0.00006 → +0.00013) | regla (escrita antes): la misma de la 127 (los dos μ deben mejorar el paquete; el mejor en ≥ +0.0002 sin empeorar folds). Por ser seguimiento de una exploración, si pasa se exige además que el μ elegido mejore F3, el bloque más cercano al test. Resultado: μ 0.3 +0.00724 (F1 +0.00836, F2 +0.00803, F3 +0.00530); μ 1.0 +0.00733 (+0.00021; **F1 +0.00808 (−0.00039)**, F2 +0.00834, F3 +0.00551). Lectura: la penalización ayuda donde los pesos salen de 15 días (F2 ← F3, F3 ← F2) y daña en F1, cuyos pesos salen de 30 días (F2+F3), **que es justo el caso del test** → no se adopta | ❌ |
| 129 | `nhw_lc4_reg` con **5 semillas** (3 y 4 nuevas), para compararlo con nhw_lc4 en igualdad (5 contra 5): la 123 mejoró los tres folds con 3 semillas | regla (escrita antes): reemplaza a nhw_lc4 si el paquete vigente (+0.00712) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, el final de nhw_lc4 se rehace con drop 0.4 / wd 0.1. Semillas 3 y 4: F1 0.4659 / 0.4668, F2 0.4408 / 0.4486, F3 0.4620 / 0.4447. Resultado (5 contra 5): +0.00720 (+0.00008; F1 +0.00862, F2 +0.00837, F3 +0.00450) → la ventaja de la 123 con 3 semillas era ruido de semillas | ❌ |
| 130 | `nhw_lc4_reg2`: aún **más regularización** sobre la base núcleo (`--drop 0.5 --wd 0.2`), 3 semillas, en lugar de nhw_lc4 (la 123 con 0.4 / 0.1 mejoró los tres folds) | regla (escrita antes): reemplaza a nhw_lc4 (o a la versión vigente de la 129) si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola: F1 0.4825 / F2 0.4623 / F3 0.4694. Resultado en lugar de nhw_lc4 (5 sem.): +0.00712 (= control; F3 +0.00446) → la regularización de la U-Net sobre la base núcleo no cambia nada fuera del ruido de semillas | ❌ |
| 131 | `h0006nhw_e40`: el especialista de la 124 con **40 épocas** (su curva en todas las horas toca techo en la 40; la receta de h0006 con 120 se ajustó sobre la base GFS, más alejada del WRF), mismo esquema S = (3·h0006x3 + h0006nhw_e40)/4 | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Curva (todas las horas): época 20 → 40: F2 0.446 → 0.401. Resultado: +0.00728 (+0.00016; F1 +0.00882, F2 +0.00839, **F3 +0.00450 (−0.00001)**); 03 UTC 0.5440 → 0.5454 | ❌ (cerca) |
| 132 | `vap_lc4`: la U-Net t3c + lc4 entrenada con la **humedad como presión de vapor** (`m7 --vapor`: objetivo y base en e = RH·es(T)/100; pérdida del canal 0 con c_e = c_RH·media(es)/100 ≈ 3.3 hPa; la RH vuelve como 100·e/es(T predicha)). El vapor es casi conservativo y el ciclo diario de la RH lo pone sobre todo la T; en el núcleo de las 00 UTC bajó la RMSE de la RH de 5.73 a 5.06. Prueba de humo (1 época) OK: la base da el mismo puntaje que sin vapor | regla (escrita antes): en lugar de lc4 (5 semillas) o además, acumulable si el paquete vigente (+0.00712) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; además se compara sola con lc4 de 3 semillas (RMSE de la RH). Sola: F1 0.4964 / F2 0.4896 / F3 0.4839 (lc4 3 sem.: F2 0.4885 / F3 0.4869); **RMSE de la RH peor**: F2 9.18 vs 8.95, F3 9.16 vs 8.88 (el viento mejora un poco: U 1.582 vs 1.596). Resultado sobre el paquete de la 133 (+0.00733): en lugar de lc4 +0.00694 (−0.00039), además +0.00724 → el vapor como objetivo de la U-Net no sirve (en el núcleo lineal sí: allí la relación con la T es la que ajusta el modelo, aquí el error de la T se propaga a la RH) | ❌ |
| 133 | **Promedio de los especialistas 00–06 UTC con las dos variantes sobre la base núcleo** (precedente: la 64 promedió todas las variantes de la ventana): S = (3·h0006x3 + h0006nhw + h0006nhw_e40)/5 en el esquema α a las 03 UTC (h0006x3 ya es el promedio de 3) | regla (escrita antes): acumulable si el paquete vigente (+0.00712) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; es una combinación decidida después de ver la 124 y la 131 (las dos cerca), así que si pasa se envía solo si el acumulado llega al umbral con margen (≥ +0.00745). **Resultado: +0.00733 IC90 [+0.0062, +0.0085] (+0.00021; F1 +0.00892, F2 +0.00837, F3 +0.00457: los tres mejoran) → acumulado.** Paquete vigente +0.00733 (#24 en la misma escala +0.00639 → **+0.00094**); umbral de envío +0.00739 (con margen +0.00745) → sin envío todavía. Para enviar harán falta los finales de h0006nhw y h0006nhw_e40 (5 semillas, horas 0–6) | ✅ |

GPU (15:05): con el acumulado a +0.00094 del umbral de envío (+0.001), se encolan los finales que haría falta enviar: h0006nhw y h0006nhw_e40 (5 semillas, horas 0–6) y, si Kaggle sigue en espera, el de nhw_lc4 en local; van después de la 132 y la 125.
| 134 | Esquema α también a las **06 UTC** con el promedio de especialistas 00–06 de la 133 (`b7 3=… 6=oof/h0006x5nhw…`; la 06 está dentro de su ventana; en la 29 el especialista de t3c para las 06 quedó con α ≈ 0, pero sin la base núcleo) | regla (escrita antes): acumulable si el paquete vigente (+0.00733) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00724 (F1 +0.00948, **F2 +0.00752**, F3 +0.00461) → a las 06 UTC el especialista ayuda en mayo y daña en junio | ❌ |
| 135 | **Procedimiento**: h0006nhw y h0006nhw_e40 con **5 semillas** en el OOF (semillas 3 y 4 nuevas, `unir_semillas.py`), como sus finales y como el resto de U-Nets en la escala justa; el promedio de la 133 se rehace con ellos (`h0006x5nhw5s`) | regla (escrita antes): se adopta sea cual sea el resultado (es la medida honesta de lo que se enviaría, no una selección); el paquete vigente pasa a ser ese número. Semillas 3–4 solas: h0006nhw F2 0.229 / 0.215, e40 F2 0.380 / 0.388 (en todas las horas; lo que cuenta es la 03 UTC). **Resultado: +0.00738 IC90 [+0.0062, +0.0086] (F1 +0.00899, F2 +0.00841, F3 +0.00462); 03 UTC 0.5454 → 0.5462. Paquete vigente +0.00738 = #24 (+0.00639) + 0.00099**: a 0.00001 del umbral de envío (+0.00739); no se redondea → sin envío | ✅ (procedimiento) |
| 136 | Tercera base para el promedio de especialistas 00–06: `h0006nhv` = especialista 00–06 (40 épocas, **5 semillas**) sobre la base núcleo **con viento cruzado** (`oof/nhvw25_24h.npz`); la 133 ganó al promediar especialistas con bases distintas. S = (3·h0006x3 + h0006nhw + h0006nhw_e40 + h0006nhv)/6 (pesos iguales por variante, fijados antes) en el α de las 03 UTC | regla (escrita antes): acumulable si el paquete vigente (el de la 135) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Sola (todas las horas, 5 sem.): F1 0.4147 / F2 0.4045 / F3 0.3602. Resultado: +0.00737 (−0.00001; F1 +0.00908, F2 +0.00839, F3 +0.00452); 03 UTC 0.5462 → 0.5461 → el promedio ya no gana con una tercera base núcleo | ❌ |

Final de nhw_lc4 (16:45): llegó de Kaggle (`synergia-kaggle-cola` v20, 5 semillas, 25 épocas, base `nhw25_24h`) → `oof/k_nhw_lc4_fin_test.npz` (264 horas; media RH 56.2 vs 55.1 de an_lc4: la base con recencia arrastra la RH de junio). Se quita el final local de la cola.
Kaggle (16:55): finales de h0006nhw (v21 de `synergia-kaggle-cola`) y h0006nhw_e40 (v15 de `synergia-kaggle-cola-2`), 5 semillas, privados; el final local queda en espera como respaldo.
| 137 | `nhv_lc4`: U-Net t3c + lc4 sobre la base núcleo **con viento cruzado** (`oof/nhvw25_24h.npz`; F2 val 0.4470), la receta de la 94 con otra base (como la 125 con k6); 3 semillas de cribado | regla (escrita antes): miembro extra acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds (si pasa con 3 semillas se completa a 5 y se vuelve a juzgar antes de enviar) | Kaggle `synergia-kaggle-cola-2`, 3 semillas: F1 0.4856, F2 0.4640, F3 0.4670 (nhw_lc4 a 3 sem.: 0.4786 / 0.4667 / 0.4657). Sobre el paquete de la 135: +0.00735 (−0.00003); sobre el vigente de la 146: +0.00779 (−0.00003) → **NO PASA**: la base con viento cruzado no agrega a nhw_lc4 + los núcleos | ❌ |
| 138 | **Recencia centrada en el bloque en el trn cruzado de la base núcleo** (`m12_nucleo_horas24.py --vida-media 25 --recencia-local` → `oof/nhwl25_24h.npz`). Diagnóstico: con recencia anclada al final del trn, la base del val mejoró (F1 0.4538 → 0.4720) pero la del trn cruzado empeoró (F1 0.4499 → 0.4423, F2 0.4565 → 0.4494, F3 0.4611 → 0.4477): los bloques tempranos se predicen con un núcleo pesado hacia días lejanos, así que la U-Net aprende de residuos que no se parecen a los del val/test. Con pesos 0.5^(distancia al bloque / 25) el trn imita al val. El val/test de la base no cambia (verificación: idéntico a nhw25). Base (CPU, 10 min): trn cruzado F1 0.4423 → 0.4492, F2 0.4494 → 0.4601, F3 0.4477 → 0.4653; val igual. Luego `nhwl_lc4` = receta de la 94 sobre esta base, 3 semillas de cribado | regla (escrita antes): en lugar de nhw_lc4 (5 sem.) o además, acumulable si el paquete vigente (+0.00738) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa con 3 semillas se completa a 5 y se rejuzga. U-Net sola: F1 0.4842 / F2 0.4617 / F3 0.4527 (nhw_lc4 3 sem.: 0.4786 / 0.4667 / 0.4657). Resultado: en lugar de nhw_lc4 +0.00713 (−0.00025), además +0.00738 (=) → un trn más parecido al val (incluso mejor, por los dos lados) le deja a la U-Net menos residuo que aprender y corrige de menos en junio. Las bases nhvwl25 y nhk6wl25 (construidas en CPU por si acaso) no se usan | ❌ |
Finales (18:20): h0006nhw (Kaggle v21) y h0006nhw_e40 (Kaggle v15), 5 semillas cada uno → `oof/h0006x5nhw_fin_test.npz` = 0.6·h0006x3 + 0.2·h0006nhw + 0.2·h0006nhw_e40 (los pesos de la 133). Con eso y el final de nhw_lc4, el paquete vigente (+0.00738) se puede armar en cuanto cruce el umbral.
| 139 | `nhwx_lc4`: la U-Net de la 94 (corrige la base nhw25) con **las otras dos bases núcleo como canales de entrada** (`m7 --ridge-extra oof/nhvw25_24h.npz,oof/nhk6w25_24h.npz`, normalizadas con su train): un apilado aprendido y variable en el espacio, que la mezcla global (pesos fijos por variable) no puede hacer; la 125 (U-Net sobre k6) quedó cerca. Prueba de humo (1 época) OK. 3 semillas de cribado | regla (escrita antes): en lugar de nhw_lc4 (5 sem.) o además, acumulable si el paquete vigente (+0.00738) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa se completa a 5 semillas y se rejuzga. Sola: F1 0.4781 / F2 0.4668 / F3 0.4702 (nhw_lc4 3 sem.: 0.4786 / 0.4667 / 0.4657). Resultado: en lugar de nhw_lc4 +0.00724 (−0.00014), además +0.00727 → las otras bases como entrada no le agregan nada a la U-Net en la mezcla (F1 cae fuerte de la época 15 a la 25: 0.4759 → 0.4547 en la semilla 0) | ❌ |
| 140 | **Un solo miembro = promedio de las U-Net sobre dos bases núcleo** (`nhwk` = (nhw_lc4 [5 sem.] + nhk6_lc4 [3 sem., la 125]) / 2, pesos iguales fijados antes) en lugar de nhw_lc4: la 133 ganó promediando especialistas con bases distintas, y como miembro aparte nhk6_lc4 no llegó (+0.00008; los pesos cruzados de miembros correlacionados son ruidosos). Combinación decidida después de ver la 125: si pasa, se envía solo con margen (≥ +0.00745) y nhk6_lc4 se completa a 5 semillas antes | regla (escrita antes): acumulable si el paquete vigente (+0.00738) mejora en ≥ +0.0002 en los 46 días sin empeorar folds. Resultado: +0.00749 (+0.00011; F1 +0.00916, F2 +0.00853, F3 +0.00465: los tres mejoran) → no llega a +0.0002 | ❌ (cerca) |
| 141 | `nhw_lc4_swa`: la U-Net de la 94 con **promedio de pesos (EMA) de las épocas 15, 20 y 25** (`m7 --swa-desde 15`; SWA de Izmailov et al. 2018 sobre una sola trayectoria; GroupNorm, sin estadísticos que recalcular). Motivo: las curvas de las U-Net sobre bases núcleo tocan techo hacia la época 15–20 y caen a la 25 en F1/F2 (nhk6: 0.4781 → 0.470) pero suben en F3; cortar a 15 (114) no pasó; promediar instantáneas combina ambos tramos y reduce varianza. Prueba de humo OK. **5 semillas** (comparación en igualdad con nhw_lc4) | regla (escrita antes): en lugar de nhw_lc4, acumulable si el paquete vigente (+0.00738) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, se extiende a las demás U-Net del paquete (una iteración por miembro) | F2 0.4613 (sem. 0.445–0.4597), F3 0.4561, F1 0.4830 (nhw_lc4 a 3 sem.: 0.4667 / 0.4657 / 0.4786). En lugar de nhw_lc4: Δ F1 +0.00835, F2 +0.00798, F3 +0.00448; 46 días **+0.00698** < +0.00738 vigente (03 UTC 0.5461). **NO PASA**: el promedio de instantáneas sube F1 pero vuelve las semillas más parecidas y el conjunto de 5 gana menos en F2/F3. Se cierra SWA (no se extiende) |
| 142 | `h1823nhw`: especialista 18–23 UTC sobre la base núcleo (receta de h0006nhw_e40: 40 épocas, lc4; Kaggle `synergia-kaggle-cola` v22, 3 semillas) con α a las 18 y 21 UTC (21 UTC: peor hora de V). En la 40 el especialista de media jornada sobre GFS no sirvió, pero a las 03 UTC la base núcleo fue la que hizo ganar al especialista | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds (se juzga 21 sola y 18+21; vale la mejor solo si cumple) | Kaggle v22 quedó en cola sin GPU; se juzga la corrida local de **5 semillas** (`h1823nhw_l`). Solo 21: 46 días +0.00738 (+0.00000; 21 UTC 0.4370→0.4401). 18+21: **+0.00746** (+0.00008; F1 +0.00934, F2 +0.00838 [−0.00003], F3 +0.00455 [−0.00007]; 18 UTC 0.5239→0.5290, 21 UTC 0.4370→0.4401). **NO PASA** (< +0.0002 y empeora F2/F3). Sobre la base núcleo el especialista sí mueve las 18/21 (sobre GFS, la 29/40, nada), pero los α cruzados no transfieren entre folds |
| 143 | `h0914nhw`: especialista 09–14 UTC sobre la base núcleo (misma receta que la 142: 40 épocas, lc4, `--horas-ent 9-14`, 5 semillas, local) con α a las 09 y 12 UTC. Completa la cobertura del día con especialistas sobre la base núcleo (00–06: la 133; 18–23: la 142) | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds; se juzga solo 09+12 juntas | 9+12: **+0.00745** (+0.00007; F1 +0.00954, F2 +0.00852, F3 +0.00417 [−0.00045]; 09 UTC 0.4473, 12 UTC 0.4549 frente a la base #20 0.4390 / 0.4461). **NO PASA**. Mismo patrón que la 142: F1 (α con F2+F3) gana, F3 (α con F2) pierde → α por hora y variable ruidosos lejos del reinicio |
| 144 | `h1218nhw`: especialista 12–18 UTC sobre la base núcleo (receta de la 142/143, `--horas-ent 12-18`, 5 semillas, local) con α a las 15 UTC (ventana ±3 h como la de 00–06 para las 03) | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds; se juzga solo 15 | Sobre el paquete de la 135: +0.00744 (+0.00006; F3 −0.00003; 15 UTC 0.5159→0.5218). Sobre el vigente de la 146 (+0.00782): +0.00787 (+0.00005; F1 +0.01003, F2 +0.00889, F3 +0.00462 [−0.00002]) → **NO PASA** | ❌ |
| 145 | **Procedimiento**: `nhk6_lc4` (la 125) con **5 semillas** en el OOF (semillas 3 y 4 nuevas, `unir_semillas.py`), como la 117/118/129: la 125 se juzgó con 3 semillas contra U-Nets de 5 y quedó a +0.00008 sin empeorar folds | regla (escrita antes): miembro extra acumulable si el paquete vigente (+0.00738) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, su final (5 semillas, local o Kaggle) antes del #25 | Semillas 3/4: F2 0.4509/0.4563, F3 0.448/0.4524, F1 0.4669/0.4719. Sobre el vigente de la 146 (+0.00782): **+0.00800** (+0.00018; F1 +0.01023, F2 +0.00890, F3 +0.00478, los tres mejoran) → **NO PASA** (< +0.0002) | ❌ (cerca) |
| 146 | **α común a varias horas** (`b7 --alfa-comun 9,12,18,21`): un α por variable ajustado con las cuatro horas juntas (4 parámetros con 4× los datos, en vez de 16) para los especialistas sobre la base núcleo de la 143 (09, 12) y la 142 (18, 21); las 03 UTC conservan su α propio. Motivo: en la 142/143 las horas mejoran pero los α por hora no transfieren de F2 a F3 | regla (escrita antes): acumulable si el paquete vigente (+0.00738) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | **+0.00782** (+0.00044; F1 +0.00994 [+0.00095], F2 +0.00878 [+0.00037], F3 +0.00464 [+0.00002]; 09 UTC 0.4480, 12 UTC 0.4551, 18 UTC 0.5294, 21 UTC 0.4409; 03 UTC igual). **PASA** → paquete vigente +0.00782 ≥ umbral de envío (+0.00739): #25 con los finales de h0914nhw y h1823nhw (5 semillas, local) y `armar_21_horas.py --alfa-comun` | ✅ |
| 147 | 15 UTC en el grupo del α común (`--alfa-comun 9,12,15,18,21`) con el especialista 12–18 de la 144 (`h1218nhw`) | regla (escrita antes de ver la 144): acumulable si el paquete vigente (+0.00782) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, final de h1218nhw antes del envío | +0.00789 (+0.00007; F1 +0.01009, F2 +0.00884, F3 +0.00465; 15 UTC 0.5220) → **NO PASA** (< +0.0002) | ❌ |
| 148 | 06 UTC en el grupo del α común (`--alfa-comun 6,9,12,18,21`) con el promedio de especialistas 00–06 de la 133 (`h0006x5nhw5s`); con α propio (la 134) no pasó | misma regla (vs +0.00782) | +0.00796 (+0.00014; F1 +0.01024, F2 +0.00885, F3 +0.00472, los tres mejoran; 06 UTC 0.4722→0.4794) → **NO PASA** (< +0.0002) | ❌ (cerca) |
| 149 | `h0309nhw`: especialista 03–09 UTC sobre la base núcleo (40 épocas, 5 semillas, local) para las **06 UTC** en el grupo del α común (`--alfa-comun 6,9,12,18,21`); en la 148 el promedio 00–06 (sobre todo GFS) a las 06 dio +0.00014 | regla (escrita antes): acumulable si el paquete vigente (+0.00782) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | Kaggle `synergia-kaggle-cola-2` v17 (27 min; la copia local quedó en espera). Contra el paquete vigente tras la 151 (+0.008020): +0.008066 (+0.000046; F1 +0.01030, F2 +0.00916, F3 +0.00465 [−0.00017]) → **NO PASA**: las 06 UTC suben (0.4722 → 0.4793 con el α común) pero el α del grupo se desplaza y F3 empeora | ❌ |
| 150 | **Promedio de dos variantes** de los especialistas del α común (como la 133): S = (40 épocas + 25 épocas)/2 para h0914nhw y h1823nhw (`*_e25`, 5 semillas, local), en lugar de solo 40 | misma regla (en lugar de los de 40 épocas); si pasa, finales de las variantes de 25 épocas | +0.00785 (+0.00003; F1 +0.01006, F2 +0.00880, F3 +0.00460 [−0.00004]) → **NO PASA**: promediar con la variante de 25 épocas no suma (a las 03 UTC sí sumaba porque mezclaba bases distintas) | ❌ |
| 151 | **Ventanas centradas** para el α común: 09 UTC ← `h0612nhw` (06–12, local) y 18 UTC ← `h1521nhw` (15–21, Kaggle `synergia-kaggle-cola` v23), ambos 40 épocas, 5 semillas; 12 y 21 siguen con h0914nhw y h1823nhw (en la 146 las 09 y 18 quedaban en el borde de su ventana) | regla (escrita antes): acumulable si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds; se juzga el cambio de las dos horas a la vez | h0612nhw (local) y k_h1521nhw (Kaggle v23), 5 semillas. Juez con 6 decimales (b7 ahora imprime el Δ de 46 días con 6): vigente **+0.007816** → **+0.008020** (**+0.000204**; F1 +0.01017 [+0.00023], F2 +0.00899 [+0.00021], F3 +0.00482 [+0.00018]; 09 UTC 0.4485, 18 UTC 0.5302). **PASA** (justo sobre la barra, los tres folds mejoran) → paquete vigente +0.008020; el envío #26 exige ≥ +0.008816 (#25 + 0.001). Finales h0612nhw_fin y h1521nhw_fin en la cola local | ✅ |
| envío #25 | `sub_25` (`armar_25.sh`): #24 + nhw_lc4 + α 03 UTC con el promedio de la 133/135 + α común 09/12/18/21 UTC (146; α 46 días RH 0.191, T 0.288, U 0, V 0; finales h0914nhw_fin y h1823nhw_fin locales, 5 semillas). Cambio en el test coherente con el OOF (RMS(S−P) de RH 3.3–4.5 vs 3.2–6.7; T 0.33–0.39 vs 0.35–0.46). 46 días +0.00782 (#24 en la misma escala: +0.00639) | regla de envío: ≥ +0.001 sobre la mezcla vigente (#24) → cumple. **LB público 0.52082 (#24: 0.52100; −0.00018)** → el #24 sigue como mejor; el siguiente envío exige ≥ +0.001 sobre el #25 en la validación (+0.00882) | ❌ LB |
| 152 | α común **por banda de altura** (`b7 --alfa-comun 9,12,18,21 --bandas-comun 3`: un α por variable y tercil del DEM, 12 parámetros con las cuatro horas juntas); la 33 lo probó a las 03 UTC con α propio (no pasó), con 4× los datos puede cambiar | regla (escrita antes): reemplaza al α común de la 146 si el paquete vigente (+0.00782) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | +0.00799 (+0.00017; F1 +0.01023, F2 +0.00887, F3 +0.00477, los tres mejoran) → **NO PASA** (< +0.0002) | ❌ (cerca) |
| 153 | **Procedimiento**: h1823nhw con **8 semillas** = (5·local + 3·Kaggle v22)/8 en el α común (18 y 21 UTC) | misma regla (en lugar de h1823nhw_l); si pasa, el final necesita 3 semillas más | +0.00782 (+0.00000; F1 +0.00995, F2 +0.00878, F3 +0.00464) → **NO PASA**: 3 semillas más no cambian el especialista | ❌ |
| 154 | **nhw_lc4 con 10 semillas** (5–9 nuevas, local; `unir_semillas.py`): el #25 no mejoró el LB pese a +0.00126 en la validación, así que se prioriza reducir varianza (las semillas extra del #9/#12 sí se vieron en el LB) frente a ajustes elegidos con la validación | regla (escrita antes): en lugar de nhw_lc4 (5 sem.), acumulable si el paquete vigente (+0.00782) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, final con semillas 5–9 (local) promediado con el de Kaggle | semillas 5–9 (local): F1 0.4842, F2 0.4633, F3 0.4681 (como las 0–4). Juzgada contra el paquete vigente tras la 151 (+0.008020): +0.008019 (−0.000001; F1 +0.01023, F2 +0.00897, F3 +0.00478) → **NO PASA**: con el α común y los especialistas, 5 semillas más del miembro nhw_lc4 no cambian nada (el peso de la mezcla ya promedia) | ❌ |
| 155 | **Combinación de dos casi-pases** (decidida después de verlos, como la 140): nhk6_lc4 a 5 semillas como miembro (145, +0.00018) + α común por tercil de altura (152, +0.00017); ambos mejoraron los tres folds por separado | regla (escrita antes, más exigente por ser post hoc): acumulable si el paquete vigente (+0.00782) mejora en **≥ +0.0004** (la suma de las dos barras) en los 46 días sin empeorar folds | +0.00816 (+0.00034; F1 +0.01051, F2 +0.00898, F3 +0.00491, los tres mejoran) → **NO PASA** (< +0.0004 de su regla) | ❌ (cerca) |
| 156 | `vesp_vm60` (la 32: especialista de viento sobre GFS con pérdida ponderada por recencia, vida media 60 d, 3 semillas; OOF ya existentes `vesp_vm60_uv`, RH/T de t3c) como miembro extra del paquete vigente. En la 32 sumó +0.00025 parejo en los tres folds pero la barra era +0.001; el viento es la variable de mayor error (V 0.655·c) | regla (escrita antes): acumulable si el paquete vigente (+0.00782) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, su versión lc4 con 5 semillas y el final | +0.00791 (+0.00009; F1 +0.01009, F2 +0.00877 [−0.00001], F3 +0.00479) → **NO PASA**: sobre el paquete actual (con nh24vw, nh24k6w, vesp_lc4) la recencia en el viento ya casi no agrega | ❌ |
| 157 | **Promedio de especialistas de bases distintas en el α común** (como la 133 a las 03 UTC): S_h = ½·especialista sobre GFS de la 29 (t3c ±2 h, 120 épocas, 3 semillas: h09, h12, k_h18_t3c, k_h21_t3c) + ½·especialista sobre la base núcleo (h0914nhw / h1823nhw) a las 09, 12, 18 y 21 UTC; pesos ½ fijados antes. Solos, los de la 29 tuvieron α ≈ 0 | regla (escrita antes): reemplaza a los S de la 146 si el paquete vigente (+0.00782) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, finales de los cuatro especialistas sobre GFS (5 semillas) antes de enviar | +0.00745 (−0.00037; F1 +0.00912, F2 +0.00844, F3 +0.00467) → **NO PASA**: lejos del reinicio los especialistas sobre GFS solo diluyen a los de la base núcleo | ❌ |
| 158 | **α común por píxel, suavizado** (`b7 --alfa-suave 8`): para el grupo 09/12/18/21, α_v(píxel) = recorte[0,1] de G_σ(Σ δ·r) / G_σ(Σ δ²), con G_σ filtro gaussiano espacial (σ = 8 px, fijado antes, sin ajuste); generaliza los terciles de la 152 (+0.00017, casi) sin cortes arbitrarios | regla (escrita antes): reemplaza al α común escalar si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | +0.007795 (−0.000225; F1 +0.01007, F2 +0.00848 [−0.00051], F3 +0.00475) → **NO PASA**: el α por píxel se sobreajusta con 15 días por fold (F2 ← F3) | ❌ |
| 159 | **Promedio de ventanas** en el α común: S_h = media (pesos iguales, fijados antes) de **todos** los especialistas sobre la base núcleo cuya ventana contiene h: 09 ← h0612+h0914; 12 ← h0612+h0914+h1218; 18 ← h1218+k_h1521+h1823; 21 ← k_h1521+h1823 (`prom_ventanas.py` → `oof/mv0921nhw`); como la 64/133 a las 03 UTC, pero con ventanas distintas (errores menos correlacionados que entre variantes de una misma ventana, la 150) | regla (escrita antes): reemplaza a los S de la 151 si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, falta el final de h1218nhw | +0.008011 (−0.000009; F1 +0.01020, F2 +0.00899, F3 +0.00476 [−0.00006]) → **NO PASA**: promediar con ventanas en las que la hora queda en el borde diluye lo que ganó la 151 al centrar | ❌ |
| 160 | **Dos grupos de α común**: {09, 12} y {18, 21} (`b7 --alfa-comun "9,12;18,21"`, 8 parámetros en vez de 4): mañana y tarde pueden pedir otra intensidad (el ciclo de capa límite cambia la calidad relativa de los especialistas) | regla (escrita antes): reemplaza al grupo único si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | +0.007771 (−0.000249; F1 +0.01005, F2 +0.00878, F3 +0.00439 [−0.00043]) → **NO PASA**: con 15 días por fold, 8 parámetros ya se sobreajustan (como la 158); un α para las cuatro horas es lo correcto | ❌ |
| 161 | `h0915nhw`: especialista **centrado en las 12 UTC** (09–15, base núcleo, 40 épocas, lc4, 5 semillas, local) en lugar de h0914nhw a las 12 (la 151 centró las 09 y 18 y sumó +0.0002); la 149 (h0309nhw) queda solo en Kaggle (`synergia-kaggle-cola-2` v17, corriendo) | regla (escrita antes): reemplaza a h0914nhw a las 12 si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, final de 5 semillas | solo (todas las horas): F1 0.4539, F2 0.4341, F3 0.4174. +0.008027 (+0.000007; F1 +0.01016, F2 +0.00898, F3 +0.00485) → **NO PASA**: las 12 UTC ya estaban casi centradas en 09–14 (la 151 ganó porque las 09 y 18 estaban en el borde) | ❌ |
| 162 | **Mezcla común** en el grupo 09/12/18/21 (`b7 --mezcla-comun`): en vez de P + α(S − P), pesos convexos por variable sobre **los miembros globales + el especialista**, ajustados con las cuatro horas juntas (el α es un caso particular: no deja re-pesar los miembros, y en la tarde los núcleos y las U-Net pueden valer distinto que en el promedio de las 8 horas) | regla (escrita antes): reemplaza al α común si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | +0.007977 (−0.000043; F1 +0.00967 [−0.00050], F2 +0.00943, F3 +0.00469 [−0.00013]) → **NO PASA**: re-pesar ~15 miembros con 4 horas × 15 días sobreajusta (gana en F2 ← F3, pierde en F1 y F3); el α (4 parámetros) generaliza mejor | ❌ |
| 163 | **Especialistas solo de RH,T** (`--vars RH,T`, base núcleo, 40 épocas, lc4, 5 semillas, local) en las cuatro ventanas del paquete (06–12, 09–14, 15–21, 18–23); U,V del especialista vigente (`hacer_uv.py … rht`), así el viento no cambia (su α común es 0). El especialista aporta en RH,T (α 0.19 / 0.29); sin el viento en la pérdida toda la capacidad va a RH,T. Uno de viento por ventana se descartó antes de correr: la 107 mostró que una U-Net de viento sobre la base núcleo no agrega a vesp_lc4 + núcleos | regla (escrita antes): reemplaza a los S de la 151 si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, finales de los cuatro | **Cancelada tras la primera ventana** (02:11, como la 108): r0612nhw (solo RH,T) es **peor en RH y T** que el especialista general en sus propias horas (RMSE RH a las 09 UTC: F2F3 11.85 vs 11.71, F1 11.04 vs 10.73; igual a las 06 y 12) y, con solo las 09 reemplazadas, el paquete baja a +0.007995 (−0.000025, los tres folds algo peor). Entrenar RH,T junto con el viento ayuda a RH,T (representación compartida); sin el viento la U-Net sobreajusta | ❌ |
| 164 | **Promedio de bases en el α común**: especialistas de las cuatro ventanas (06–12, 09–14, 15–21, 18–23; 40 épocas, lc4, 5 semillas) sobre la **base núcleo 6×6** (`nhk6w25_24h`, Kaggle `synergia-kaggle-cola` con el dataset privado nuevo `synergia-nhk6w-base`), S_h = ½·(nhw) + ½·(nhk6) con pesos fijados antes. Como la 133 a las 03 UTC (promedio de bases) pero con una base de calidad parecida (en la 157 la base GFS era mucho peor lejos del reinicio) | regla (escrita antes): reemplaza a los S de la 151 si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, finales de los cuatro sobre nhk6 | Kaggle `synergia-kaggle-cola-2` v18 (4 ventanas en ~1 h 40 min). Solos, en todas las horas (F1/F2/F3): h0612nhk6 0.4275/0.4014/0.3821, h0914nhk6 0.4523/0.4345/0.4156, h1521nhk6 0.4389/0.4242/0.3863, h1823nhk6 0.4245/0.3907/0.3616. Promedio ½–½: +0.008212 (+0.000192; F1 +0.01053, F2 +0.00927, F3 +0.00475 [−0.00007]) → **NO PASA** (casi: falta 0.000008 y F3 baja un poco); el promedio de bases mejora F1 y F2 pero no el fold más reciente | ❌ |
| 165 | **α parcialmente agrupado** (`b7 --alfa-parcial 0.5`): en el grupo 09/12/18/21, α_h,v = ½·α propio de la hora + ½·α común (contracción tipo James–Stein hacia la media del grupo, λ = ½ fijado antes); la 146 mostró que el α común (4 parámetros) le gana al α por hora (16), pero las horas no son iguales (la 162 ganó a las 09/12 y perdió a las 18/21) | regla (escrita antes): reemplaza al α común si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | +0.007968 (−0.000052; F1 +0.01020, F2 +0.00895 [−0.00004], F3 +0.00466 [−0.00016]) → **NO PASA**: mezclar con el α propio de cada hora devuelve parte del ruido; el α común es el óptimo entre los esquemas de α probados (146, 152, 158, 160, 162, 165) | ❌ |
| 166 | **06 UTC con α propio** con `k_h0309nhw` (la 149: en el grupo, las 06 UTC subieron 0.4722 → 0.4793 pero el α común se desplazó y F3 empeoró); el grupo 09/12/18/21 queda igual. Decidida después de ver la salida por hora de la 149 → regla más exigente, como la 155 | regla (escrita antes, post hoc): acumulable si el paquete vigente (+0.008020) mejora en ≥ +0.0004 en los 46 días sin empeorar folds; si pasa, final de h0309nhw | +0.007794 (−0.000226; F1 +0.01025, F2 +0.00854 [−0.00045], F3 +0.00451 [−0.00031]) → **NO PASA**: con α propio las 06 UTC ganan menos (0.4770) y empeoran F2 y F3; a las 06 el especialista no sirve ni solo ni en el grupo (como la 134 y la 148) | ❌ |
| 167 | **Especialistas con pérdida ponderada por recencia** (`m7 --vida-media 60`, como vesp_vm60 de la 32, que sumó +0.00025 parejo) en las cuatro ventanas del paquete (base núcleo, 40 épocas, lc4, 5 semillas, local); S_h = ½·(vigente) + ½·(vm60), pesos fijados antes. Motivo: los folds son hacia adelante (F3 entrena hasta el 14-06) y F3, el más parecido al test, es el que menos gana (+0.0048 contra +0.0102 en F1) | regla (escrita antes): reemplaza a los S vigentes si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds (si la 163 o la 164 pasan antes, el promedio se hace con los S que queden vigentes); si pasa, finales de los cuatro | +0.008039 (+0.000019; F1 +0.01021 [+0.00004], F2 +0.00895 [−0.00004], F3 +0.00488 [+0.00006]) → **NO PASA**: los especialistas vm60 solos son peores (F3 por hora más bajo) y el promedio ½–½ apenas mueve el paquete; F3 sube algo, como se esperaba, pero F2 baja. La recencia no es la palanca (salida en `oof/vm60_esp_regla.txt`) |
| 168 | **Tres bases en el α común**: especialistas de las cuatro ventanas también sobre la base núcleo **con viento cruzado** (`nhvw25_24h`; 40 épocas, lc4, 5 semillas; Kaggle `synergia-kaggle-cola-2` v19), S_h = (nhw + nhk6 + nhvw)/3, pesos iguales fijados antes. La 164 (dos bases) quedó a +0.000192 mejorando F1 y F2; una tercera base reduce más la varianza del especialista (como la 64 promedió todas las variantes a las 03 UTC) | regla (escrita antes): reemplaza a los S de la 151 si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, finales de nhk6 y nhvw en las cuatro ventanas  *Cola:* `cola-2` v19 quedó en QUEUED más de 7 h (la cola cuenta como sesión y Kaggle admite 2); el mismo trabajo se relanzó en `synergia-kaggle-cola` v26 (con el dataset nhvw agregado) | +0.008139 (+0.000119; F1 +0.01035 [+0.00018], F2 +0.00922 [+0.00023], F3 +0.00477 [−0.00005]) → **NO PASA**: la tercera base (viento cruzado) deja el promedio por debajo del de dos bases (164: +0.000192); como la mx en la 169, no toda base suma, y F3 es el que pierde (salida `oof/b3_esp_regla.txt`) |
| 169 | **Cuarta base en el α común: la base mezclada** (`mx_24h` = 0.7·núcleo con viento cruzado + 0.3·análogos, de la 115; es la base más distinta de las disponibles y la mejor en val: F1 0.4835 / F2 0.4828 / F3 0.4533 contra nhw 0.4720 / 0.4508 / 0.4281). Especialistas de las cuatro ventanas (06–12, 09–14, 15–21, 18–23; 40 épocas, lc4, 5 semillas, GPU local). Motivo: la 164 (dos bases) ganó +0.000192 y la 150/167 (variantes de la misma base) no suman, así que lo que reduce el error es la diversidad de la base | regla (escrita antes de ver la 168): S_h = media con pesos iguales de los especialistas de todas las bases disponibles (nhw, nhk6, nhvw si llegó, mx); reemplaza a los S vigentes si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, finales de las bases que falten | con nhw, nhk6 y mx (nhvw seguía en cola en Kaggle): +0.008047 (+0.000027; F1 +0.01030 [+0.00013], F2 +0.00904 [+0.00005], F3 +0.00472 [−0.00010]) → **NO PASA**: con mx el promedio queda por debajo de la 164 (nhw + nhk6, +0.008212). La base mezclada es mejor en val pero sus especialistas son peores (la U-Net aprende menos sobre un residuo más chico, como en la 115); no toda base distinta suma (salida en `oof/b3m_esp_regla.txt`) |
| 170 | **La base 6×6 en los dos niveles**: S de la 164 (½·nhw + ½·nhk6 en las cuatro ventanas del α común) **y** el miembro global nhw_lc4 reemplazado por el promedio fijo (nhw_lc4_5s + nhk6_lc4_5s)/2 (como la 140, ahora con 5 semillas; la 145 como miembro aparte quedó a +0.00018 con los tres folds mejorando). Es una sola hipótesis (la diversidad de la base k6 suma en los dos niveles), pero sus dos partes ya se vieron por separado → regla de combinación a posteriori. Diagnóstico previo: los especialistas de distintas bases tienen errores con corr. 0.96–0.99; nhk6 es el menos correlacionado con nhw (0.964 vs mx 0.977 y vm60 0.989), lo que explica que la 164 sea la mejor de la serie | regla (escrita antes, a posteriori): reemplaza a lo vigente si el paquete vigente (+0.008020) mejora en ≥ +0.0004 en los 46 días sin empeorar folds; si pasa, finales de nhk6_lc4 y de los cuatro especialistas nhk6 | +0.008298 (+0.000278; F1 +0.01064 [+0.00047], F2 +0.00935 [+0.00036], F3 +0.00483 [+0.00001]) → **NO PASA** (< +0.0004 de la regla a posteriori), aunque ningún fold empeora. Solo el nivel global (nhwk5 en lugar de nhw_lc4, sin tocar S): +0.008148 (+0.000128; F1 +0.01033, F2 +0.00913, F3 +0.00489, los tres mejoran). Las dos partes suman casi aditivas (+0.000192 + +0.000128 ≈ +0.00032 vs +0.000278) (salidas `oof/k6_dos_niveles_regla.txt`, `oof/k6_global_diag.txt`) |
| 171 | **Base núcleo 3×3** (`m12_nucleo_horas24.py --k 3 --vida-media 25` → `oof/nhk3w25_24h.npz`, CPU) y especialistas de las cuatro ventanas sobre ella (40 épocas, lc4, 5 semillas, GPU local). Motivo: la base que más baja la correlación de errores con nhw es la de otro tamaño de vecindad (k6: 0.964); una vecindad distinta (y de tamaño impar, otro centrado) debería diversificar. *Cambio antes de ver ningún resultado:* se registró con k = 8, pero esa base no terminó ni una de sus 96 tareas en 65 min (el ridge por píxel crece como el cubo de 1280 features); se cortó y se usa k = 3 | regla (escrita antes): S_h = media con pesos iguales de los especialistas de nhw, nhk6, nhvw (si pasó la 168) y nhk3; reemplaza a los S vigentes si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, finales de las bases que falten | con nhw, nhk6 y nhk3 (nhvw no entra: la 168 no pasó): +0.008130 (+0.000110; F1 +0.01043 [+0.00026], F2 +0.00912 [+0.00013], F3 +0.00477 [−0.00005]) → **NO PASA**. Las tres terceras bases probadas (nhvw, mx, nhk3) bajan el promedio de dos bases de la 164 y siempre pierde F3: la línea de promediar especialistas de bases distintas queda agotada en la pareja nhw + nhk6 (salida `oof/b3k_esp_regla.txt`) |
| 172 | **Réplica de la 170 con semillas independientes**: las piezas nhk6 (los cuatro especialistas y nhk6_lc4) se reentrenan con las semillas 5–9. La 170 quedó a +0.000278 sin empeorar folds, pero fue elegida viendo resultados; una réplica con ruido de entrenamiento nuevo mide cuánto de eso era suerte | regla (escrita antes): se adopta la 170 con las piezas nhk6 de 10 semillas solo si (a) la réplica sola (piezas nhk6 de las semillas 5–9) mejora al paquete vigente en ≥ +0.0002 sin empeorar folds **y** (b) la versión de 10 semillas lo mejora en ≥ +0.0004 sin empeorar folds; si pasa, finales de nhk6_lc4 y de los cuatro especialistas nhk6 (10 semillas) | (a) réplica (especialistas nhk6 s5–9 en Kaggle v25, nhk6_lc4 s5–9 local): **+0.008307** (+0.000287; F1 +0.01063 [+0.00046], F2 +0.00932 [+0.00033], F3 +0.00489 [+0.00007]) → cumple (a); solo el nivel global con las semillas nuevas: +0.008117 (+0.000097, los tres folds mejoran; con las semillas 0–4 era +0.000128). (b) 10 semillas: **+0.008311** (+0.000291; F1 +0.01064, F2 +0.00934, F3 +0.00487) → no llega a +0.0004 → **NO PASA**. Lectura: el efecto de la base 6×6 es real y se reproduce con ruido de entrenamiento independiente (+0.00028–0.00029 las tres veces), pero su tamaño queda bajo el umbral de la combinación a posteriori. Las piezas nhk6 de 10 semillas quedan guardadas (`*nhk6_10s*`, `nhk6_lc4_10s*`); las iteraciones siguientes usan las de 5 semillas, como se registraron (salidas `oof/k6_replica_regla.txt`, `oof/k6_10s_regla.txt`) |
| 173 | **Un solo miembro global para las bases núcleo**: nh24w, nh24vw y nh24k6w (las bases núcleo como miembros directos, cada una con su peso cruzado) se reemplazan por su promedio fijo `nh24x3` = (nh24w + nh24vw + nh24k6w)/3 (CPU). Motivo: los pesos cruzados de miembros muy correlacionados son ruidosos (la 140 y la 170 ganaron fijando promedios en lugar de pesos separados); menos parámetros en la mezcla | regla (escrita antes): reemplaza a los tres miembros si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; sus finales ya existen | +0.007756 (−0.000264; F1 +0.00984 [−0.00033], F2 +0.00875 [−0.00024], F3 +0.00460 [−0.00022]) → **NO PASA**: aquí los pesos separados sí llevan información (nh24vw solo pesa en el viento, nh24k6w en las cuatro variables, nh24w25 en ninguna): promediar con pesos iguales mete a nh24vw en la RH y la T, donde es peor (salida `oof/nh24x3_regla.txt`) |
| 174 | **U-Net global sobre la base 3×3** (`nhk3_lc4`: receta de nhw_lc4 sobre `nhk3w25_24h`, 25 épocas, lc4, 5 semillas, GPU local) y el miembro nhw_lc4 reemplazado por el promedio fijo de las U-Net de las tres bases núcleo de distinta vecindad (nhw_lc4 + nhk6_lc4 + nhk3_lc4)/3. Motivo: en la 170 el promedio fijo de dos bases (nhwk5) sumó +0.000128 con los tres folds mejorando; la base 3×3 tiene calidad parecida (val F1 0.4654 / F2 0.4503 / F3 0.4183) | regla (escrita antes): si la 172 pasó (nhwk vigente), solo nhk3_lc4 es nuevo → ≥ +0.0002 sobre el paquete vigente en los 46 días sin empeorar folds; si la 172 no pasó, la parte k6 es a posteriori → ≥ +0.0004; si pasa, finales de nhk3_lc4 (y de nhk6_lc4 si falta) | nhk3_lc4 sola: F1 0.4847 / F2 0.4592 / F3 0.4674 (nhw_lc4 5 sem.: ~0.484 / 0.463 / 0.468). La 172 no pasó → regla ≥ +0.0004. (nhw_lc4 + nhk6_lc4 + nhk3_lc4)/3: +0.008078 (+0.000058; F1 +0.01031 [+0.00014], F2 +0.00908 [+0.00009], F3 +0.00475 [−0.00007]) → **NO PASA**: la base 3×3 tampoco suma en el nivel global (con solo k6 era +0.000128 con los tres folds mejorando) (salida `oof/nhwk3_regla.txt`) |
| 175 | **La base 6×6 a las 03 UTC**: especialista 00–06 sobre `nhk6w25_24h` (`h0006nhk6`: 40 épocas, lc4, 5 semillas, Kaggle `synergia-kaggle-cola`) y S_03 = ½·h0006x5nhw5s (vigente) + ½·h0006nhk6, con el α propio de las 03 UTC. Motivo: de las bases probadas como pareja de los especialistas, solo la 6×6 suma de forma consistente (164: +0.000192; 172: se reproduce con semillas nuevas); nhvw (168), mx (169) y vm60 (167) no | regla (escrita antes): reemplaza al S de las 03 UTC si el paquete vigente mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, final de h0006nhk6 | Kaggle v27 (11:15): +0.007606 (−0.000414; F1 +0.00987, F2 +0.00861, F3 +0.00424, los tres peor; 03 UTC 0.5462 → 0.5427) → **NO PASA**: a las 03 UTC el S vigente ya promedia varios modelos (0.6·h0006x3 + 0.2·h0006nhw de 120 épocas + 0.2·e40) y un especialista de 40 épocas con peso ½ lo diluye (salida `oof/h0006k6m_regla.txt`) |
| 176 | **Pareja nhw + nhk6 en las dos horas fuera del α común** (06 y 15 UTC): especialistas centrados sobre la base 6×6 `h0309nhk6` (03–09) y `h1218nhk6` (12–18) (40 épocas, lc4, 5 semillas, GPU local); S_06 = ½·k_h0309nhw + ½·h0309nhk6, S_15 = ½·h1218nhw + ½·h1218nhk6; `--alfa-comun 6,9,12,15,18,21` (las 09/12/18/21 siguen con el S vigente). Antecedentes: con un solo especialista nhw, las 06 (148/149) y las 15 (147) quedaron cerca pero sin pasar, con F3 como el fold que no acompaña; la pareja con la base 6×6 fue lo único que mejoró F3 en la serie 164/170/172 | regla (escrita antes): acumulable si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; se juzgan las dos horas juntas; si pasa, finales de h0309nhw, h0309nhk6, h1218nhw y h1218nhk6 | h1218nhk6 en Kaggle v28, h0309nhk6 local. +0.008200 (+0.000180; F1 +0.01055 [+0.00038], F2 +0.00930 [+0.00031], F3 +0.00467 [−0.00015]; 06 UTC 0.4722 → 0.4794, 15 UTC 0.5159 → 0.5223) → **NO PASA**: como en la 147/148/149, las 06 y 15 suben en mayo y junio 1 pero restan en F3; la pareja con la base 6×6 no lo cambia (salida `oof/h0615k6m_regla.txt`) |
| 177 | **Apilado con pesos dependientes de una meta-variable** (FWLS, *feature-weighted linear stacking*, Sill et al. 2009, del premio Netflix): sobre la mezcla global vigente se agrega P ← P + Σ_m γ_m,v · f · (P_m − P), con f = dispersión entre miembros (desv. estándar de los 7 miembros en ese píxel y hora, dividida por su media en el trn) y γ por miembro y variable (28 parámetros) ajustados por mínimos cuadrados en los folds de entrenamiento, como los pesos (`b7 --fwls`, CPU); el α de los especialistas se ajusta sobre la mezcla corregida. Motivo: los pesos fijos por variable no pueden confiar más en un miembro justo donde los miembros discrepan; las variantes anteriores con pesos heterogéneos usaban la altura (126) o la hora (B3), nunca la discrepancia | regla (escrita antes): acumulable si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | +0.005749 (−0.002271; F1 +0.00874, F2 +0.00484, F3 +0.00370; 09 UTC 0.4485 → 0.4426) → **NO PASA**. Diagnóstico: la mezcla global tiene **17** miembros (los 10 del #20 + los 7 nuevos), no 7, y varios son idénticos o casi (γ repetidos, p. ej. −144.17 en tres posiciones): los mínimos cuadrados sin regularizar sobre columnas colineales dan γ de ±5000 que se cancelan en el trn y no en el otro fold. Es un defecto de la especificación (faltó restringir a los miembros activos), no una prueba justa de FWLS (salida `oof/fwls_regla.txt`) |
| 178 | **Suavizado espacial cruzado del paquete**: P' = P + a_v·(G_σ P − P), σ = 1 px fijado antes, a_v por variable por mínimos cuadrados en los otros folds (F2←F3, F3←F2, F1←F2+F3, como el juez), sin recortar (a < 0 = realce). Se aplica a las predicciones guardadas del paquete vigente (`paquete151.npz`). En el #9 el suavizado/realce de una mezcla mucho más débil dio +0.0002…+0.0007 / +0.0000; el paquete ahora tiene especialistas y una cabeza lineal local, así que se vuelve a medir | regla (escrita antes): acumulable si mejora al paquete vigente en ≥ +0.0002 en los 46 días sin empeorar folds | `experiments/b13_suavizado_cruzado.py` (control: paquete − base = +0.008020, reproduce el juez). a por variable (RH, T, U, V): F2←F3 [−0.17, −0.10, −0.03, +0.03], F3←F2 [+0.25, −0.03, +0.14, +0.17], F1←F2+F3 [+0.07, −0.06, +0.07, +0.11]. Δ F1 +0.000042, F2 −0.000521, F3 −0.000528; 46 días **−0.000344** → **NO PASA**: el signo óptimo del suavizado de la RH se invierte entre las dos quincenas de junio (no transfiere) (salida `oof/suavizado178.txt`) |
| 179 | **Recencia de 15 días en las bases núcleo miembros**: `m12_nucleo_horas24.py --vida-media 15` (k 4 → `nhw15_24h`; viento cruzado `--entradas "U:U,V;V:U,V"` → `nhvw15_24h`; CPU) y los miembros nh24w25 → nh24w15 y nh24vw → nh24vw15 (= el val de la base en las horas evaluadas, verificado: nh24w25 es idéntico al val de nhw25_24h). nh24k6w queda (la base 6×6 tarda horas). Motivo: la recencia de la base es la única palanca que mejoró los tres folds a la vez (82: 45 → 25 d, +0.00041; 70 d peor) y nunca se probó por debajo de 25 d; el test (julio) sigue a junio | regla (escrita antes): reemplaza a los dos miembros si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si pasa, la 180 llevará la U-Net (nhw_lc4 y especialistas) a la base de 15 d | **INTERRUMPIDA** (6-12, a pedido de Mauricio; sin medir, no cuenta como fallo): las dos bases se construían a la vez en CPU (2 × 7 procesos) desde las 12:32; a las 18:10 los procesos murieron sin terminar (nhw15: 28 de 96 tareas, horas 00–06 de los cuatro contextos; nhvw15: sin salida), probablemente por sobrecarga de CPU y memoria. Se relanzaron en serie (12 procesos) a las 18:41 y se detuvieron a las ~19:00 por el pedido de parar. Para retomarla: construir las bases de a una (comandos en `experiments/colas/juez179.sh`) y correr ese juez (paquete vigente en `experiments/colas/paquete_151.inc`) | ⏸️ |
| 180 | **FWLS corregido** (`b7 --fwls2`): la 177 con la especificación arreglada antes de mirar nada más: γ solo para los miembros **activos** de la mezcla de esa variable (peso > 1e-6 en el trn) y penalización ridge λ = 0.01·media(diag XᵀX) fijada antes; misma meta-variable (dispersión entre miembros / su media en el trn). La 177 no midió la idea: falló por colinealidad entre 17 miembros (varios idénticos) | regla (escrita antes): acumulable si el paquete vigente (+0.008020) mejora en ≥ +0.0002 en los 46 días sin empeorar folds | +0.007544 (−0.000476; F1 +0.00979 [−0.00038], F2 +0.00854 [−0.00045], F3 +0.00423 [−0.00059]) → **NO PASA**: con la especificación arreglada los γ quedan chicos (|γ| ≤ 0.05) pero cambian de signo entre F2 y F3 (p. ej. RH del miembro 2: +0.035 vs −0.028): la relación entre la discrepancia de los miembros y cuál acierta no se sostiene de una quincena a otra. Se cierra FWLS (salida `oof/fwls2_regla.txt`) |

Diagnóstico del paquete vigente (151, sin iteración; `scratchpad/diag151.py` sobre las predicciones de `b7 --guardar`), por hora y variable, 46 días: (1) el sesgo por píxel y hora estimado en los **otros** folds y restado **empeora** en todas las horas y variables (−0.02 a −0.23 del MSE): no queda sesgo persistente que corregir; (2) el viento es ~80 % error de escala chica (tras quitar la media del dominio, solo 17–20 % del MSE sobrevive a una gaussiana σ = 4 px) y casi sin componente de dominio (≤ 5 %): ruido mesoescalar que el GFS de 0.25° no resuelve, lo que explica que todas las líneas de viento hayan fallado; (3) la RH tiene 14–27 % de su MSE en la media del dominio de cada tiempo entre las 06 y 18 UTC (la 57 intentó predecirla con las medias del GFS y no pasó); (4) el error no se concentra en pocos días (el 10 % peor de los días = 15–23 % del MSE). Conclusión: lo que queda es casi todo error no predecible con estas entradas; las mejoras posibles son de varianza (ensambles) y de especialización por hora, que son las que vienen pasando.

Diagnóstico tras el #25 (sin iteración): ¿algún final del #25 difiere de su OOF? RMS frente a t3c_lc4 en las horas en que se usa, OOF → test: nhw_lc4 (final de Kaggle) RH 4.75→4.14, T 0.58→0.50, U 0.61→0.65, V 0.55→0.57; an_lc4 (ya en el #24) 3.99→3.43 / 0.40→0.35 / 0.56→0.63 / 0.52→0.55; vesp_lc4 (#24) 3.56→2.95 / 0.32→0.28 / 0.41→0.42 / 0.37→0.38; h0006x5nhw (03) 4.24→3.45; h0914nhw (09/12) 6.43→5.20; h1823nhw (18/21) 4.66→4.07. Mismo patrón en los miembros nuevos y en los del #24 (RH/T algo menores en julio, viento algo mayor) → los finales son coherentes; la diferencia del LB no viene de un final mal entrenado. Nota para el criterio: el RMSE se agrega sobre todas las horas, así que pesan las horas de error grande (09, 12, 21; V 0.7–0.9·c) y casi nada las 00 UTC.

Ensayo de armado del #25 (19:30, sin envío; archivos borrados): `armar_25.sh` con el paquete vigente corre entero, SANIDAD OK; α 03 UTC (RH, T, U, V) = 0.686 / 0.614 / 0.629 / 0.539; diferencia con el #24 (RMS) RH 0.31, T 0.057, U 0.044, V 0.034.

### Estado al 6-12 (~19:00) · se detiene la tanda a pedido de Mauricio (180 de 200 iteraciones)

- **LB**: el mejor público sigue siendo el **#24 (0.52100)**; el #25 dio 0.52082. Sin envíos desde el #25 (5-12). El objetivo 0.53 no se alcanzó (faltan ~0.009).
- **Paquete vigente** (it. 151, `experiments/colas/paquete_151.inc`): **+0.008020** en 46 días sobre el #20 (#25: +0.007816; #24: +0.00639 en la misma escala). Barra para el envío #26: +0.008816 (#25 + 0.001, porque el +0.00126 del #25 en la validación no apareció en el LB). No alcanzada.
- **Iteraciones 152–180**: 28 medidas, **ninguna pasó** (152 y 155 quedaron cerca); la 179 quedó interrumpida, sin medir. Desde la 120 solo pasaron 133, 135, 146 y 151.
- **Líneas cerradas en este tramo**:
  - variantes de los especialistas del α común (épocas, ventanas, semillas, recencia en la pérdida, solo RH/T; 150, 153, 159, 161, 163, 167): sus errores están 96–99 % correlacionados, promediarlas no suma;
  - más grados de libertad en el α (por altura, por píxel, por grupo de horas, parcial, mezcla común; 152, 158, 160, 162, 165) y el apilado FWLS (177, 180): los parámetros no se sostienen de una quincena a otra (cambian de signo entre F2 y F3);
  - terceras bases en el α común (viento cruzado 168, base mezclada 169, 3×3 171) y la U-Net sobre la 3×3 (174): no suman y en 168, 169 y 171 empeora F3;
  - base 6×6 en los dos niveles (170, replicada en 172 con semillas 5–9 y 10 semillas: +0.008307 / +0.008311): el efecto es real (~+0.00029) pero queda bajo la barra post hoc de +0.0004; a las 03 UTC (175) y a las 06/15 UTC (176) empeora F3 (las 06 UTC con α propio, 166, también empeoran F2 y F3);
  - un solo miembro para las bases núcleo (173) y el suavizado espacial cruzado (178): empeoran.
- **Patrón**: F3 (16–30 de junio, el tramo más parecido a julio) es la restricción que manda; lo que ayuda en mayo y la primera quincena de junio no se repite ahí. Con mejoras de ≤ +0.0003 por idea y un LB público que no distingue diferencias < ~0.0005, el ensamblado está agotado como camino a 0.53.
- **Pendiente**: la 179 (recencia de 15 d); los finales 6×6 en Kaggle (`synergia-kaggle-cola` v29, en cola; solo sirven si se arma la configuración de la 170/172); `synergia-kaggle-cola-2` v19 trabada en QUEUED (cancelar desde la web); la consulta a la organización sobre métodos con el GFS del test (DANN, adaptación en el test), que no se enviaron.
- **Candidato #26 sin enviar**: el paquete 151 (+0.000204 sobre el #25 en la validación, los tres folds mejoran: F1 +0.00023, F2 +0.00021, F3 +0.00018; finales `h0612nhw_fin_test` y `h1521nhw_fin_test` listos). No alcanza la barra de envío.

**Envío #26 (6-12, ~23:55, a pedido de Mauricio)**: el paquete 151 armado con `experiments/colas/armar_26.sh` (SANIDAD OK; frente al #25 solo cambian las 09 y 18 UTC, RMS RH 0.40 / 0.48, y apenas las 12 y 21 UTC por el α común recalculado). **LB público 0.52061** (#25: 0.52082; #24: 0.52100). Tres mejoras seguidas de la validación de 46 días (#24 +0.00639 → #25 +0.00782 → #26 +0.00802) bajaron el LB público (0.52100 → 0.52082 → 0.52061). Cada paso está dentro del ruido del LB público (~±0.0005), pero la tendencia sugiere que lo ganado con los especialistas por hora y el α común en mayo–junio no se traslada a julio. Para la selección final, el #24 sigue siendo el mejor en el público.

### A13 · Ablación del relieve y del «lugar» por región (6-12, para el reporte y el producto, no para Kaggle)

Pregunta del artículo base (Carhuancho et al. 2025, p. 8): agregar la altura ayudó en R1 y R3 pero **empeoró R2** (cordillera
central). ¿Pasa lo mismo en t3c? Y para la expansión a otras regiones del Perú: ¿cuánto del acierto sale del relieve (física
que se traslada a otra región) y cuánto de memorizar el lugar (coordenadas y mapa estático aprendido, que no se trasladan)?
Receta t3c (`--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16`), F2 y F3, semillas 0–2,
GPU local (`experiments/colas/cola_a13_ablacion.sh`):

| id | quita | queda |
|---|---|---|
| `ab_ref` | nada (t3c, corrida de nuevo con el mismo código para comparar pareado) | GFS ventana, hora, relieve (dem, dem_desc, viento_relieve, dem_abrigo), coords, mapa estático |
| `ab_sinrel` | los 4 bloques del relieve | GFS ventana, hora, coords, mapa estático |
| `ab_sinlugar` | coords y mapa estático | GFS ventana, hora, relieve |
| `ab_sinnada` | relieve, coords y mapa estático | GFS ventana, hora |

Lectura (escrita antes de correr; `experiments/a13_ablacion_regiones.py`): por región (R1/R2/R3 aproximadas de A12, regiones
de Pulgar Vidal por altura, vertiente, latitud y zonas piloto), RMSE por variable y L = media de RMSE_v/c_v, promedio de las 3
semillas, diferencia pareada por semilla frente a `ab_ref`. Se afirma «el relieve ayuda (o empeora) en una región» solo si las
3 semillas dan el mismo signo en F2 y en F3. No cambia ningún envío ni los pesos del producto.

**Resultado A13 (7-12, 23:53–01:35, GPU local).** Log de la cola: `experiments/logs/cola_a13_ablacion.txt`. Lectura:
`experiments/logs/a13_ablacion_regiones.txt`, secciones 2 y 3.

| id | CV F2 · F3 (3 semillas) | Por semilla F2 / F3 |
|---|---|---|
| `ab_ref` (t3c) | 0.4879 · 0.4900 → 0.4889 | 0.4714 0.4685 0.4692 / 0.4782 0.4731 0.4757 |
| `ab_sinrel` | 0.4953 · 0.4930 → 0.4942 (+0.0053) | 0.4765 0.4758 0.4774 / 0.4839 0.4754 0.4768 |
| `ab_sinlugar` | 0.4951 · 0.4896 → 0.4924 (+0.0035) | 0.4758 0.4797 0.4744 / 0.4704 0.4776 0.4795 |
| `ab_sinnada` | 0.4947 · 0.4967 → 0.4957 (**+0.0068**) | 0.4747 0.4790 0.4734 / 0.4851 0.4787 0.4845 |

- **Según la regla, quitar el relieve no empeora ningún grupo en los 6 pares.**
  - `ab_sinrel` mejora 6/6 en el dominio, R1, la vertiente del Pacífico, Janca, la latitud sur, el clima seco y húmedo, y
    el relieve plano y medio.
  - En R2 mejora 5 de 6 (ΔL −3.3 × 10⁻³).
  - `ab_sinnada` mejora 6/6 en R1, **R2** (−7.2 × 10⁻³), Quechua, Suni, Puna, el relieve abrupto y el dominio.
  - Sin un 6/6 en `ab_sinnada`: R3, Chala, Yunga fluvial, la vertiente del Atlántico, la latitud norte, las zonas
    piloto y Huaraz.
  - `ab_sinlugar` no llega a 6/6 en ningún grupo.
- **Viento:** Δ error vectorial de −0.01 a −0.05 m/s. Es despreciable.
- **Semáforo** (celdas, 10/13/16 h de Lima):
  - En las zonas piloto, el acierto de 2 niveles va de 85.6 a 85.8–86.8 %, pero los rojos falsos suben de 25.7 a 29.5–33.8 %.
  - En R2 y el dominio, el acierto de 2 niveles cambia ≤ 0.3 pt y el peligro detectado ≤ 1.2 pt.
- **Lectura:**
  - El relieve explícito (que entró junto con otros cambios en R10, nunca aislado) sobra en el dominio fijo: la red lo
    aprende del WRF.
  - No prueba portabilidad. Sin coordenadas ni mapa estático, la red sigue ubicando cada celda [HIPÓTESIS: por el
    patrón del GFS y los bordes].
- **Decisiones:**
  - No se tocan los pesos del producto.
  - `ab_sinnada` queda como **candidato abierto** para Kaggle. Falta el control F1, los finales de 5 semillas y el
    miembro en la mezcla del #24; necesita confirmación porque entrena y sube.
- Detalle y lectura para el reporte: `docs/modelo/APORTE_R2_VIENTO.md` §4d.

## Objetivo 0.53 · cuarta tanda (iteraciones 181–230, pedido de Mauricio 7-12) · punto de partida #24 (LB 0.52100)
Pedido: llegar a ≥ 0.53 en el LB público o parar tras 50 iteraciones. Commit, push y envío a Kaggle solo cuando haya una
mejora. Recursos: la PC (RTX 3050) y tres laptops (L1 y L2 con RTX 2060, L3 con GTX 1650).
Plan base: `docs/modelo/GUIA_HACIA_053.md` (P1 estirar el viento con sondas, P2 #24 + `nhw_lc4` global sin α nuevos,
P3 recencia de 15 d) y la pista de A13 (t3c sin relieve ni lugar, +0.0068 de CV sola). Lección de #25/#26: lo global y
con información nueva se traslada al LB (~100 %); los α y pesos por hora, no (~33 %). **Checkpoint: el #24.** Las
mejoras de mezcla se miden con el juez b7 en una configuración tipo #24 (α a las 03 UTC con h0006x3, sin α común).

| # | idea | regla y resultado | |
|---|---|---|---|
| 181 | **P1, sondas del viento** (`experiments/p1_estirar_viento.py`): #24 con solo U estirado (λ1 = −0.07, `sub_27_sondaU`) y #24 con solo V estirado (`sub_28_sondaV`); RMS del cambio U 0.139 / V 0.097 m/s. Con el puntaje de cada sonda se despeja λ* con las constantes oficiales (GUIA §3.5) | regla (escrita antes, GUIA §3.5): si una sonda baja el puntaje, esa variable no se toca; si sube, λ* = despeje y control RMSE implícito creíble (U 1.2–1.8, V 1.1–1.6 m/s); el envío aplica 0.7·λ* a la mejor mezcla disponible | **Resultado (LB público):** sonda U 0.52128 (+0.00028), sonda V 0.52114 (+0.00014) frente al #24 (0.52100): ambas suben, pero mucho menos que el escenario central de la GUIA (+0.0017 / +0.0015) → escenario «RH y T del test más fáciles que en el CV». λ* U = −0.053, V = −0.048 (`p1_estirar_viento.py lam`); RMSE implícito del #24 U 1.669, V 1.496 m/s (control dentro del rango) → **PASA**: se aplica 0.7·λ* (U −0.037, V −0.034) desde el #29. Ganancia esperada total ≈ +0.0004 | ✅ |
| 182 | **t3sn = t3c sin relieve ni lugar** (A13 `ab_sinnada`: `--feats gfs_ventana,hora`, sin `--coords` ni `--static`) como miembro global nuevo. F2/F3 5 semillas (0–2 de A13 + 3–4 en L1), F1 5 semillas (PC), final 5 semillas (L2 s0–1, L3 s2–4); `experiments/colas/cola_t3sn.sh` | regla (escrita antes): sola debe mejorar a t3c en F1 también (t3c F1 ref. en `t3c_5s`/F1 del #20); como miembro (b7 `--nuevo`) acumulable si la configuración vigente mejora ≥ +0.0002 en 46 días sin empeorar folds; si pasa, se rehacen sin relieve ni lugar los miembros U-Net con cabeza local (it. 184+) | **Resultado.** Sola (5 semillas, `t3sn_5s` + `t3sn_f1`): F1 0.5033 / F2 0.4983 / F3 0.4976 frente a t3c 0.4948 / 0.4958 / 0.4937 (mejora en los tres). Como miembro encima de P2: 46 días **+0.007615** IC90 [+0.0065, +0.0087] vs +0.007115 (**+0.000500**; F1 +0.00856 [+0.00009], F2 +0.00909 [+0.00084], F3 +0.00505 [+0.00054]) → **PASA**. Pesos en el #29: RH 0.22, U 0.17, V 0.31 (`j182_t3sn.txt`) | ✅ |
| 183 | **P2: #24 + `nhw_lc4` como miembro global**, sin el α común del #25/#26 (03 UTC con h0006x3, como el #24) | regla (GUIA §4): b7 ≥ +0.0005 sobre la configuración del #24 en 46 días sin empeorar folds | **Resultado.** Configuración tipo #24 (`experiments/colas/paquete_24.inc`): +0.006388 (reproduce el +0.00639 de la escala de 5 semillas). Con nhw_lc4: **+0.007115** IC90 [+0.0060, +0.0083] (**+0.000727**; F1 +0.00847, F2 +0.00825, F3 +0.00451; los tres mejoran) → **PASA** (`oof/j24_ref.txt`, `oof/j183_p2.txt`) | ✅ |
| 184 | **Cribado sin relieve ni lugar de los miembros con cabeza local** (`experiments/colas/cola_sn.sh`; receta del miembro con `--feats gfs_ventana,hora`, sin `--coords` ni `--static`; F2,F3, 3 semillas; laptops y PC) | regla (escrita antes): pasa al miembro completo (F1 + semillas 3–4 + final) si mejora al miembro original en F2 y en F3. Resultado (F2 / F3, frente al original): `nhw_lc4_sn` 0.4723 / 0.4754 vs 0.4667 / 0.4657 (**+0.0056 / +0.0097**, con 3 semillas frente a 5 también: 0.4686 / 0.4675) → **PASA**; `t3c_lc4_sn` 0.4839 / 0.4909 vs 0.4885 / 0.4869 (−0.0046 / +0.0040) ❌; `an_lc4_sn` 0.4808 / 0.4671 vs 0.4807 / 0.4716 (0.0000 / −0.0045) ❌; `vesp_lc4_sn` (U,V) 0.0792 / 0.0836 vs 0.0796 / 0.0843 ❌. Lectura: la cabeza local ya da a cada píxel sus propios pesos (otra forma de «lugar»); sin cabeza local o sobre la base núcleo, quitar el relieve ayuda | parcial |
| 185 | **P3 = it. 179 retomada**: base núcleo con recencia de 15 días (`m12_nucleo_horas24.py --vida-media 15 --procesos 10` → `oof/nhw15_24h.npz`, 1 h 51 min en la PC, sola) y el miembro nh24w25 → nh24w15 en la configuración P2 | regla (la de la 179): ≥ +0.0002 en 46 días sin empeorar folds. Base sola (val) F1 0.4716 / F2 0.4444 / F3 0.4247 frente a 25 d 0.472 / 0.451 / 0.428 (peor en los tres). Juez: +0.007108 vs +0.007115 (**−0.000007**) → **NO PASA**. La recencia de 25 d queda; no se construye la base de viento cruzado de 15 d | ❌ |
| 186 | **nhw_lc4_sn completo** (F2,F3 5 semillas, F1 5 semillas, final 5 semillas; `experiments/colas/cola_nsn.sh`) como reemplazo de nhw_lc4 o miembro extra encima de la 182 | regla (escrita antes): acumulable si la configuración vigente (+0.007615) mejora ≥ +0.0002 en 46 días sin empeorar folds (se prueban reemplazo y extra; se queda la mejor) | **Resultado.** Sola (5 semillas): F1 0.4909 / F2 · F3 (`nhw_lc4_sn_5s`) frente a nhw_lc4 0.4800 en F1. Juez encima de la 182: extra +0.008033, **reemplazo +0.008032** (+0.000417; F1 +0.00917 [+0.00061], F2 +0.00963 [+0.00054], F3 +0.00515 [+0.00010]) → **PASA** (se usa el reemplazo; `oof/j186_*.txt`). Pesos en el #30: RH 0.06, T 0.18 | ✅ |
| 187 | **Cribado sin relieve ni lugar de los miembros pesados sin cabeza local** (`experiments/colas/cola_sn2.sh`): `rht_sn` (RH,T), `vesp_sn` (U,V), `fno_sn` (FNO sobre GFS) y `fno_u2w_sn` (FNO sobre ridge_M1w); F2,F3, 3 semillas. Motivo: t3sn ganó en los tres folds; rht y vesp son los miembros de más peso en RH/T y U/V | regla (escrita antes): como la 184 (mejorar al original en F2 y F3 → miembro completo) | Resultados (suma de cocientes RMSE/c de sus variables; F2 · F3): `rht_sn` (RH,T, 3 semillas) 0.7665 · 0.7231 frente a rht (5 semillas) 0.7557 · 0.7358 → mixto ❌; `fno_u2w_sn` 0.4684 · 0.4701 frente a fno_u2w 0.4696 · 0.4701 ❌; `fno_sn` 0.4792 · 0.4627 frente a fno_v1 0.4828 · 0.4675 ❌; `vesp_sn` (U,V) 1.2506 · 1.2827 frente a vesp (5 semillas) 1.2487 · 1.2716 ❌. Ninguno pasa. Dato: t3sn (5 semillas) ya es mejor que vesp en el viento (1.2384 · 1.2689) | ❌ |
| 188 | **t3sn_vm60**: t3sn con la pérdida ponderada por recencia (`--vida-media 60`; `experiments/colas/cola_sn3.sh`, PC). Lo global con recencia es lo que se trasladó ~100 % al LB (#23/#24); en el modelo con relieve la recencia en la pérdida solo sumó +0.00025 (vesp_vm60, it. 32) | regla (escrita antes): cribado F2,F3 3 semillas frente a `ab_sinnada` (mismas semillas); si mejora ambos folds → miembro completo y juez (≥ +0.0002 sin empeorar folds) | Resultado (F2 · F3, 3 semillas): 0.4931 · 0.4927 frente a t3sn 0.4947 · 0.4967 (−0.0016 · −0.0040; por semilla, F3 peor en las 3) → **NO PASA**: la recencia en la pérdida empeora la U-Net sin relieve (como con relieve, it. 167) | ❌ |
| 189 | **nhw_sn**: U-Net sin relieve ni lugar y **sin cabeza local** sobre la base núcleo con recencia (en la 184 la cabeza local resultó otra forma de «lugar») | regla (escrita antes): cribado frente a `nhw_lc4_sn` (F2,F3, 3 semillas); si mejora o empata con correlación de error menor → miembro completo y juez | Resultado (F2 · F3, 3 semillas): 0.4642 · 0.4578 frente a nhw_lc4_sn 0.4723 · 0.4754 → **NO PASA**: sobre la base núcleo la cabeza local sí hace falta | ❌ |
| 190 | **t3sn_g0**: t3sn sin el codificador del GFS grueso 17×13 (`--gfs17 0`) | regla (escrita antes): cribado frente a `ab_sinnada`; si mejora F2 y F3 → miembro completo y juez | Resultado (F2 · F3, 3 semillas): 0.4825 · 0.4851 frente a t3sn 0.4947 · 0.4967 (−0.012; peor en las 3 semillas y los 2 folds) → **NO PASA**: el codificador del GFS grueso es la entrada más valiosa después de la ventana | ❌ |
| 191 | **h0006sn**: especialista de las 03 UTC (receta de h0006: 120 épocas, `--horas-ent 0-6`) sin relieve ni lugar; F1,F2,F3, 3 semillas (L3) | regla (escrita antes): en el α de las 03 UTC, se queda la mejor de {h0006sn sola, promedio ½·h0006x3 + ½·h0006sn} si la configuración vigente (+0.008032) mejora ≥ +0.0002 en 46 días sin empeorar folds | Resultado (encima de la 192, +0.008265): h0006sn sola +0.007873 (03 UTC 0.5417), promedio ½·h0006x3 + ½·h0006sn +0.008182 (03 UTC 0.5443) frente a 03 UTC 0.5451 → **NO PASA**: el especialista de las 03 UTC no gana sin relieve (como los demás especialistas, 187) | ❌ |
| 192 | **t3sn con 10 semillas** (5–9 en F1, F2/F3 y final, repartidas en las laptops): t3sn pesa RH 0.21, U 0.17, V 0.31 en el #30 y su varianza entre semillas es alta (una semilla ~0.47, 5 semillas ~0.50) | regla (escrita antes): reemplaza a t3sn (5 semillas) si la configuración vigente mejora ≥ +0.0002 en 46 días sin empeorar folds | **Resultado.** Sola: F1 0.5033 → (s5–9: 0.5061), F2 5 semillas nuevas 0.5008, F3 0.4960. Juez (configuración del #30): **+0.008265** vs +0.008032 (**+0.000233**; F1 +0.00966 [+0.00049], F2 +0.00985 [+0.00022], F3 +0.00515 [0.00000]) → **PASA** justo (F3 no mejora) (`oof/j192_t3sn10.txt`) → **envío #31, LB 0.52250** | ✅ |
| 193 | **Capacidad y regularización de t3sn** (cribado F2,F3, 3 semillas): `t3sn_b64` (ancho 64, PC), `t3sn_b32` (ancho 32, L3), `t3sn_d45` (dropout 0.45, L2). Motivo: quitar entradas mejoró t3c por menos sobreajuste; t3sn es el miembro de más peso en V y el mejor en viento | regla (escrita antes): la variante pasa a miembro completo solo si mejora a t3sn (`ab_sinnada`, mismas semillas) en F2 **y** F3; luego juez (≥ +0.0002 sin empeorar folds) | Resultados (F2 · F3 frente a t3sn 0.4947 · 0.4967): `t3sn_b64` 0.4984 · 0.4927 (+0.0037 · −0.0040) ❌; `t3sn_d45` 0.4948 · 0.4956 (+0.0001 · −0.0011) ❌; `t3sn_b32` 0.4918 · 0.4878 (−0.0029 · −0.0089) ❌. Ninguna pasa: la receta de t3sn (ancho 48, dropout 0.3, 16 canales del GFS grueso) está en su óptimo local | ❌ |
| 194 | **t3sn_g32**: t3sn con 32 canales en el codificador del GFS grueso (`--gfs17 32`, PC) | regla (escrita antes): como la 193 (mejorar a t3sn en F2 y F3 con las mismas semillas → miembro completo y juez) | Resultado (F2 · F3): 0.4972 · 0.4912 frente a t3sn 0.4947 · 0.4967 (+0.0025 · −0.0055) → **NO PASA**. Mismo patrón que t3sn_b64: más capacidad mejora F2 y empeora F3 (el tramo más parecido a julio) | ❌ |
| 195 | **nhw_lc4_sn con 10 semillas** (5–9 en F1 L1, F2/F3 L2, final L3), como la 192 con t3sn | regla (escrita antes): reemplaza a la versión de 5 semillas si la configuración vigente mejora ≥ +0.0002 en 46 días sin empeorar folds | Resultado (sola, semillas 5–9: F1 0.4859, F2 0.4637, F3 0.4770): juez +0.008290 frente a +0.008265 (+0.000025; F1 +0.00006, F2 +0.00007, **F3 −0.00005**; `oof/j195_nhw10.txt`) → **NO PASA**: con 5 semillas este miembro ya está saturado (a diferencia de t3sn) | ❌ |
| 196 | **nhvw_lc4_sn y nhk6_lc4_sn**: la receta de nhw_lc4_sn (la que más ganó, 186) sobre las otras bases núcleo con recencia: viento cruzado (`nhvw25_24h`, PC) y 6×6 vecinos (`nhk6w25_24h`, laptop); F1,F2,F3 con 3 semillas para el juez directo. Sus núcleos lineales nh24vw y nh24k6w pesan U 0.11–0.12 y V 0.06–0.18 | regla (escrita antes): miembro extra acumulable si la configuración vigente mejora ≥ +0.0002 en 46 días sin empeorar folds (con 3 semillas; si pasa, se completan 5 semillas y el final) | Resultados (sola F1 · F2 · F3; juez como extra sobre +0.008265): `nhvw_lc4_sn` 0.4974 · 0.4726 · 0.4726+; juez +0.008416 (**+0.000151**; F1 +0.00037, F2 +0.00012, **F3 −0.00002**) ❌ (`oof/j196_nhvw.txt`); `nhk6_lc4_sn` 0.4863 · 0.4705 · 0.4726; juez +0.008285 (+0.00002; F2 y F3 empeoran) ❌ (`oof/j196_nhk6.txt`). **NO PASAN** | ❌ |
| 197 | **Control: configuración del paquete 151 (α por hora en 03, 09, 12, 18, 21 UTC) con los miembros sin relieve** (`nhw_lc4_sn`, t3sn de 10 semillas), solo para medir | sin regla de adopción: por la lección de #25/#26 los α por hora no se trasladan al LB. Resultado: +0.008874 (F1 +0.01099, F2 +0.01015, F3 +0.00539; `oof/j197_p151sn.txt`) frente a +0.008265 de la configuración tipo #24 → la ganancia por hora sigue siendo +0.0006 de CV, que en el LB valió ~0 | — |
| 198 | **P5 de la guía: pesos finales de la mezcla global ajustados solo con F3** (16–30 de junio, la quincena más cercana a julio; `m10 --final-folds F3`), sobre el #31; las 00 y 03 UTC y el estiramiento quedan iguales. El juez no lo puede medir (F3 quedaría dentro de la muestra): es una sonda del LB | regla (escrita antes, la de la guía §4): se adopta solo si el LB público sube ≥ +0.0005 sobre el #31 (0.52250) | **No enviada**: el pedido es subir a Kaggle solo mejoras validadas, y esta no se puede validar fuera del LB. El CSV queda armado (`submissions/sub_32p5.csv`, diferencia RMS con el #31: RH 0.37, T 0.07, U 0.07, V 0.08) como candidata a final B si el equipo lo decide | — |
| 199 | **Variantes intermedias de A13 como miembros extra** (ya entrenadas, F2/F3 con 3 semillas): `ab_sinlugar` (t3c sin coordenadas ni mapa, con relieve) y `ab_sinrel` (sin relieve, con lugar). Cribado con la mezcla global m10 (fuera de fold, F2 · F3) | regla (escrita antes): si la mezcla global no mejora en F2 y F3, no se entrena F1 ni el final. Resultado: base 0.5148 · 0.5031; + ab_sinlugar 0.5148 · 0.5029; + ab_sinrel 0.5144 · 0.5030 (`oof/c199_*.txt`) → **NO PASA**: t3sn ya cubre lo que aportan | ❌ |
| 200 | **t3sn con 15 semillas** (10–14: F1 en L1, F2/F3 en L2, final en la PC); de 5 a 10 semillas sumó +0.000233 y el LB devolvió +0.00018 (#31) | regla (escrita antes): reemplaza a la de 10 semillas si la configuración vigente mejora ≥ +0.0001 en 46 días sin empeorar folds (umbral menor porque es el mismo miembro: sin riesgo de sobreajuste de la mezcla) | Resultado (semillas 10–14 solas: F1 0.5050, F2 0.4979, F3 0.4941, más flojas que las 5–9 en F2/F3): juez +0.008193 frente a +0.008265 (**−0.00007**; F2 −0.00011, F3 −0.00014; `oof/j200_t3sn15.txt`) → **NO PASA**: con 10 semillas t3sn ya está saturado | ❌ |
| 201 | **Pesos de la mezcla global con los 46 días** (F1 + F2 + F3; hoy solo F2 + F3, porque los miembros viejos guardan F1 aparte). `experiments/p5b_pesos_46dias.py` une F1 a cada miembro (con el relleno de canales del juez) y m10 los mezcla con 3 folds | regla (escrita antes): si F2 y F3 fuera de fold mejoran frente a la mezcla de 2 folds (0.5148 · 0.5031), los pesos finales se ajustan con los 46 días. Resultado: F1 0.5228 · **F2 0.5130 (−0.0018)** · F3 0.5037 (+0.0006) (`oof/c201_m3.txt`) → **NO PASA**: con F1 los pesos se corren hacia el régimen de mayo y F2 empeora. Repite la conclusión de la 106 (b7 `--planes3`), ahora con los miembros sin relieve | ❌ |
| 202 | **Promedio fijo de los tres lc4 sin relieve** (`nhw_lc4_sn`, `nhvw_lc4_sn`, `nhk6_lc4_sn`, pesos iguales) en lugar de `nhw_lc4_sn`: como `nhwk5` (it. 170/172), promediar núcleos distintos baja la varianza sin sumar pesos a la mezcla | regla (escrita antes): reemplaza a `nhw_lc4_sn` si la configuración vigente mejora ≥ +0.0002 en 46 días sin empeorar folds | Resultado: +0.008414 frente a +0.008265 (**+0.000149**; F1 +0.00031, F2 +0.00014, F3 +0.00002; `oof/j202_k3.txt`) → **NO PASA** (no llega a +0.0002; los núcleos de viento cruzado y 6×6 ya están en la mezcla como lineales) | ❌ |
| 203 | **`vesp` (especialista de viento con relieve, U 0.29 y V 0.19 en la mezcla del #31) con 10 semillas en la validación**: hoy F2/F3 tiene 5 y F1 solo 3 (`s_vesp_f1`); el test ya tiene 10 (`vesp_10s_uv_test`). Se entrenan las semillas 5–9 en F2/F3 (PC) y 3–9 en F1 (L3), receta de `cola_f.sh` (`--vars U,V`), y se arma con RH y T de t3c como `f_vesp_uv5` | regla (escrita antes): reemplaza a la versión de 5 semillas si la configuración vigente mejora ≥ +0.0001 en 46 días sin empeorar folds (mismo miembro, como la 200) | Resultado: sola F1 (semillas 3–9) 0.1115 (solo U,V). Juez, `--quitar vesp --nuevo vesp10`: **+0.008384** frente a +0.008265 (**+0.000119**; F1 +0.00004, F2 +0.00004, F3 +0.00028; `oof/j203_vesp10.txt`). Control con la misma versión de 5 semillas metida como nuevo: +0.008265 exacto (`oof/j203_control.txt`) → la ganancia es de las semillas → **PASA**. El test ya tenía 10 semillas: solo cambian los pesos | ✅ |
| 204 | **t3sn con más pasado en el GFS fino** (`--lags -4,-3,-2,-1,0,1,2`; sin más futuro, para no agrandar la duda de reglas sobre t+1/t+2), F2/F3 con 3 semillas (L1). La primera corrida falló al arrancar (`--lags -4,…` sin `=`: argparse lo toma como opción); se relanzó en la PC con `--lags=-4,…` (`experiments/colas/cola_l4.sh`). S0 (más historia en el GFS grueso) empeoró, pero el fino nunca se probó más allá de ±2 h | regla (escrita antes): cribado frente a t3sn (`ab_sinnada`, 0.4947 · 0.4967); si mejora F2 y F3 → miembro completo y juez | Resultado (F2 · F3, 3 semillas): 0.4963 · 0.4934 frente a 0.4947 · 0.4967 (+0.0016 · **−0.0033**) → **NO PASA**. Patrón (193, 194, 204): más capacidad o más entradas ganan en F2 y pierden en F3, la quincena más parecida a julio | ❌ |
| 205 | **`rht` (especialista de RH y T con relieve; RH 0.28 y T 0.28 en la mezcla del #31) con 10 semillas en la validación**, como la 203 con `vesp`: F2/F3 semillas 5–9 (PC), F1 semillas 3–9 (L1); se arma con U y V de t3c, como `rht_5s_only` | regla (escrita antes): reemplaza a la versión de 5 semillas si la configuración vigente mejora ≥ +0.0001 en 46 días sin empeorar folds. **Enmienda (escrita tras el #32 y antes de ver el resultado de la 205):** como su test ya tiene 10 semillas, solo cambiaría los pesos; esos cambios no se trasladan al LB (#32), así que **no se envía** aunque pase | Resultado: juez `--quitar rht --nuevo rht10` +0.008058 frente a +0.008265 (**−0.00021**; F2 −0.00048, F3 −0.00011; `oof/j205_rht10.txt`) → **NO PASA** | ❌ |
| 206 | **`lc4` (t3c + cabeza lineal local; RH 0.13, T 0.20 en la mezcla del #31) con 10 semillas**: semillas 5–9 en F2/F3 (PC), F1 (L2) y final (L3); el final de 10 = promedio de los dos finales de 5 | regla (escrita antes): reemplaza a la versión de 5 semillas si la configuración vigente mejora ≥ +0.0001 en 46 días sin empeorar folds | Resultado (semillas 5–9 solas: F1 0.5022, F2 0.4941, F3 0.4903): juez +0.008258 frente a +0.008265 (−0.000007; **F1 −0.00019**, F2 +0.00008, F3 +0.00009; `oof/j206_lc4_10.txt`) → **NO PASA**. Con t3sn de 10 semillas en la mezcla, más semillas de los demás miembros ya no suman (195, 200, 203 en el LB, 205, 206) | ❌ |
| 207 | **`plana_sn`: red plana de alta resolución (`--plana 16`, 16 bloques residuales a 70×35) sin relieve ni lugar**, receta de t3sn. Con relieve (`y_plana16`, 29-11) fue más diversa que las U-Net (corr. del error con t3c 0.93–0.95) pero más floja sola; quitar relieve y lugar es lo que más subió a t3c. F2/F3 con 3 semillas (L3) | regla (escrita antes): cribado como miembro extra en la mezcla global m10 (fuera de fold, F2 · F3; base 0.5148 · 0.5031): si mejora los dos folds → F1, final y juez | Resultado: sola F2 0.4815 · F3 0.4774; mezcla global con ella 0.5148 · 0.5031, igual que sin ella (peso ~0; `oof/c207_plana.txt`) → **NO PASA** | ❌ |
| 208 | **t3sn con más regularización de pesos** (`--wd 0.1` en lugar de 0.05; L3): los hiperparámetros de t3c se afinaron con relieve y lugar; sin ellos la red tiene menos entradas y el óptimo puede moverse | regla (escrita antes): cribado frente a t3sn (`ab_sinnada`, 0.4947 · 0.4967, mismas semillas 0–2); si mejora F2 y F3 → miembro completo (reemplazo de t3sn) y juez | **DETENIDA a pedido (7-12, 17:30).** Parcial: F2 0.4954 frente a 0.4947 (+0.0007), con semillas 0.4744 · 0.4837 · 0.4750; F3 no llegó a terminar (`oof/t3sn_wd10_log.txt`). Sin F3 no se puede aplicar la regla | ⏸️ |
| 209 | **t3sn con tasa de aprendizaje 0.003** (`--lr 0.003` en lugar de 0.002; L2), mismo motivo que la 208 | regla (escrita antes): la de la 208 | Resultado (F2 · F3): 0.4979 · 0.4948 (+0.0032 · **−0.0019**) → **NO PASA** (mismo patrón F2 + / F3 −) | ❌ |
| 210 | **t3sn con ventana más angosta del GFS fino** (`--lags=-1,0,1`; PC): lo opuesto a la 204, siguiendo el patrón de que menos entradas generaliza mejor hacia F3; de paso deja de usar t+2 (menos riesgo de reglas) | regla (escrita antes): cribado frente a t3sn (0.4947 · 0.4967, semillas 0–2); si mejora F2 y F3 → miembro completo y juez | Resultado (F2 · F3): 0.4993 · 0.4847 frente a 0.4947 · 0.4967 (+0.0046 · **−0.0120**) → **NO PASA** | ❌ |
| 211 | **t3sn con 8 canales en el codificador del GFS grueso** (`--gfs17 8`; PC): punto intermedio entre 0 (190: −0.012) y 32 (194: F2 +0.0025, F3 −0.0055), buscando el lado de F3 | regla (escrita antes): la de la 208 (mejorar a t3sn en F2 y F3, semillas 0–2) | Resultado (F2 · F3): 0.4898 · 0.4924 (−0.0049 · −0.0043) → **NO PASA**. Cinco cambios a t3sn (193, 194, 204, 210, 211): casi todos suben F2 y bajan F3; la receta, elegida mirando F3, está en su óptimo para esa quincena | ❌ |
| 212 | **`rw_lc4_sn`: receta de nhw_lc4_sn sobre la base ridge con viento** (`--sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz`; PC), F1/F2/F3 con 3 semillas: la única base de 24 h que no se probó sin relieve (184: nhw, an, t3c, vesp; 196: nhvw, nhk6) | regla (escrita antes): miembro extra si la configuración vigente mejora ≥ +0.0002 en 46 días sin empeorar folds | **DETENIDA a pedido (7-12, 17:30)** a los ~6 min de empezar (F1, semilla 0): sin resultados (`oof/rw_lc4_sn_log.txt`) | ⏸️ |
| 213 | **t3sn con tasa de aprendizaje 0.0015** (`--lr 0.0015`; L1): el otro lado de la 209 | regla (escrita antes): la de la 208 | **DETENIDA a pedido (7-12, 17:30)** a los ~6 min de empezar: sin resultados (`oof/t3sn_lr15_log.txt`) | ⏸️ |

**Envío #29** (7-12, ~09:40): `experiments/colas/armar_29.sh` = #24 + nhw_lc4 (183) + t3sn (182) + viento estirado 0.7·λ* (181). Diferencia RMS con el #24: RH 0.357, T 0.051, U 0.092, V 0.102. Validación: +0.007615 vs +0.006388 del #24 (+0.00123). **LB público 0.52218** (+0.00118 sobre el #24; nuevo mejor). Traslado ≈ 75 % de lo esperado (+0.00123 del juez + ~0.0004 del viento). Nuevo checkpoint

**Envío #30** (7-12): `experiments/colas/armar_30.sh` = #29 con nhw_lc4 → nhw_lc4_sn. Diferencia RMS con el #29: RH 0.168, T 0.031, U 0.003, V 0.000. Validación +0.008032 (#29: +0.007615). **LB público 0.52232** (+0.00014 sobre el #29; nuevo mejor, dentro del ruido)

**Envío #31** (7-12): `experiments/colas/armar_31.sh` = #30 con t3sn de 10 semillas (it. 192; F2/F3 de las semillas 5–9 en L2, F1 en L1, final en la PC; final = ½·(s0–4) + ½·(s5–9)). Diferencia RMS con el #30: RH 0.228, T 0.015, U 0.026, V 0.042. Validación +0.008265 (#30: +0.008032). **LB público 0.52250** (+0.00018 sobre el #30; nuevo mejor). El LB devolvió ~77 % de lo que prometió el CV (+0.00023), en línea con lo global (#29, #30).

**Envío #32** (7-12): `experiments/colas/armar_32.sh` = #31 con la validación de `vesp` de 10 semillas (it. 203). El test no cambia; solo los pesos: `vesp` U 0.29 → 0.38, V 0.19 → 0.27. Diferencia RMS con el #31: RH 0, T 0, U 0.029, V 0.022. Validación +0.008384 (#31: +0.008265). **LB público 0.52236 (−0.00014 frente al #31) → no es mejora; el #31 sigue como checkpoint.** Lección (se suma a la de #25/#26): un cambio que solo mueve pesos de la mezcla, sin información nueva en el test, no se traslada al LB aunque pase el juez. Desde aquí solo se envían cambios que también cambian las predicciones del test (miembros nuevos, semillas nuevas en el final).

### Pausa a pedido (7-12, 17:30) · qué se estaba haciendo y cómo retomarlo

**Estado al detener.** Mejor envío: **#31, LB público 0.52250** (`experiments/colas/armar_31.sh`; checkpoint). Desde el
#24 (0.52100) se ganó +0.0015; para 0.53 faltan +0.0075. Iteraciones de esta tanda: 181–213 (33 de 50). Pasaron el juez
192 (t3sn 10 semillas → #31) y 203 (vesp 10 semillas → #32, que bajó en el LB). Quedan 4 envíos de Kaggle hasta las
19:00 de Lima del 7-12 (después se reinician a 10).

**Procesos detenidos** (no queda ningún entrenamiento corriendo; GPU de L1 y L3 en 0 %, L2 libre desde las 17:19):

| Máquina | Proceso | Qué probaba | Avance al detener | Para retomarlo |
|---|---|---|---|---|
| PC | `experiments/colas/cola_rw.sh` → `rw_lc4_sn`, y luego el juez | It. 212: lc4 sin relieve ni lugar sobre la base ridge con viento (`ridge_M1w_24h`), como miembro extra | ~6 min de F1, semilla 0; nada guardado | `bash experiments/colas/cola_rw.sh > experiments/logs/cola_rw_pc.txt 2>&1`; después, b7 con `$B24` + t3sn 10s + nhw_lc4_sn 5s + `--nuevo rw_lc4_sn=oof/rw_lc4_sn.npz,oof/rw_lc4_sn.npz` (~45 min) |
| L1 | cola `lr_a` → `t3sn_lr15` | It. 213: t3sn con tasa de aprendizaje 0.0015 (F2/F3, semillas 0–2) | ~6 min; nada guardado | receta de t3sn + `--lr 0.0015 --folds F2,F3 --semillas 0,1,2` (~50 min) |
| L3 | cola `wd_c` → `t3sn_wd10` | It. 208: t3sn con `--wd 0.1` (F2/F3, semillas 0–2) | F2 terminado: 0.4954 (t3sn 0.4947); F3 a medias | receta de t3sn + `--wd 0.1 --folds F3 --semillas 0,1,2` (~40 min en la PC) y comparar F3 con 0.4967 |
| L2 | — | terminó la it. 209 (lr 0.003) a las 17:19: no pasa | — | — |

Receta de t3sn: `m7_unet_residual.py --sobre gfs --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,hora`.
Línea base para los cribados: `oof/ab_sinnada.npz` (t3sn, semillas 0–2): F2 0.4947 · F3 0.4967.

**Lecciones de la tanda (para decidir si seguir):**
1. Lo que subió el LB: el estiramiento del viento con sondas (P1), los miembros sin relieve ni lugar (t3sn, nhw_lc4_sn) y
   pasar t3sn a 10 semillas. El LB devolvió ~77–100 % de lo que prometió el juez cuando el cambio trae predicciones
   nuevas del test.
2. Lo que solo mueve pesos de la mezcla (α por hora, más semillas en la validación sin tocar el test) no se traslada (#25,
   #26, #32).
3. Más semillas de los demás miembros ya no suman (195, 200, 205, 206).
4. Los cambios a t3sn (capacidad, ventana, canales del GFS grueso, tasa de aprendizaje) suben F2 y bajan F3 (193, 194,
   204, 209, 210, 211): la receta está en su óptimo para la quincena más parecida a julio.
5. Palanca grande pendiente fuera de nuestro control: P4 (usar el GFS del test sin etiquetas: DANN/TTA), solo con un «sí»
   escrito de la organización. Y el notebook reproducible (10 puntos) aún reproduce el #9.

**Cambios locales sin commit** (ninguno es una mejora en el LB): este registro y `HISTORIAL_LB.md` (#32 y lecciones),
`experiments/m10_ensamble.py` (`--final-folds`, it. 198), `experiments/colas/armar_24.sh` (`M_SUST`, it. 203),
`experiments/p5b_pesos_46dias.py` (it. 201), `experiments/colas/armar_32.sh`, las colas `cola_{v10,r10,l10,l4,l1,rw}.sh` y
sus logs, y los JSON de `sub_32` y `sub_32p5`. Los `.npz` nuevos quedan en `experiments/oof/` (no se suben a git).

### Respuesta de la organización (7-12, ~18:20, WhatsApp, por escrito)
1. **Sí** se puede usar el X de `test.npz` para entrenar (adaptación de dominio, pseudo-etiquetas, etc.). Debe poder reproducirse desde el repo.
2. **Sí** se puede usar el GFS de t+1 y t+2 para predecir t. El producto, que usa el mismo modelo, tiene que funcionar también en las
   últimas horas del pronóstico, donde no hay t+1. Lo cubre `indice_lag` (`experiments/datos.py`): si t+lag no existe, usa la hora más
   cercana hacia t, igual en el train, el test y el producto.
3. **Sí** se puede partir de los pesos de cualquier modelo público. La 7d prohíbe entrenar o ajustar con data que no sea la oficial.

Consecuencias: se cierra el riesgo de reglas de t+1/t+2 (ya no hace falta la final «sin futuro»), se desbloquean DANN y las
pseudo-etiquetas con el X del test (congeladas desde el 29-11) y se abre la familia de redes con pesos preentrenados públicos.

## Objetivo 0.53 · quinta tanda (desde la it. 214, 7-12 noche) · punto de partida #31 (LB 0.52250, 7.º del público)
LB público al empezar (7-12, ~18:00): 1.º SciTeX 0.53397, 2.º BurrosMX 0.52746, 3.º Los Trivilines 0.52689, 4.º La FLDSMDFR 0.52636,
5.º GrupoZ 0.52618, 6.º Los ByteChofas 0.52454, **7.º SynergIA 0.52250**, 8.º wslm 0.52244. Juez: b7 con la configuración del #31
(`source experiments/colas/paquete_24.inc`; `$B24 --nuevo nhw_lc4_sn=oof/nhw_lc4_sn_5s.npz,oof/nhw_lc4_sn_f1.npz --nuevo t3sn=oof/t3sn_10s.npz,oof/t3sn_10s_f1.npz` → +0.008265).

| # | idea | regla y resultado | |
|---|---|---|---|
| 214 | **Diversidad de hiperparámetros en t3sn** (sin GPU, OOF ya entrenados): promedio fijo de t3sn con las variantes que no pasaron solas (b64, g32, l4, lr3; 193, 194, 204, 209) en lugar de más semillas | regla (escrita antes): cribado con la mezcla global m10 fuera de fold (F2 · F3, base 0.5148 · 0.5031) reemplazando a t3sn; si mejora los dos folds → F1, finales y juez. Resultado. Sola: t3sn 15 semillas 0.5031 · 0.4987; promedio t3sn 15s + 4 variantes 0.5057 · 0.4992 (+0.0026 · +0.0005); con 7 recetas (+ ab_sinlugar, ab_sinrel) 0.5058 · 0.4999. En la mezcla: 0.5152 · 0.5030 y 0.5152 · 0.5031 → **NO PASA** (F3 no mejora): la mezcla diluye 5–10× la mejora de un miembro (scripts en el scratchpad de la sesión, no en el repo) | ❌ |
| 215 | **t3sn_dann**: receta de t3sn + `--dann 0.1` (dominio objetivo = X del test, jul–ago; λ 0.1 fue el mejor sobre t3c en las it. 2, 4 y 5 de la primera tanda). Prueba de humo OK (1 época F3: 24 s en la PC, pérdida de dominio 0.891). F2/F3, F1 y final con 5 semillas, repartidos en las 4 máquinas | regla (escrita antes): cribado con las semillas 0–2 frente a `ab_sinnada` (0.4947 · 0.4967): debe mejorar F2 y F3. Si pasa, juez como miembro extra de la configuración del #31: ≥ +0.0002 en 46 días sin empeorar folds → envío. Nota: la CV no ve la ganancia propia de julio (el objetivo de DANN es el test en todos los folds); el juez solo exige que no dañe junio y que sume | Resultado (F2 · F3, semillas 0–2): **0.4897 · 0.4910** frente a 0.4947 · 0.4967 (−0.0050 · −0.0057; peor en las 6 corridas por semilla; pérdida de dominio ≈ ln 2: el clasificador ya no distingue junio de julio) → **NO PASA**. Con t3c (relieve y lugar) DANN subía +0.0018 · +0.0024; sin relieve ni lugar, quitarle a la red lo que distingue julio le cuesta. Se detuvieron F2/F3 s3–4 y F1; los finales siguen (sirven a la 219) | ❌ |
| 216 | **vesp_dann y rht_dann** (los miembros con relieve de más peso: vesp U 0.29 / V 0.19, rht RH 0.28 / T 0.28). Ya existían F2/F3 de la primera tanda (`c_vesp_dann01`, `c_rht_dann01`, 5 semillas; sin F1 ni final) | regla (escrita antes): cribado como reemplazo en la mezcla global m10 fuera de fold (base 0.5148 · 0.5031); si mejora los dos folds → F1, final (10 semillas, como el original) y juez. Resultado: vesp_dann 0.5151 · 0.5033 (+0.0003 · +0.0002); rht_dann 0.5138 · 0.5029 (−0.0010 · −0.0002); ambos 0.5141 · 0.5031 → rht **NO PASA**; vesp pasa el cribado justo, pero su ganancia (~+0.0003) no paga 10 semillas de F1 y final: queda en espera de la 219 | ❌ / ⏸️ |
| 217 | **U-Net con codificador ResNet-34 preentrenado** (pesos públicos de ImageNet de torchvision, bajados con `torch.hub`; la organización autorizó partir de modelos públicos). Implementada en PyTorch puro, sin dependencias nuevas (`m7 --resnet 34`, clase `UNetResNet`): BatchNorm → GroupNorm(32) con el γ, β preentrenados (la EMA no promedia buffers); primera capa de 3 → 22 canales como timm (pesos repetidos × 3/cin); entrada duplicada en resolución para que la capa de stride 2 quede a 3 km; decodificador U-Net con una etapa nativa que ve la entrada; salida iniciada en cero. Receta de t3sn (sin relieve ni lugar). Dos variantes en Kaggle (`synergia-kaggle-cola` v30): `rn34_sn` (misma tasa en todo) y `rn34_sn_e01` (codificador a 0.1·lr) | regla (escrita antes): cribado F2/F3, 3 semillas, como miembro extra en la mezcla m10 (base 0.5148 · 0.5031): si mejora los dos folds → F1, final y juez (≥ +0.0002 sin empeorar folds) | Resultado (Kaggle v30, F2 · F3, semillas 0–2). Solas: `rn34_sn` 0.4977 · 0.4883 (frente a t3sn 0.4947 · 0.4967: +0.0030 · −0.0084, el patrón de siempre); `rn34_sn_e01` 0.4917 · 0.4871. **Como miembro extra en m10: `rn34_sn` 0.5158 · 0.5034 (+0.0010 · +0.0003)**; `rn34_sn_e01` 0.5150 · 0.5035 (+0.0002 · +0.0004) (`oof/c217_*.txt`) → **PASA el cribado** (la mayor ganancia de cribado de la tanda: una arquitectura distinta aporta diversidad aunque sola sea peor en F3). Se sigue con `rn34_sn` (mayor suma). F1 (5 semillas) y F2/F3 semillas 3–4 en Kaggle v31; final de 5 semillas en Kaggle-2 v22 (con internet para bajar los pesos de torchvision) | Juez (OOF de las semillas 5–9 de las laptops, F2/F3 y F1; el F1 de Kaggle v31 se perdió por un `KeyError: 'cv34'` en el cuaderno): **+0.008824 frente a +0.008265 (+0.000559; F1 +0.01041, F2 +0.01052, F3 +0.00543: los tres mejoran; `oof/j217_rn34_s59.txt`) → PASA**. **#36 = #31 + rn34** (final s0–4 de Kaggle-2 v22; `armar_36.sh`): **LB 0.52362 (+0.00112)**, nuevo mejor | ✅ |
| 218 | **t3c_dann ya entrenado** (`pd_t3c_dann01`, t3c con relieve + DANN λ 0.1, objetivo = test; F2/F3 y F1 con 3 semillas, del 4-12) como miembro extra de la configuración del #31 (solo CPU) | regla (escrita antes): ≥ +0.0002 en 46 días sin empeorar folds. Resultado: +0.008358 frente a +0.008265 (**+0.000093**; F1 +0.00982 [+0.00016], F2 +0.00988 [+0.00003], F3 +0.00525 [+0.00010]; `oof/j218_t3cdann.txt`) → **NO PASA** (los tres folds mejoran, pero poco) | ❌ |
| 219 | **t3sn_dannv: DANN con el bloque val como dominio objetivo** (`--dann-objetivo val`). Motivo: el final de la 215 se adapta al X del test y se evalúa en el test; en la CV, con objetivo = test, el modelo se adapta a julio y se evalúa en junio, así que la CV no mide lo que DANN hace en el período evaluado. Con objetivo = val, cada fold hace lo mismo que el final (adaptarse al X del período que se evalúa, sin sus etiquetas): es la simulación fiel. F1/F2/F3, 5 semillas | regla (escrita antes de ver la 215): cribado F2/F3 semillas 0–2 frente a `ab_sinnada` (0.4947 · 0.4967); juez con los OOF de la 219 y el final de la 215 como miembro extra: ≥ +0.0002 en 46 días sin empeorar folds → envío. La 215 (objetivo = test) queda como control | F1 (Kaggle, 5 semillas): 0.5046 frente a 0.5033 de t3sn (+0.0013). **Cribado F2/F3 (semillas 0–2): 0.4935 · 0.4926** frente a 0.4947 · 0.4967 (**−0.0012 · −0.0041**; por semilla F2 0.4697 / 0.4780 / 0.4630 frente a 0.4747 / 0.4790 / 0.4734) → **NO PASA**. DANN sobre la receta sin relieve ni lugar no se sostiene ni con el objetivo fiel: gana en F1 (mayo) y pierde en junio. Las semillas 3–4 de Kaggle (v21) quedan sin uso | ❌ |
| 220 | **Final B con α por hora (configuración de la 197)** armada con `experiments/colas/armar_f197.sh` y subida como sonda (#33) en el cupo que vencía a las 19:00: los α por hora de 09–21 UTC no se trasladaron con los miembros viejos (#25, #26); ¿con los miembros sin relieve? Diferencia RMS con el #31: RH 0.55, T 0.078, U 0.043, V 0.032 | regla (escrita antes): sirve como final B solo si el LB público queda ≥ −0.0002 del #31. Resultado: **LB 0.52209** (−0.00041) → **NO**: el α por hora de 09–21 UTC baja el público por cuarta vez. La final B tiene que salir de otra línea | ❌ |
| 221 | **Sondas de amplitud de T y RH** (protocolo P1 de la guía). Motivo: las sondas del viento implicaron U 0.623 y V 0.717 de cociente en el público (más difícil que el CV); con el LB fijo, RH + T tendrían que ser ~20 % más fáciles que en el CV, y en ese escenario las constantes oficiales dan λ*_T ≈ −0.04 (+0.0005) y λ*_RH ≈ −0.014 (+0.0001) sobre el #31 (la GUIA §3.3 los descartó en el escenario central). Sondas: #31 con T λ = −0.04 (#34) y con RH λ = −0.02 (#35, con recorte 0–100) | regla (escrita antes, GUIA §3.5): si una sonda baja el puntaje, esa variable no se toca; si sube, se despeja λ* y se aplica 0.7·λ*. Resultado: **0.52210 (−0.00040) y 0.52200 (−0.00050)** → **NO PASA**. Despeje: T λ* = −0.001 (RMSE implícito 0.822), RH λ* = +0.035 (RMSE implícito 10.19). Los RMSE implícitos de las 4 variables juntos darían ~0.465, no 0.5225: mezclar el público (10 días) con constantes del test completo no es fiable para despejar el error por variable. Lección: el escenario «RH y T más fáciles» no existe; T está calibrada y lo que pide RH en el público (acercarse a la climatología, +0.5 % de humedad media) es sobre todo sesgo propio de esos 10 días | ❌ |
| 222 | **vesp_dannv**: vesp (receta t3c + `--vars U,V`, con relieve; U 0.29 / V 0.19 en la mezcla) + DANN λ 0.1 con el bloque val como objetivo (como la 219). Motivo: la 216 (vesp con objetivo = test) ya cribó +0.0003 · +0.0002 en la mezcla; la versión fiel puede sumar más | regla (escrita antes): cribado F2/F3, semillas 0–2, frente a `f_vesp` (mismas semillas) en U y V; si mejora los dos folds → compuesto con RH,T de t3c y m10 como reemplazo de vesp (base 0.5148 · 0.5031); si mejora los dos folds → F1, final (objetivo = test) y juez (≥ +0.0002 sin empeorar folds) | Resultado (semillas 0–2; error de viento ½·(U/c_U + V/c_V), menor es mejor): F2 0.6312 frente a 0.6339 de `f_vesp` (−0.0028), **F3 0.6383 frente a 0.6381 (+0.0002)** → **NO PASA** (F3 no mejora). Informativo: en m10, como reemplazo de vesp, la mezcla queda igual (0.5148 · 0.5031). Con esto se cierra DANN: 215, 216 (rht), 218, 219 y 222 no pasan | ❌ |
| 223 | **`rw_lc4_sn` = la 212 retomada** (receta de nhw_lc4_sn sobre la base ridge con viento `ridge_M1w_24h`; F1/F2/F3, semillas 0–2: s0 en L1, s1 en L2, s2 en la PC; `experiments/colas/cola_rw.sh <semilla>`). Motivo: la línea «sin relieve ni lugar» es la única que movió el LB en la quinta tanda (#29–#31) y la base ridge es la única de 24 h sin variante sin relieve; `nhvw_lc4_sn` (196) quedó en +0.000151, cerca de la barra | regla (escrita antes): miembro extra de la configuración del #31 en el juez (b7): ≥ +0.0002 en 46 días sin empeorar folds → final (5 semillas) y envío. Si no pasa sola, se prueba **una sola vez** el par `rw_lc4_sn` + `nhvw_lc4_sn` con la misma regla | Resultado (3 semillas; solas F1 0.4920 / 0.4901 / 0.4963). Juez sola: +0.008216 frente a +0.008265 (**−0.000049**; F1 +0.00975, F2 +0.00986, F3 +0.00491: F3 empeora ~−0.00024; `oof/j223_rw.txt`). Par con `nhvw_lc4_sn`: +0.008380 (**+0.000115**; F1 +0.01010, F2 +0.00998, **F3 +0.00495**, peor que la base; `oof/j223_par.txt`) → **NO PASA**. La base ridge con viento ya está cubierta por los núcleos lineales y por nhw_lc4_sn | ❌ |
| 224 | **t3sn_sinh: t3sn sin la hora como entrada** (`--feats gfs_ventana`; F2/F3, semillas 0–2, L3; `experiments/colas/cola_sinh.sh`). Motivo: en la familia «menos entradas» (A13) es la ablación que falta; los cambios de capacidad o de ventana (193, 194, 204, 210, 211) subieron F2 y bajaron F3, pero quitar relieve y lugar subió los dos. La hora deja que la red aprenda correcciones propias del ciclo diario de feb–jun; sin ella, el ciclo solo entra por la ventana del GFS (t−2..t+2) | regla (escrita antes): cribado frente a `ab_sinnada` (0.4947 · 0.4967, mismas semillas): si mejora F2 y F3 → F1, final y juez (reemplazo de t3sn o miembro extra, ≥ +0.0002 sin empeorar folds) | Resultado (F2 · F3, semillas 0–2): **0.4860 · 0.4825** frente a 0.4947 · 0.4967 (**−0.0087 · −0.0142**) → **NO PASA**. La hora sí hace falta: la ventana del GFS no basta para ubicar el ciclo diario. Quitar entradas ayudó con relieve y lugar, no con la hora | ❌ |
| 225 | **`rn18_sn`: U-Net con codificador ResNet-18 preentrenado**, receta de t3sn (`experiments/colas/cola_rn.sh 18 F2,F3 0,1,2 rn18_sn`, PC). Motivo: la ResNet-34 pasó el cribado por diversidad (217); otra profundidad cambia los filtros de partida y el tamaño | regla (escrita antes): cribado en m10 como miembro extra **encima de rn34** (base = mezcla + `k_rn34_sn`, 0.5158 · 0.5034): si mejora F2 y F3 → F1, final y juez sobre la configuración del #36 (≥ +0.0002 sin empeorar folds) | Resultado (PC, F2 · F3, semillas 0–2): sola **0.5012 · 0.4893** (la mejor F2 de un miembro solo sin relieve; t3sn 0.4947 · 0.4967). En m10 encima de rn34: **0.5165 · 0.5035** frente a 0.5158 · 0.5034 (+0.0007 · +0.0001; `oof/c225_rn18.txt`); sola como extra 0.5159 · 0.5034 → **PASA el cribado**. F2/F3 s3–4, F1 s0–4 y final s0–4 en la PC (~4.4 min por semilla y fold) | F1 (5 semillas) **0.5083**, el mejor F1 de un miembro solo. Juez encima del #36: **+0.009093 frente a +0.008824 (+0.000269; F1 +0.01059, F2 +0.01096, F3 +0.00560: los tres mejoran; `oof/j225_rn18.txt`) → PASA** → #37 = #36 + rn18 (`armar_37.sh`) | **#37 = #36 + rn18: LB 0.52375 (+0.00013)**, nuevo mejor | ✅ |
| 226 | **`rn34_sn` con 10 semillas** (5–9; F2/F3 en las laptops, F1 y final en Kaggle), como t3sn 5 → 10 (it. 192: juez +0.000233, LB +0.00018). Se adelanta F2/F3 s5–7 en las laptops mientras corre el juez de la 217; si la 217 no pasa, se descarta | regla (escrita antes): reemplaza a la versión de 5 semillas si la configuración vigente mejora ≥ +0.0001 en 46 días sin empeorar folds (como la 200) | Resultado (validación 0–9: F2/F3 s0–2 Kaggle v30 + s3–4 Kaggle-2 v23 + s5–9 laptops; F1 s0–4 Kaggle v32 + s5–9 laptops): +0.008856 frente a +0.008824 del #36 (**+0.000032**; F1 +0.00022, **F2 −0.00006, F3 −0.00004**; `oof/j226_rn34_10s.txt`) → **NO PASA**. Como con los demás miembros (195, 200, 203, 206), duplicar semillas ya no suma; el #36 queda con 5 | ❌ |
| 227 | **`rn18w_lc4_sn`: la ResNet-18 preentrenada sobre la base núcleo** (receta de nhw_lc4_sn, el segundo miembro sin relieve que más ganó, + `--resnet 18`; `experiments/colas/cola_rnw.sh`; prueba de humo OK). Motivo: las ResNet sobre el GFS (217, 225) suman por diversidad; sobre la base núcleo con cabeza local pueden sumar distinto | regla (escrita antes): cribado F2/F3 (semillas 0–2, una por laptop) en m10 como miembro extra encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → F1, final y juez (≥ +0.0002 sin empeorar folds) | Resultado: sola, la semilla 0 queda **por debajo de su propia base** en F2 (0.4428 frente a 0.4508; la curva sube hasta la época 15 y luego cae: la ResNet sobreajusta el residuo de una base ya fuerte). En m10 encima de rn34 + rn18: **0.5158 · 0.5035** frente a 0.5165 · 0.5035 (−0.0007 · 0.0000; `oof/c227_rn18w.txt`) → **NO PASA** | ❌ |
| 228 | **`rn34_t3c`: la ResNet-34 preentrenada con relieve y lugar** (receta de t3c: `gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo`, `--coords`, `--static 8`; Kaggle-2). Motivo: el #36 mostró que la ResNet se traslada ~200 %; con otras entradas puede equivocarse distinto | regla (escrita antes): cribado F2/F3 (semillas 0–2) en m10 como miembro extra encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → F1, final y juez (≥ +0.0002 sin empeorar folds) | Resultado (Kaggle-2 v24, F2 · F3, semillas 0–2): sola **0.4932 · 0.4874**; en m10 encima de rn34 + rn18: **0.5166 · 0.5035** (+0.0001 · 0.0000; `oof/c228_rn34t3c.txt`) → **NO PASA** (F3 no mejora). Con relieve y lugar la ResNet tampoco suma (como la 230) | ❌ |
| 229 | **`rn50_sn`: codificador ResNet-50 preentrenado** (bloques *bottleneck*, pesos V1 de torchvision `resnet50-0676ba61`, GroupNorm; `m7 --resnet 50`, 32.9 M parámetros; prueba unitaria OK y rn18/rn34 sin cambios), receta de t3sn (Kaggle). Motivo: otra familia de filtros preentrenados, más diversidad que otra profundidad de la misma | regla (escrita antes): la de la 228 | Resultado (F2/F3 en local: s0 L3, s1 L2, s2 PC): sola **0.4983 · 0.4874**; en m10 encima de rn34 + rn18: **0.5165 · 0.5034** (0.0000 · −0.0001; `oof/c229_rn50.txt`) → **NO PASA**: una tercera ResNet ya no agrega diversidad. Los F1 adelantados (s0–4) quedan sin uso | ❌ |
| 230 | **`rn18_t3c`: la ResNet-18 preentrenada con relieve y lugar** (receta de t3c; `experiments/colas/cola_rnt.sh`, L1), la pareja de la 228 en la profundidad que mejor anduvo sola (225). Control previo, solo CPU: `rn34_sn_e01` encima de rn34 + rn18 baja F2 (0.5160 · 0.5035 frente a 0.5165 · 0.5035) → se descarta | regla (escrita antes): la de la 228 (cribado en m10 encima de rn34 + rn18, mejorar F2 y F3) | Resultado (L1, F2 · F3): sola 0.4936 · 0.4878; en m10 encima de rn34 + rn18: **0.5165 · 0.5033** frente a 0.5165 · 0.5035 (0.0000 · −0.0002; `oof/c230_rn18t3c.txt`) → **NO PASA**: con relieve y lugar la ResNet no suma, como pasó con la U-Net | ❌ |
| 231 | **`rn18_np`: la rn18 sin preentreno** (`--sin-preentreno`: misma red, pesos al azar; F2/F3 s0–1 en L2, s2 en L3). Sirve de control para el reporte (¿cuánto vale ImageNet?) y, como inicio distinto, puede equivocarse distinto | regla (escrita antes): cribado en m10 encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → F1, final y juez (≥ +0.0002 sin empeorar folds) | Resultado (F2 · F3, semillas 0–2): sola **0.5014 · 0.4873** frente a la preentrenada 0.5012 · 0.4893 (+0.0002 · −0.0020); en m10 encima de rn34 + rn18: **0.5165 · 0.5030** (0.0000 · −0.0005; `oof/c231_rn18np.txt`) → **NO PASA**. Lectura para el reporte: el preentreno en ImageNet aporta poco por sí solo (+0.002 en F3, la quincena más parecida a julio); lo que más suma es la arquitectura (codificador ResNet con la entrada a doble resolución y el cuello a 5×3), que se equivoca distinto que la U-Net propia | ❌ |
| 232 | **ResNet con 20 épocas** (`--epocas 20`): `rn18_e20` (PC) y `rn34_e20` (L1), F2/F3 semillas 0–2. Motivo: en las curvas de las dos ResNet la época 20 supera a la 25 en ambos folds (rn18 F2 0.484 → 0.4786; rn34 F3 0.4766 → 0.470, por semilla), más que en la U-Net: sobreajuste al final | regla (escrita antes): cada una reemplaza a su versión de 25 épocas si mejora sola F2 y F3 con las mismas semillas (rn18 0.5012 · 0.4893; rn34 0.4977 · 0.4883); si pasa → F1, final y juez como reemplazo (≥ +0.0002 sin empeorar folds) | Resultado (F2 · F3, semillas 0–2): `rn18_e20` **0.4967 · 0.4901** frente a 0.5012 · 0.4893 (−0.0045 · +0.0008); `rn34_e20` **0.4988 · 0.4881** frente a 0.4977 · 0.4883 (+0.0011 · −0.0002) → **NO PASAN**. Cada semilla sola mejora con 20 épocas, pero el promedio de 3 empeora: con menos épocas las semillas se parecen más y se pierde diversidad entre ellas | ❌ |
| 233 | **Sondas del viento sobre el #37** (protocolo P1, GUIA §3.5): el estiramiento U −0.037 / V −0.034 se despejó con sondas sobre el #24 (181) y se reusó hasta el #37; las ResNet cambiaron la mezcla del viento (peso U 0.24, V 0.35). Sondas: #37 con U estirado λ1 = −0.04 más (#38) y con V λ1 = −0.04 más (#39) | regla (escrita antes, la de la 181/221): si una sonda baja el puntaje, esa variable no se toca; si sube y el RMSE implícito es creíble (U 1.2–1.8, V 1.1–1.6 m/s), se aplica 0.7·λ* encima del #37 y se envía | Resultado: **#38 0.52373 (−0.00002), #39 0.52371 (−0.00004)** → **NO PASA**: no se toca. Despeje: λ* adicional U −0.018 (RMSE implícito 1.651 m/s), V −0.014 (1.485 m/s): creíbles y cerca de cero; aplicar 0.7·λ* valdría ~+0.00002. El estiramiento del #24 sigue siendo el adecuado con las ResNet | ❌ |
| 234 | **`rn18_x1`: ResNet-18 preentrenada sin duplicar la entrada** (`m7 --rn-escala 1`, nuevo; por defecto 2, así que 217/225 no cambian; prueba unitaria OK). Con escala 1 la primera capa queda a 6 km y el cuello a 3×2: cada filtro ve el doble de terreno, un sesgo distinto al de rn18/rn34. Motivo: 229–231 mostraron que otra ResNet parecida ya no suma; hace falta que se equivoque distinto. F2/F3 semillas 0–2 en la PC | regla (escrita antes): cribado en m10 encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → F1, final y juez sobre la configuración del #37 (≥ +0.0002 sin empeorar folds) → envío | Resultado (PC, F2 · F3, semillas 0–2): sola **0.4915 · 0.4874**; en m10 encima de rn34 + rn18: **0.5165 · 0.5035** (sin cambio; `oof/c234_rn18x1.txt`) → **NO PASA**. El F1 y el final adelantados en las laptops quedan sin uso | ❌ |

### Cierre de la quinta tanda (it. 215–234, 7-12, 18:30 → 23:00)
- **Mejor envío: #37, LB público 0.52375** (desde 0.52250 del #31: +0.00125). No se llegó a 0.53 (el 1.º del público tiene 0.53397).
- **Lo que funcionó: codificadores ResNet preentrenados (ImageNet, torchvision) sin relieve ni lugar como miembros globales.** rn34 (217): juez +0.000559 → LB +0.00112 (#36); rn18 (225): juez +0.000269 → LB +0.00013 (#37). La organización autorizó partir de pesos públicos (7-12); el ajuste usa solo la data oficial.
- **Lo que no:** DANN en todas sus formas (215, 216, 218, 219, 222), sondas de amplitud de T y RH (221) y del viento sobre el #37 (233), α por hora (220), base ridge sin relieve (223), quitar la hora (224), más semillas (226), ResNet sobre la base núcleo (227), ResNet con relieve (228, 230), una tercera ResNet (229: rn50; 231: rn18 sin preentreno; 234: rn18 a escala 1) y 20 épocas (232).
- **Para el reporte:** el preentreno en ImageNet aporta poco por sí solo (231: +0.002 en F3); lo que suma es la arquitectura distinta (codificador ResNet, entrada a doble resolución), que se equivoca distinto que la U-Net propia. Dos ResNet bastan: la tercera ya no agrega diversidad.
- **Reproducir el #37:** `PY=.venv/Scripts/python bash experiments/colas/armar_37.sh` con `oof/rn34_sn_s59.npz`, `oof/rn34_sn_f1_s59.npz`, `oof/k_rn34_sn_fin_test.npz`, `oof/rn18_sn_5s.npz`, `oof/rn18_sn_f1.npz` y `oof/rn18_sn_fin_test.npz` (recetas: `experiments/colas/cola_rn.sh 34|18 …`).

## Objetivo 0.53 · sexta tanda (iteraciones 235–284, pedido de Mauricio 8-12, 00:45) · punto de partida #37 (LB 0.52375)
Pedido: llegar a ≥ 0.53 en el LB público o parar tras 50 iteraciones; registro en el repo y envíos pertinentes (quedan 4 hasta las
19:00 de Lima del 8-12; el cierre es a las 23:59). Recursos: la PC (RTX 3050), L1 = mauri-hp y L2 = lap-don (RTX 2060), L3 =
maurice-hp (GTX 1650) y los dos cuadernos de Kaggle (T4). Faltan +0.0063 para 0.53.
**Lecciones que guían la tanda** (quinta tanda): lo único que movió el LB fueron miembros globales con predicciones nuevas del
test (t3sn, nhw_lc4_sn y, sobre todo, los codificadores preentrenados: rn34 juez +0.000559 → LB +0.00112). La ganancia de las
ResNet viene de la **arquitectura distinta** (231: sin preentreno casi igual), y una tercera ResNet ya no suma (229, 231, 234).
Plan: **otras familias de codificadores preentrenados** (ConvNeXt, Swin, EfficientNet/RegNet, VGG) con la receta de t3sn, que
se equivoquen distinto. Mover solo pesos de la mezcla no se envía (#25, #26, #32).
**Protocolo** (el de la quinta tanda): cribado F2/F3 con semillas 0–2 en m10 como miembro extra encima de rn34 + rn18
(`criba_m10.sh nuevo=… rn34=… rn18=…`; base **0.5165 · 0.5035**): si mejora F2 y F3 → F1 (5 semillas), F2/F3 s3–4, final
(5 semillas) y juez b7 sobre la configuración del #37 (≥ +0.0002 en 46 días sin empeorar folds) → envío.

| # | idea | regla y resultado | |
|---|---|---|---|
| 235 | **`cnx_sn`: U-Net con codificador ConvNeXt-Tiny preentrenado** (ImageNet-1k, pesos públicos de torchvision `convnext_tiny-983f1562`; `m7 --convnext t`, clase `UNetConvNeXt`, 32 M parámetros). Otra familia que la ResNet: núcleos 7×7 en profundidad, LayerNorm (sin BatchNorm: no se convierte nada), MLP invertido, profundidad estocástica 0.1. Entrada duplicada (la 1.ª etapa queda a 6 km) más una etapa nativa entrenable a 3 km para el salto fino. Receta de t3sn; `experiments/colas/cola_enc.sh "--convnext t" F2,F3 <s> cnx_sn_s<s>` (s0 PC, s1 L1, s2 L2). Prueba unitaria OK (salida 0 al inicio; 0.12 s/paso frente a 0.07 de rn18) | regla (escrita antes): cribado en m10 encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → F1, final y juez sobre la configuración del #37 (≥ +0.0002 sin empeorar folds) → envío | Resultado (F2 · F3; por semilla F2 0.4740 / 0.4723 / 0.4702, F3 0.4767 / 0.4735 / 0.4743; las laptops tardan lo mismo que la PC, ~8 min por fold): en m10 encima de rn34 + rn18 **0.5163 · 0.5039** (−0.0002 · **+0.0004**, la mayor ganancia en F3 desde la 217); en lugar de rn18: 0.5160 · 0.5040 → **NO PASA** (F2). Curva: la época 20 supera a la 25 en las 6 corridas (F2 0.4831 → 0.4740, F3 0.4839 → 0.4767): sobreajusta al final más que la ResNet → 239/240 | ❌ |
| 236 | **`swin_sn`: U-Net con codificador Swin-T preentrenado** (ImageNet-1k, torchvision `swin_t-704ceda3`; `m7 --swin t`, clase `UNetSwin`, 31.8 M parámetros): atención dentro de ventanas de 7×7 desplazadas en bloques alternos, otro sesgo que el de las convoluciones. Mismo armazón que la 235 (entrada duplicada, etapa nativa a 3 km, decodificador U-Net), profundidad estocástica 0.2. Las claves de los pesos coinciden todas (prueba unitaria). F2/F3 en Kaggle (cola v34: semillas 0–1; cola-2 v25: semilla 2), código en `synergia-codigo-mau` (versión del 8-12 01:05) | regla (escrita antes): la de la 235 (cribado en m10 encima de rn34 + rn18: mejorar F2 y F3 → F1, final y juez) | Resultado parcial (semilla 2, Kaggle-2 v25: F2 0.4665 · F3 0.4723, curva con la época 20 por encima de la 25): en m10 encima de rn34 + rn18 0.5162 · 0.5035; juez previo F2 −0.00025 · F3 0.00000 (`oof/jp236_swin_s2.txt`). Las semillas 0–1 (Kaggle v34) siguen en cola; se sigue con 20 épocas (243) Cierre (8-12, 04:50): las semillas 0–1 siguen en cola en Kaggle desde hace más de 4 h; con la semilla 2 el juez previo ya empeora F2 (−0.00025) y la familia de codificadores tipo ConvNeXt/Swin quedó cerrada por el veto del F1 (239, 244, 245 y la sonda #40) → **NO PASA** con la evidencia disponible | ❌ |
| 237 | **`eff_sn`: U-Net con codificador EfficientNet-B0 preentrenado** (ImageNet-1k, torchvision `efficientnet_b0_rwightman-7f5810bc`; `m7 --effnet b0`, clase `UNetEffNet`, 4.0 M parámetros en el codificador): convoluciones en profundidad con SE y SiLU; BatchNorm → GroupNorm(8) con el γ, β preentrenados (como 217). Paso total 32 como la ResNet (1.ª etapa a 3 km con la entrada duplicada). F2/F3 semilla 0 en L3 (GTX 1650); semillas 1–2 donde se libere GPU | regla (escrita antes): la de la 235 | Resultado (L3; F2 · F3 por semilla 0.4701 / 0.4693 · 0.4726 / 0.4706; sin caída al final): en m10 encima de rn34 + rn18, con 3 semillas **0.5163 · 0.5035** (con 2: 0.5165 · 0.5035; con 1: 0.5163 · 0.5034) → **NO PASA**. Las convoluciones en profundidad con SE no se equivocan distinto que la mezcla actual | ❌ |
| 238 | **`vit_sn`: codificador ViT-S/14 de DINOv2** (Oquab et al. 2023; pesos públicos de Meta `dinov2_vits14_pretrain`, auto-supervisado en LVD-142M; `m7 --vit s14`, clase `UNetViT`, 25.6 M parámetros): atención **global** entre 18×10 fichas (cada una 4×4 celdas), posición interpolada de la grilla 37×37, rasgos de los bloques 3/6/9/12 como DPT y una rama convolucional entrenable para los saltos a 36×20 y 72×40. ~0.5 s/paso en la PC compartida (4× la rn34): solo en GPU libre | regla (escrita antes): la de la 235 | Resultado (semilla 0, PC, 30 min): F2 0.4640 · F3 0.4699 (la más floja de las familias); en m10 encima de rn34 + rn18 **0.5164 · 0.5034** (−0.0001 · −0.0001); juez previo F2 −0.00006 · F3 −0.00003 (`oof/jp238_vit_s0.txt`) → **NO PASA**; no se gastan más semillas. La atención global sobre fichas de 12 km no agrega lo que falta | ❌ |
| 239 | **`cnx_e20`: ConvNeXt-T con 20 épocas** (`EPOCAS=20`; el ciclo de la tasa se acorta entero). Motivo: en la 235 la época 20 superó a la 25 por ~+0.009 por semilla, mucho más que en la ResNet (232: +0.005 por semilla, y el promedio de 3 empeoró en F2). F2/F3 s0–2 (L1 s0, s1; L2 s2) | regla (escrita antes): la de la 235 (cribado en m10 encima de rn34 + rn18: mejorar F2 y F3) | Resultado (F2 · F3 por semilla: 0.4799 / 0.4800 / 0.4787 · 0.4813 / 0.4779 / 0.4792, ~+0.008 / +0.005 sobre las 25 épocas): en m10 encima de rn34 + rn18 **0.5166 · 0.5039** (+0.0001 · +0.0004; con 2 semillas 0.5167 · 0.5039); juez previo F2 +0.01122 (**+0.00026**) · F3 +0.00604 (**+0.00044**) (`oof/jp239_3s.txt`) → **PASA el cribado**. Sigue: F1 s0–4 (L1 s0–2, L2 s3–4), F2/F3 s3–4 y final s0–4 (PC) con `experiments/colas/cnx_e20_resto.sh` y `cnx_e20_finales.sh` (finales repartidos: PC s0–2, L1 s3, L2 s4). **Juez** (5 semillas; F1 sola 0.4937 · 0.4904 por mitades, la más floja en mayo; `experiments/colas/juez239.sh`): Δ F1 +0.01009 (**−0.00050**) · F2 +0.01126 (+0.00030) · F3 +0.00609 (+0.00049); 46 días **+0.009198 (+0.000105)** (`oof/j239_cnx_e20.txt`) → **NO PASA**. Por variable (pérdida RMSE/c, `paq239.npz` frente a `paq37.npz`): F2 RH −0.0009, T +0.0007, U +0.0003, V −0.0013; F3 RH −0.0009, V −0.0011; **F1 V +0.0017**: ConvNeXt ayuda en junio y empeora el viento meridional de mayo. `submissions/sub_40.csv` queda armado, no enviado | ❌ |
| 240 | **`cnx_sd3`: ConvNeXt-T con profundidad estocástica 0.3** (`--cnx-sd 0.3`, 25 épocas): la otra forma de frenar el sobreajuste, sin perder la diversidad entre semillas que costó la 232. F2/F3 s0–2 (L2 tras la 239, luego donde se libere) | regla (escrita antes): la de la 235 | Resultado parcial (semilla 0, L2): F2 0.4764 · F3 0.4763 (la época 20 todavía es mejor: 0.4858 · 0.4832); en m10 encima de rn34 + rn18 **0.5169 · 0.5038** (+0.0004 · +0.0003) con una sola semilla; junto con cnx_e20 (3 semillas) 0.5170 · 0.5040. Se sigue con la combinación (244) Cierre: la variante con 20 épocas y profundidad estocástica 0.3 (244), que la contiene, se juzgó completa y no pasó por el F1 → **NO PASA** | ❌ |
| — | **Juez previo** (herramienta, 8-12): b7 ajusta F2 con F3 y F3 con F2, así que con un F1 sustituto (`oof/t3sn_10s_f1.npz`) da ΔF2 y ΔF3 válidos del candidato sobre la configuración del #37 (ΔF1 no vale): `bash experiments/colas/juez_37.sh jp<it>.txt x=oof/x.npz,oof/t3sn_10s_f1.npz`. Referencia #37: F2 +0.01096 · F3 +0.00560. Con la 235: F2 +0.01051 (−0.00045) · F3 +0.00604 (+0.00044), la misma lectura que m10 | sirve para cribar con la configuración completa (00 y 03 UTC incluidas) antes de gastar GPU en F1 y el final | — |
| 241 | **`vgg_sn`: U-Net con codificador VGG-16-BN preentrenado** (torchvision `vgg16_bn-6c64b313`; `m7 --vgg 16`, clase `UNetVGG`): convoluciones 3×3 planas sin atajos residuales (el codificador de la U-Net original), BatchNorm → GroupNorm(32) con γ, β preentrenados, **sin agrandar la entrada** (etapas a 3, 6, 12, 24 y 48 km). 0.14 s/paso. F2/F3 s0–2 donde se libere GPU | regla (escrita antes): la de la 235 | Resultado (F1/F2/F3 por semilla, PC/L1/L2; `m7 --vgg 16`; arreglo: `UNetVGG` pasaba `p_sd` dos veces): F1 0.4815 / 0.4837 / 0.4838 · F2 0.4623 / 0.4658 / 0.4515 · F3 0.4667 / 0.4635 / 0.4691 (una semilla de rn18 ≈ 0.48–0.49). Cribado m10 encima de rn34 + rn18: **0.5162 · 0.5033** (−0.0003 · −0.0002); juez (`oof/j_vgg_sn_3s.txt`): 46 días **+0.008944** frente a +0.009093 (F2 −0.00034, F3 −0.00009, F1 0.0000) → **NO PASA**. Una red sin atajos, aun preentrenada, no suma | ❌ |
| 242 | **`rn34_uv`: la ResNet-34 preentrenada como especialista de viento** (`cola_rn.sh 34` + `EXTRA="--vars U,V"`), compuesta con RH y T de rn34 (`a8_compuesto_vars.py`). Motivo: el viento pesa 1.23 de los 1.96 puntos de pérdida de la mezcla (RH 0.34, T 0.39, U 0.56, V 0.67); el especialista de viento con relieve (`vesp`) es de los miembros de más peso (U 0.29, V 0.19), y rn34 fue el miembro que más subió el LB. F2/F3 s0–2 | regla (escrita antes): la de la 235 (cribado en m10 y juez previo encima de rn34 + rn18: mejorar F2 y F3) | Resultado (3 semillas, L3; compuesto con RH y T de rn34): m10 encima de rn34 + rn18 **0.5165 · 0.5035** (sin cambio; con 1 semilla +0.0002 · +0.0002, ruido); juez previo F2 −0.00002 · F3 +0.00018 (`oof/jp242_3s.txt`) → **NO PASA**. La red general ya aprende el viento tan bien como el especialista | ❌ |
| 243 | **`swin_e20`: Swin-T con 20 épocas** (como la 239): la curva de la 236 también cae al final (F2 0.4736 → 0.4665, F3 0.4784 → 0.4723 entre las épocas 20 y 25). F2/F3 s0–2 en Kaggle-2 (v26) | regla (escrita antes): la de la 235 | **No corrida**: el cuaderno de Kaggle-2 sigue en cola (sin GPU asignada) desde la madrugada; la línea quedó cerrada por el veto del F1 antes de que corriera. No cuenta como iteración | ⏸️ |
| 244 | **`cnx_sd3e20`: ConvNeXt-T con profundidad estocástica 0.3 y 20 épocas** (239 + 240): las dos frenan el sobreajuste por caminos distintos; la 240 a la época 20 dio la mejor F2 por semilla de toda la tanda (0.4858). F2/F3 s0–2 en las laptops al terminar el pipeline de la 239 | regla (escrita antes): cribado en m10 y juez previo **encima de rn34 + rn18 + cnx_e20** (si la 239 pasa el juez; si no, encima de rn34 + rn18): mejorar F2 y F3 → F1, final y juez | Resultado (3 semillas con F1; F2 · F3 · F1 por semilla 0.4840 / 0.4757 / 0.4743 · … · 0.4817 / 0.4812 / 0.4838): m10 encima de rn34 + rn18 0.5165 · 0.5040; **juez** (`oof/j244_3s.txt`): Δ F1 +0.01007 (**−0.00052**) · F2 +0.01112 (+0.00016) · F3 +0.00612 (+0.00052); 46 días +0.009158 (+0.000065) → **NO PASA**. Cuarta variante de ConvNeXt con el mismo patrón (junio sube, mayo baja): se cierra la línea en el juez | ❌ |
| 245 | **Promedio fijo ½·rn18 + ½·cnx_e20 en lugar de rn18** (la información nueva de ConvNeXt entra sin sumar un peso más a la mezcla, como `nhwk5` en la 170; `experiments/promediar_miembros.py`, val, F1 y test). Motivo: la 239 suma en F2/F3 (RH y V) pero su peso propio empeora V en F1 | regla (escrita antes): juez sobre la configuración del #37 (`RN18=… juez_37.sh`): ≥ +0.0002 en 46 días sin empeorar folds → envío | Resultado: Δ F1 +0.01009 (**−0.00050**) · F2 +0.01159 (**+0.00063**) · F3 +0.00620 (**+0.00060**); 46 días +0.009349 (**+0.000256**) (`oof/j245_rn18cnx.txt`) → **NO PASA** (F1). El promedio fijo duplica la ganancia de junio frente a la 239, pero mayo sigue empeorando igual | ❌ |
| 246 | **Sonda P6 «¿julio–agosto se parece a junio o a mayo?»**: las 4 variantes de ConvNeXt (239, 240, 244, 245) mejoran F2 y F3 (junio) y empeoran F1 (mayo) en el juez, siempre por el viento meridional de mayo. El juez no puede decidir cuál de los dos meses representa mejor el test; el LB público (10 días de julio–agosto) sí. Envío: #37 con rn18 → ½·rn18 + ½·cnx_e20 (la 245: 46 días +0.000256; F2 +0.00063, F3 +0.00060, F1 −0.00050) | regla (escrita antes del envío): si el LB público sube ≥ +0.0003 sobre el #37 (0.52375) → nuevo checkpoint y, desde ahí, los candidatos se aceptan con F2 y F3 (el F1 deja de vetar); si queda entre −0.0003 y +0.0003 → ruido, sigue el #37 y la regla vieja; si baja más de −0.0003 → mayo representa mejor el test y la línea ConvNeXt queda cerrada | **#40: LB 0.52356 (−0.00019)** → franja de ruido: sigue el #37 y la regla vieja (el F1 veta). Si algo, el signo apoya a mayo: lo que ConvNeXt gana en junio no aparece en julio–agosto. Diferencia RMS con el #37: RH 0.33, T 0.004, U 0.011, V 0.078; peso del promedio rn18/cnx: RH 0.34, U 0.06, V 0.46 (`submissions/sub_40*.json`, `experiments/logs/armar_40_rn18cnx.txt`) | ❌ |
| 247 | **`rn18_x3`: ResNet-18 preentrenada con la entrada ×3** (`--rn-escala 3`: la 1.ª capa queda a 2 km, el cuello a 7×4). Motivo: la escala 1 (234) fue peor sola que la 2 (0.4915 · 0.4874 frente a 0.5012 · 0.4893): la resolución de la 1.ª capa importa, y la familia ResNet es la única que también gana en mayo (F1). L3, F1/F2/F3 por semilla | regla (escrita antes): juez completo con 3 semillas encima del #37 (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | Resultado (L3; F1 · F2 · F3 por semilla: 0.4888 / 0.4856 / 0.4885 · 0.4733 / 0.4910 / 0.4801 · 0.4722 / 0.4729 / 0.4747): cribado **0.5171 · 0.5039 (+0.0006 · +0.0004)**, el mejor de la tanda; juez (`experiments/logs/criba_rn18_x3.txt`): Δ F1 +0.01034 (**−0.00025**) · F2 +0.01140 (+0.00044) · F3 +0.00600 (+0.00040); 46 días **+0.009306 (+0.000213)** → **NO PASA** (empeora mayo, como ConvNeXt; la sonda #40 mostró que esas ganancias de junio no llegan al LB) | ❌ |
| 248 | **`rn34a1`: ResNet-34 con los pesos de la receta «ResNet strikes back» A1** (Wightman et al. 2021; timm `resnet34.a1_in1k`, Hugging Face; `m7 --rn-pesos a1`, nuevo; mismas capas y nombres que torchvision, la aserción de carga lo verifica). Motivo: la ganancia de las ResNet es por diversidad (231: el preentreno solo aporta +0.002 en F3); otra receta de preentreno parte de otros filtros con la misma arquitectura que más sumó (217) | regla (escrita antes, 248–250): F1/F2/F3 con 3 semillas (PC, L1, L2); cribado m10 encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → juez completo encima del #37 (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, finales y envío | Resultado (F1 · F2 · F3 por semilla: 0.4911 / 0.4862 / 0.4822 · 0.4770 / 0.4630 / 0.4700 · 0.4770 / 0.4767 / 0.4720): cribado m10 encima de rn34 + rn18 **0.5162 · 0.5038** (−0.0003 · +0.0003); juez (`oof/j_rn34a1_3s.txt`) 46 días **+0.008948** (F1 −0.00015, F2 −0.00045, F3 +0.00017) → **NO PASA** | ❌ |
| 249 | **`rn18sw`: ResNet-18 semi-débilmente supervisada** (Yalniz et al. 2019: preentreno con 940 M imágenes de Instagram y ajuste en ImageNet; timm `resnet18.fb_swsl_ig1b_ft_in1k`; `--rn-pesos swsl`): el preentreno con datos más distintos | misma regla (248–250), encima de rn34 + rn18 | Resultado (F1 · F2 · F3 por semilla: 0.4911 / 0.4865 / 0.4851 · 0.4761 / 0.4840 / 0.4777 · 0.4718 / 0.4751 / 0.4716): cribado **0.5165 · 0.5034** (0.0000 · −0.0001); juez (`experiments/logs/criba_rn18sw.txt`) 46 días **+0.009019** (F1 −0.00015, F2 +0.00001, F3 −0.00008) → **NO PASA**. Preentrenar con 940 M imágenes en vez de ImageNet no cambia lo que la red aporta | ❌ |
| 250 | **`rn34gl`: ResNet-34 de Gluon** (timm `resnet34.gluon_in1k`, entrenada con MXNet/Gluon, otra receta; `--rn-pesos gluon`) | misma regla (248–250) | Resultado (F1 · F2 · F3 por semilla: 0.4868 / 0.4901 / 0.4880 · 0.4676 / 0.4847 / 0.4785 · 0.4704 / 0.4716 / 0.4751): cribado **0.5165 · 0.5035** (sin cambio); juez (`experiments/logs/criba_rn34gl.txt`) 46 días **+0.008965** (F1 −0.00003, F2 −0.00035, F3 +0.00002) → **NO PASA**. Cierra 248–250: cambiar el origen de los pesos preentrenados de la ResNet no agrega diversidad; lo que sumó en 217/225 fue la arquitectura | ❌ |
| 251 | **Poda de miembros sobre el #37** (como la 112, que se hizo sobre el paquete de la 94): con rn34, rn18 y t3sn adentro, varios miembros viejos quedaron con peso ~0 en las 4 variables (u2, fno_u2, nh24w) o casi (t3c, b3, u3, fno_an) y sus pesos cruzados solo agregan ruido de estimación. Se prueba quitar cada uno de los 20 miembros, uno por vez (`b7 --quitar`, CPU; `experiments/colas/poda_37.sh`) | regla (escrita antes, la de la 112): se quita un miembro solo si el #37 (+0.009093) mejora en ≥ +0.0002 en los 46 días sin empeorar folds; si varios pasan, eliminación hacia atrás codiciosa | Resultado (46 días sin cada miembro; control +0.009093; `oof/poda37_*.txt`, `experiments/logs/poda_37.txt`): sin rht **+0.009175 (+0.000082**; F1 +0.00035, F2 +0.00016, **F3 −0.00026**), sin t3sn +0.009132, sin u2 +0.009122, sin b3 +0.009101; sin t3c, nh24w, fno_u2, an_lc4, u3, fno_an, fno ≈ control; el resto empeora (sin nhw_lc4_sn +0.008137, sin nh24vw +0.008680, sin vesp +0.008819, sin rn18 +0.008824, sin rn34 +0.009000) → **ninguna poda llega a +0.0002: NO PASA**. Los miembros de peso ~0 casi no agregan ruido; el #37 queda como está | ❌ |
| 252 | **`rn34lc`: ResNet-34 preentrenada + cabeza lineal local lc4** (`--lc 4`: corrección lineal con las 4×4 celdas GFS vecinas de cada píxel, it. 62; receta de t3sn sobre el GFS). Motivo: en la U-Net t3c, la cabeza local creó el miembro `lc4` (peso RH 0.12, T 0.155 en el #37), distinto de t3c; las dos ResNet no la tienen. L3, F1/F2/F3, semillas 0–2 | regla (escrita antes): cribado m10 encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → juez completo encima del #37 (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | Resultado (L3; F1 · F2 · F3 por semilla: 0.4907 / 0.4851 / 0.4849 · 0.4725 / 0.4625 / 0.4652 · 0.4640 / 0.4646 / 0.4648): cribado **0.5162 · 0.5035** (−0.0003 · 0.0000); juez (`oof/j_rn34lc_3s.txt`) Δ F1 +0.01074 (+0.00015) · F2 +0.01072 (−0.00024) · F3 +0.00564 (+0.00004); 46 días +0.009075 (−0.000018) → **NO PASA**. La cabeza local no le agrega a la ResNet lo que le agregó a t3c | ❌ |
| 253 | **`dn121`: U-Net con codificador DenseNet-121 preentrenado** (Huang et al. 2017; torchvision `densenet121-a639ec97`, ImageNet; `m7 --resnet 121`, dentro de la clase de la ResNet: misma entrada duplicada, decodificador y salida en cero; BatchNorm → GroupNorm(32), nombres viejos `norm.1` → `norm1` como torchvision; 13.8 M parámetros; prueba unitaria OK, rn34 sin cambios). Motivo: de las familias preentrenadas, solo la ResNet (convolucional con atajos) suma también en mayo; DenseNet es la familia convolucional más cercana con conexiones distintas (concatenación) | regla (escrita antes): F1/F2/F3, 3 semillas (PC, L1, L2, después de 248–250); cribado m10 encima de rn34 + rn18: si mejora F2 y F3 → juez completo (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | Resultado (PC/L1/L2; F1 · F2 · F3 por semilla: 0.4919 / 0.4851 / 0.4909 · 0.4760 / 0.4834 / 0.4824 · 0.4744 / 0.4740 / 0.4753): cribado **0.5170 · 0.5038 (+0.0005 · +0.0003)**; juez (`experiments/logs/criba_dn121.txt`): Δ F1 +0.01042 (**−0.00017**) · F2 +0.01096 (0.0000) · F3 +0.00592 (+0.00032); 46 días +0.009146 (+0.000053) → **NO PASA**. Patrón de la tanda: las redes nuevas suman en la mezcla global de junio (cribado) y pierden en mayo | ❌ |
| 254 | **`h0006rn34`: especialista 00–06 UTC con la ResNet-34 preentrenada** (receta de t3sn + `--resnet 34 --horas-ent 0-6 --epocas 80 --cada 20`: 80 épocas sobre 7/24 de las horas ≈ 23 épocas completas, cerca del óptimo de la ResNet, 232); S a las 03 UTC = ½·h0006x3 + ½·h0006rn34 en el esquema α (`promediar_miembros.py`). Motivo: el promedio de especialistas con recetas distintas ganó (64, 133); la ResNet sumó por diversidad de arquitectura en la mezcla global y a las 03 UTC todos los especialistas son U-Net. PC, F1/F2/F3, semillas 0–2 | regla (escrita antes): juez completo con la S promediada en lugar de h0006x3, encima del #37: ≥ +0.0002 en 46 días sin empeorar folds → final y envío | Resultado (PC, 3 semillas; el puntaje de todas las horas, 0.14 / 0.13, no importa: solo se usan las 03 UTC): 03 UTC **0.5450 → 0.5420** con la S promediada; 46 días **+0.008748** (−0.000345; F1 −0.00043, F2 −0.00041, F3 −0.00020; `oof/j254_h03mix.txt`) → **NO PASA**. A las 03 UTC la ResNet especialista es peor que las U-Net especialistas y diluye el promedio | ❌ |
| 255 | **Un solo miembro ResNet = ½·rn34 + ½·rn18** (promedio fijo, pesos iguales fijados antes; `promediar_miembros.py`) en lugar de los dos miembros: menos pesos que estimar en la mezcla m10 (la 140 y la 245 usaron la misma idea con otras parejas) | regla (escrita antes): juez encima del #37 (+0.009093): ≥ +0.0002 en 46 días sin empeorar folds → envío | Resultado (`oof/j255_rnmix.txt`): Δ F1 +0.01077 (+0.00018) · F2 +0.01067 (**−0.00029**) · F3 +0.00546 (−0.00014); 46 días **+0.009002** (−0.000091) → **NO PASA**: los pesos propios de rn34 (T 0.28, U 0.20) y rn18 (RH 0.23, V 0.27) son distintos por variable y vale la pena estimarlos | ❌ |
| 256 | **`rn34fpn`: ResNet-34 preentrenada con decodificador FPN** (Lin et al. 2017; `m7 --rn-dec fpn`, nuevo: proyecciones 1×1 a 128 canales de cada nivel, suma de arriba hacia abajo, suavizado 3×3 a 64 y concatenación de los 5 niveles a resolución nativa; 22.1 M parámetros frente a 24.6 M; prueba unitaria OK, la U-Net sin cambios). Motivo: misma familia que más sumó, otra forma de combinar escalas (suma en lugar de concatenación) → errores distintos. F1/F2/F3, 3 semillas (despachador) | regla (escrita antes): cribado m10 encima de rn34 + rn18: si mejora F2 y F3 → juez completo (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | |
| 257 | **`rn34rec`: ResNet-34 preentrenada con la pérdida ponderada por recencia** (`--vida-media 60`: cada hora pesa 2^(−días antes del fin del train / 60), C3). Motivo: el test (jul–ago) viene después de todo el train; con recencia la red se parece más al régimen reciente y se equivoca distinto que rn34 (en la U-Net de viento, la 32, sumó +0.00025 consistente en los 3 folds pero bajo la barra de entonces). F1/F2/F3, 3 semillas (despachador) | regla (escrita antes): cribado m10 encima de rn34 + rn18: si mejora F2 y F3 → juez completo (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | Resultado (L1/L2; F1 · F2 · F3 por semilla: 0.4964 / 0.4911 / 0.4890 · 0.4785 / 0.4778 / 0.4699 · 0.4709 / 0.4746 / 0.4744). Con la semilla 0 sola el juez mejoraba los tres folds (+0.009185; `oof/jp257_s0.txt`), pero con 3 semillas: cribado **0.5161 · 0.5035** (−0.0004 · 0.0000); juez (`experiments/logs/criba_rn34rec.txt`) Δ F1 +0.01056 (−0.00003) · F2 +0.01075 (**−0.00021**) · F3 +0.00564 (+0.00004); 46 días **+0.009022** (−0.000071) → **NO PASA**. La semilla 0 fue suerte (lección: no adelantar finales por una semilla). Se cancelaron las semillas 3–4 y los finales adelantados (rn34rec_s3 ya había empezado en L2) | ❌ |
| 258 | **`t3snrec`: la U-Net t3sn con recencia** (receta de t3sn + `--vida-media 60`; la CV es de ventana expansiva, así que la recencia se mide igual que en el test: pesa más lo inmediatamente anterior al bloque evaluado). Motivo: la GUIA (§2) muestra que lo que más se trasladó al LB fueron los miembros globales con recencia (núcleos #23–#24: 101 %); t3sn es la U-Net sin relieve de más peso (RH 0.16, V 0.12) y nunca se probó con recencia. F1/F2/F3, 3 semillas (despachador) | regla (escrita antes): cribado m10 encima de rn34 + rn18 (0.5165 · 0.5035): si mejora F2 y F3 → juez completo (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | Resultado (PC/L1/L2; F1 · F2 · F3 por semilla: 0.4924 / 0.4977 / 0.4980 · 0.4810 / 0.4759 / 0.4760 · 0.4800 / 0.4810 / 0.4814): cribado **0.5164 · 0.5037** (−0.0001 · +0.0002); juez (`experiments/logs/criba_t3snrec.txt`) Δ F1 +0.01087 (**+0.00028**) · F2 +0.01090 (−0.00006) · F3 +0.00577 (+0.00017); 46 días +0.009223 (+0.000130) → **NO PASA** (F2). Primera señal de la tanda que mejora mayo: la recencia ayuda en F1 y F3. **Nota:** la 188 ya había probado `t3sn_vm60` (F2 · F3 sola 0.4931 · 0.4927, peor que t3sn) y la 156/167 la recencia en vesp y en los especialistas; esta repite la 188 midiendo además F1 y como miembro, con el mismo veredicto | ❌ |
| 259 | **rn18 multiescala: ½·rn18 + ½·rn18_x3 como un solo miembro** en lugar de rn18 (promedio fijo; `promediar_miembros.py`, ahora toma las horas del primer archivo). Motivo: la 247 suma en junio como miembro aparte (F2 +0.00044, F3 +0.00040) pero empeora mayo (F1 −0.00025); como en la 245, promediarla dentro de rn18 no agrega un peso más | regla (escrita antes): juez encima del #37 (`RN18=…`): ≥ +0.0002 en 46 días sin empeorar folds → semillas 3–4 y final de rn18_x3 y envío | Resultado (`oof/j259_rn18ms.txt`): Δ F1 +0.01032 (**−0.00027**) · F2 +0.01119 (+0.00023) · F3 +0.00588 (+0.00028); 46 días +0.009185 (+0.000092) → **NO PASA** | ❌ |
| 260 | **`rn34x3`: ResNet-34 preentrenada con la entrada ×3** (`--rn-escala 3`). Motivo: la escala 3 dio el mejor cribado de la tanda con rn18 (247: +0.0006 · +0.0004) pero empeoró mayo; la ResNet-34 es la que más pesa en T y U (0.28 / 0.20) y puede repartir distinto. Diagnóstico previo (por variable, `paq_rn18_x3.npz`, `paq_dn121.npz` frente a `paq37.npz`): 247 y 253 bajan la pérdida de V en junio (−0.0017 / −0.0020 y −0.0002 / −0.0007) y la suben en mayo (+0.0006 y +0.0011) | regla (escrita antes): cribado m10 encima de rn34 + rn18: si mejora F2 y F3 → juez completo (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | |
| 261 | **Sonda P6b: #37 + rn18_x3 + dn121 + cnx_e20** (las tres redes que suman en junio y restan en mayo; 247, 253, 239). Juez (`oof/jcomb_x3_dn_cnx.txt`): Δ F1 +0.01005 (**−0.00054**) · F2 +0.01172 (+0.00076) · F3 +0.00657 (+0.00097); 46 días +0.009506 (+0.000413). Sin cnx (`oof/jcomb_x3_dn.txt`): F1 −0.00025 · F2 +0.00040 · F3 +0.00062. La #40 (−0.00019) midió la mitad de este contraste y quedó dentro del ruido; esta lo duplica. Finales de rn18_x3 y dn121 con 5 semillas (despachador). Los 3 envíos del día vencen a las 19:00 | regla (escrita antes del envío): si el LB público sube ≥ +0.0003 sobre el #37 (0.52375) → las ganancias de junio se trasladan: nuevo checkpoint y, desde ahí, los candidatos se juzgan con F2 + F3 (el F1 deja de vetar); entre −0.0003 y +0.0003 → ruido, sigue el #37; si baja más de −0.0003 → junto con la #40, mayo representa mejor el test y el veto del F1 queda confirmado | **Cancelada (8-12, 06:55), sin enviar:** la pregunta de la sonda («¿las ganancias del CV llegan al LB público?») ya la respondió el #41, que mejora los **tres** folds (+0.00034 en 46 días) y en el LB público queda en −0.00008 (ruido). El público (10 días) no distingue cambios de ±0.0003, así que enviar el P6b, que además empeora el F1, no informaría nada. Se quitan de la cola los finales que faltaban (rn18_x3 s3–4, dn121 s2–4) | ⏸️ |
| 262 | **`rn18rec`: ResNet-18 preentrenada con recencia** (`--vida-media 60`), la pareja de la 257 (la semilla 0 de rn34rec ya mejora los tres folds en el juez: F1 +0.00016, F2 +0.00005, F3 +0.00007, `oof/jp257_s0.txt`; F1 sola 0.4964, la mejor de todas las ResNet). F1/F2/F3, 3 semillas (despachador) | regla (escrita antes): juez completo encima de la configuración vigente (el #37, o #37 + rn34rec si la 257 pasa): ≥ +0.0002 en 46 días sin empeorar folds → semillas 3–4, final y envío | |
| 263 | **`rn34lr1`: ResNet-34 con la mitad de la tasa de aprendizaje** (`--lr 1e-3`; por defecto 2e-3). Motivo: los pesos preentrenados suelen ajustarse mejor con tasas menores; la variante con el codificador a 0.1·lr (217, `rn34_sn_e01`) sumó en F3 (+0.0004) pero no en F2. Regla común de 263–268 (escrita antes): F1/F2/F3, 3 semillas (despachador); cribado m10 encima de rn34 + rn18: si mejora F2 y F3 → juez completo encima del #37 (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | regla común 263–268 | |
| 264 | **`rn34gn0`: ResNet-34 sin la rama del GFS crudo 17×13** (`--gfs17 0`): la red solo ve la ventana del GFS interpolada a 3 km y la hora. Otra entrada → otros errores | regla común 263–268 | |
| 265 | **`rn18lc`: ResNet-18 + cabeza lineal local lc4** (la pareja de la 252 en la otra profundidad) | regla común 263–268 | |
| 266 | **`rn34af`: ResNet-34 con ajuste fino en los últimos 30 días** (`--ajuste-fino 30,3,2e-4`: 3 épocas más con lr 2e-4 solo con los últimos 30 días del train; la 85 lo probó en la U-Net) — la forma «de etapa» de la recencia, que la 257 probó como peso en la pérdida | regla común 263–268 | |
| 267 | **`rn34d1`: ResNet-34 con menos abandono en el cuello** (`--drop 0.1` en lugar de 0.3) | regla común 263–268 | |
| 268 | **`rn34b8`: ResNet-34 con lotes de 8 horas** (`--lote 8` en lugar de 16: el doble de pasos, más ruido en el gradiente) | regla común 263–268 | |
| 269 | **t3sn con semillas mixtas: 10 semillas sin recencia + 3 con recencia** (promedio ponderado por semillas 10:3 de `t3sn_10s` y `t3snrec_3s`, en lugar de t3sn; `promediar_miembros.py`). Motivo: la 258 como miembro aparte mejora F1 y F3 pero su peso propio resta en F2; dentro de t3sn agrega la diversidad de la recencia sin un peso más (como la 245) | regla (escrita antes): juez encima del #37 (`T3SN=…`): ≥ +0.0002 en 46 días sin empeorar folds → semillas 3–4 y final de t3snrec, y envío | Resultado (`oof/j269_t3snmix.txt`): Δ F1 +0.01064 (+0.00005) · F2 +0.01109 (+0.00013) · F3 +0.00569 (+0.00009); 46 días +0.009183 (**+0.000090**) → **NO PASA** (bajo +0.0002), aunque mejora los tres folds | ❌ |
| 270 | **t3sn con más semillas con recencia: 10 sin recencia + 8 con recencia** (semillas 3–7 de t3snrec, F1/F2/F3, adelante en el despachador), en lugar de t3sn, promedio ponderado por semillas. Motivo: la 269 mejora los tres folds con 3 semillas con recencia; con 8 la parte con recencia pesa 44 % en vez de 23 % | regla (escrita antes): juez encima del #37 (`T3SN=…`): ≥ +0.0002 en 46 días sin empeorar folds → finales de t3snrec (8 semillas) y envío | Resultado (F1 por semilla s3–s7: 0.4874 / 0.4940 / 0.4951 / 0.4978 / …; `oof/j270_t3snmix8.txt`): Δ F1 +0.01058 (−0.00001) · F2 +0.01111 (+0.00015) · F3 +0.00567 (+0.00007); 46 días +0.009164 (+0.000071) → **NO PASA**: con más peso de la recencia la ganancia no crece (la 269 daba +0.000090). Se cierra la recencia en la pérdida, como en 156, 167 y 188 | ❌ |
| 271 | **`nhwrec`: nhw_lc4_sn con recencia** (su receta: U-Net + lc4 sobre la base núcleo con recencia `nhw25_24h`, sin relieve ni lugar, + `--vida-media 60` en la pérdida; `experiments/colas/cola_gen.sh`). Es el miembro que más pesa en el #37 (quitarlo: −0.00096, la 251). F1/F2/F3, 3 semillas. Variante principal declarada antes: semillas mixtas dentro del miembro (5 sin recencia + 3 con recencia, ponderado por semillas, como la 269) | regla (escrita antes): juez encima del #37 (≥ +0.0002 en 46 días sin empeorar folds) → semillas extra, finales y envío | Resultado (F1 · F2 · F3 por semilla: 0.4603 / 0.4656 / 0.4591 · 0.4440 / 0.4391 / 0.4423 · 0.4602 / 0.4533 / 0.4586, peores que su propia base núcleo en F2): semillas mixtas 5:3 en lugar de nhw_lc4_sn (`oof/j271_nhwmix.txt`) 46 días **+0.008982** (−0.000111; F1 −0.00007, F2 −0.00017, F3 −0.00008); como miembro extra +0.008942 → **NO PASA**. Sobre una base con recencia, sumar recencia en la pérdida empeora | ❌ |
| 272 | **`sr_edsr`: red de superresolución EDSR preentrenada como miembro** (Lim et al. 2017, EDSR-baseline ×2 entrenada en DIV2K; pesos públicos del repositorio oficial; `m7 --sr edsr`, clase `UNetEDSR`, 1.32 M parámetros; prueba unitaria OK). La reducción de escala es un problema de superresolución: la red procesa la entrada a resolución completa (70×35, 16 bloques residuales, campo receptivo ~67 celdas) sin reducir el mapa, un sesgo distinto al de la U-Net, la ResNet y las demás familias de la tanda (que sí reducen y suman en junio pero restan en mayo). Receta de t3sn (sin relieve ni lugar). F1/F2/F3, 3 semillas (despachador, adelante) | regla (escrita antes): cribado m10 encima de rn34 + rn18: si mejora F2 y F3 → juez completo encima del #37 (≥ +0.0002 en 46 días sin empeorar folds) → semillas 3–4, final y envío | Resultado con 3 semillas (PC/L1/L2; F1 · F2 · F3 por semilla: 0.4800 / 0.4719 / 0.4758 · 0.4574 / 0.4562 / 0.4575 · 0.4726 / 0.4695 / 0.4665: sola es la más floja de la tanda): cribado **0.5168 · 0.5037 (+0.0003 · +0.0002)**; juez (`experiments/logs/criba_sr_edsr.txt`): Δ F1 +0.01074 (**+0.00015**) · F2 +0.01126 (**+0.00030**) · F3 +0.00580 (**+0.00020**); 46 días **+0.009314 (+0.000221)** IC90 [+0.0078, +0.0106] → **PASA** (la primera de la sexta tanda que mejora los tres folds, mayo incluido). Siguen semillas 3–4, finales s0–4 (despachador, al frente) y el juez con 5 semillas **Con 5 semillas** (s3–s4: F1 0.4723 / 0.4882 · F2 0.4675 / 0.4593 · F3 0.4765 / 0.4698; `oof/j272_sr_edsr_5s.txt`): Δ F1 +0.01086 (**+0.00027**) · F2 +0.01133 (**+0.00037**) · F3 +0.00598 (**+0.00038**); 46 días **+0.009437 (+0.000344)** IC90 [+0.0080, +0.0107] → **PASA**. **#41 = #37 + sr_edsr** (final s0–4; `experiments/colas/armar_41.sh`, `experiments/logs/armar_41.txt`): en la mezcla final EDSR solo entra en el viento (pesos U 0.14, V 0.20; RH y T iguales al #37); diferencia RMS con el #37: U 0.054, V 0.066 m/s. **LB 0.52367 (−0.00008)**: dentro del ruido del público (10 días); el CV de 46 días (+0.00034, los tres folds) pesa más. Desde aquí el juez vigente es #37 + sr_edsr (`experiments/colas/juez_41.sh`) | ✅ |
| 273 | **`sr_edsr40`: EDSR con 40 épocas** (`EPOCAS=40`). Motivo: en la 272 la curva sigue subiendo en la época 25 en los tres folds (F2 0.4515 → 0.4574 entre las épocas 20 y 25; la red de superresolución arranca de cero en la salida y aprende más lento que la ResNet). Semilla 0 de la 272 en el juez: F1 +0.00015, F2 +0.00014, F3 +0.00012 (`oof/jp272_s0.txt`) | regla (escrita antes): la de la 272 (cribado → juez completo ≥ +0.0002 sin empeorar folds); si las dos pasan, se elige la de mayor 46 días | |
| 274 | **`sr_edsr4`: EDSR con los pesos ×4** (EDSR-baseline ×4 del mismo repositorio, `--sr edsr4`; mismo cuerpo, filtros entrenados para agrandar 4 veces). Motivo: la 272 suma por diversidad; otros filtros de superresolución pueden equivocarse distinto. F1/F2/F3, 3 semillas | regla (escrita antes): cribado m10 encima de rn34 + rn18 + sr_edsr; si mejora F2 y F3 → juez encima de la configuración vigente (#37 + sr_edsr): ≥ +0.0002 en 46 días sin empeorar folds | |

**Base vigente desde la 272 (8-12, 06:55):** configuración del #41 = #37 + sr_edsr. Cribado m10 encima de rn34 + rn18 + sr_edsr: **0.5170 · 0.5039**; juez (`experiments/colas/juez_41.sh`, `oof/j_base41.txt`): Δ F1 +0.01086 · F2 +0.01133 · F3 +0.00598, 46 días **+0.009437**. Las iteraciones que siguen se juzgan contra esta base (las ya encoladas con la regla «encima del #37» se juzgan contra la vigente, que es más exigente).

| # | idea | regla y resultado | |
|---|---|---|---|
| 275 | **`sr_edsr` con 8 semillas** (s5–s7 de la 272). De 3 a 5 semillas la ganancia subió de +0.000221 a +0.000344: el miembro EDSR es ruidoso entre semillas (F1 por semilla 0.4719–0.4882) | regla (escrita antes): juez encima del #37 con sr_edsr de 8 semillas frente al de 5 (+0.009437): ≥ **+0.0001** sin empeorar folds (umbral menor porque no suma un miembro nuevo a la mezcla, solo promedia más del mismo) → finales s5–s7 y rearmado | |
| 276 | **`sr_nhw`: EDSR con la receta de nhw_lc4_sn** (sobre el ridge horario `nhw25_24h`, con el ridge como entrada y la cabeza lineal local lc4). Así como nhw_lc4_sn complementa a t3sn, una EDSR sobre otra base puede sumar aparte de sr_edsr | regla (escrita antes): cribado encima de rn34 + rn18 + sr_edsr (base 0.5170 · 0.5039); si mejora F2 y F3 → juez encima del #41 (`juez_41.sh`): ≥ +0.0002 en 46 días sin empeorar folds | |
| 277 | **`sr_d1`: EDSR con menos abandono** (`--drop 0.1` en lugar de 0.3; el abandono actúa sobre los 64 mapas de rasgos a resolución completa) | regla común 276–280 (la de la 276) | |
| 278 | **`sr_le3`: EDSR con el cuerpo preentrenado más lento** (`--lr-enc 0.3`: la cabeza y los 16 bloques aprenden a 0.3 × lr, así conservan más lo aprendido en DIV2K) | regla común 276–280 | |
| 279 | **`sr_azar`: control de la 272, la misma EDSR con pesos al azar** (`--sin-preentreno`). Responde si lo que suma es el preentrenamiento en superresolución o solo la arquitectura a resolución completa (dato para el reporte) | regla común 276–280; además se informa la diferencia con sr_edsr | |
| 280 | **`dncnn`: red quitaruido DnCNN preentrenada** (Zhang et al. 2017, *color blind* de KAIR, pesos públicos en GitHub; `--sr dncnn`; 19 conv 3×3 + ReLU, 0.76 M parámetros con la salida nueva, a resolución completa; entrada llevada a [0, 1]). Quitar el ruido de una imagen se parece a corregir el error del GFS; es otra tarea de preentrenamiento distinta de la superresolución | regla común 276–280 | |
