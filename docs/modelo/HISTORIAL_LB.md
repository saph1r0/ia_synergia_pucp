# Historial del leaderboard público · SynergIA

Resumen de todas las submissions a Kaggle y su score en el LB público (~30 % de los días del test).
El resultado final lo decide el **privado** (~70 % restante), así que las diferencias pequeñas (< ~0.0005) son ruido.

| # | Cambio | LB | |
|---|---|---|---|
| 1 | primera submission | 0.42943 | |
| 2 | U-Net + LightGBM (`sub_02_unet_lgbm`) | 0.46977 | ✅ |
| 3 | U-Net sobre GFS (`sub_03_unet_gfs`) | 0.48164 | ✅ |
| 4 | mezcla u3 + u2 (`sub_04_mezcla_u3_u2`) | 0.48684 | ✅ |
| 5 | + b3 (`sub_05_mezcla_b3_u3_u2`) | 0.49564 | ✅ |
| 6 | + t3c (`sub_06_mezcla_t3c_b3_u3_u2`) | 0.50479 | ✅ |
| 7 | + especialista de viento U,V (`vesp`) | 0.50624 | ✅ |
| 8 | + especialista RH,T (`rht`) | 0.50954 | ✅ |
| 9 | 10 semillas en los 3 miembros principales | 0.51014 | ✅ |
| 10 | #9 con pesos I4 (juez ponderado al test) | 0.51004 | ❌ igual, dentro del ruido |
| 11 | plan v3 de Sophia (`sub_11_t3c_vesp_rht_pasos`) | 0.50390 | ❌ |
| 12 | plan v6: 10 semillas en los 6 miembros | 0.51027 | ✅ |
| 13a | RH + 1.2 % | 0.51171 | ✅ |
| 13b | + T − 0.15 K | 0.51274 | ✅ |
| 13c / 13d | U + 0.1 / V + 0.1 (sondas) | 0.51215 / 0.51201 | ❌ el viento no tiene sesgo constante |
| 13e | T por hora (patrón de junio) | 0.51196 | ❌ no se repite en julio |
| 13f | + T por altura (−0.1 K/km) | 0.51338 | ✅ |
| 14 | + FNO (`fno_v1`) | 0.51424 | ✅ |
| 15 | + `fno_u2` | 0.51487 | ✅ |
| 16 | + ciclo diario de RH −8 % | 0.51483 | ❌ |
| 17 | + `fno_u2w` | 0.51503 | ✅ (puesto 6) |
| 18b | + RH según la anomalía sinóptica | 0.51409 | ❌ funcionaba en may/jun, no en julio |
| 18 | #17 con 10 semillas en las 3 FNO (`sub_18_fno10s_corr`, subido el 3-12) | 0.51506 | ✅ (+0.00003: igual que el #17 dentro del ruido; candidato a final por las semillas extra) |
| 19 | #18 + mezcla propia a las 00 UTC (`sub_19_h00`, 4-12): el WRF se reinicia a las 00 UTC y ahí los pesos globales no sirven; pesos por variable solo para esa hora con ridge y análogos como candidatos (`b4_hora00.py`, `armar_19_h00.py`; 46 días +0.0013, IC90 [+0.0008, +0.0021]) | 0.51564 | ✅ (+0.00058) |
| 20 | #19 + `fno_an` (FNO sobre análogos, 5 semillas) + especialista `h00` a las 00 UTC (`sub_20_fnoan_h00`, `armar_20.sh`, 4-12; 46 días +0.00231 vs +0.00131 del #19) | 0.51605 | ✅ (+0.00041) |
| 21 | #20 + especialista del arranque del WRF a las 03 UTC (`sub_21_h0006`, `armar_21_horas.py`, 4-12): t3c entrenada solo con 00–06 UTC; a las 03 UTC P = P_20 + α_v·(S − P_global), α ≈ 0.41–0.42 por variable (`b7_especialistas_hora.py`; 46 días +0.00117, IC90 [+0.0009, +0.0014]) | **0.51706** | ✅ **mejor** (+0.00101, igual que el CV) |
| 22 | #21 + cabeza lineal local (`sub_22`, `experiments/colas/armar_22.sh`, 5-12): miembros globales nuevos `t3c_lc4` y `vesp_lc4` (U-Net + combinación lineal propia de cada píxel de las 4×4 celdas GFS vecinas, it. 62/65/67), núcleo lineal del WPS `n00` en la mezcla propia de las 00 UTC (it. 54) y promedio de 3 especialistas 00–06 UTC en el α de las 03 UTC (it. 64). 46 días +0.00352 IC90 [+0.0030, +0.0040] sobre el #20 (#21: +0.00117) | 0.51792 | ✅ (+0.00086 sobre el #21) |
| 23 | #22 + núcleo lineal por hora con recencia y U-Net sobre análogos (`sub_23`, `experiments/colas/armar_23.sh`, 5-12): miembros globales nuevos `nh24w25` (por píxel, variable y hora: ridge sobre las 4×4 celdas GFS vecinas × lags t−2..t+2, horas h±1, pesos de recencia con vida media 25 d; CPU, `m12_nucleo00.py`; it. 75/81/82) y `an_lc4` (U-Net + cabeza local sobre la base de análogos, it. 74). 46 días +0.00528 IC90 [+0.0044, +0.0061] sobre el #20 (#22: +0.00352) | 0.51957 | ✅ (+0.00165 sobre el #22) |
| **24** | **#23 + dos núcleos lineales por hora más** (`sub_24`, `experiments/colas/armar_24.sh`, 5-12): `nh24vw` (viento cruzado: U y V desde U,V) y `nh24k6w` (6×6 celdas vecinas), ambos con recencia 25 d (it. 87/88). 46 días +0.00656 IC90 [+0.0055, +0.0076] sobre el #20 (#23: +0.00528) | **0.52100** | ✅ (+0.00143 sobre el #23) |
| 25 | #24 + `nhw_lc4` (U-Net + lc4 sobre el núcleo por hora con recencia, it. 94) + α a las 03 UTC con el promedio de especialistas 00–06 sobre GFS y sobre la base núcleo (it. 133/135) + **α común a las 09, 12, 18 y 21 UTC** con especialistas sobre la base núcleo (`h0914nhw`, `h1823nhw`; α RH 0.19, T 0.29, U 0, V 0; it. 146) (`sub_25`, `experiments/colas/armar_25.sh`, 5-12). 46 días +0.00782 sobre el #20 en la escala justa de 5 semillas (#24: +0.00639) | 0.52082 | ❌ (−0.00018 frente al #24: la mejora de la validación no aparece en el LB público; dentro del ruido) |
| 26 | #25 + **ventanas centradas en el α común** (it. 151): 09 UTC ← `h0612nhw` (06–12) y 18 UTC ← `h1521nhw` (15–21); 12 y 21 UTC siguen con h0914nhw y h1823nhw; α común (RH, T, U, V) = 0.186 / 0.343 / 0.011 / 0 (`sub_26`, `experiments/colas/armar_26.sh`, 6-12). 46 días +0.008020 sobre el #20 (#25: +0.007816), los tres folds mejoran; no alcanzaba la barra de envío (#25 + 0.001): se subió a pedido de Mauricio como candidato a la selección final | 0.52061 | ❌ (−0.00021 frente al #25, −0.00039 frente al #24: tercera mejora seguida de la validación que baja en el LB público) |
| 27 / 28 | Sondas P1 (`GUIA_HACIA_053.md` §3.5): #24 con solo U (27) o solo V (28) estirado λ = −0.07 (P + λ·(S − P)); `experiments/p1_estirar_viento.py` (7-12) | 0.52128 / 0.52114 | ✅ ambas suben (+0.00028 / +0.00014): λ* U −0.053, V −0.048 |
| **29** | **#24 + `nhw_lc4` global (P2, it. 183) + `t3sn` = t3c sin relieve ni lugar (it. 182) + viento estirado 0.7·λ* (U −0.037, V −0.034; it. 181)** (`sub_29`, `experiments/colas/armar_29.sh`, 7-12). b7 46 días +0.007615 vs +0.006388 del #24 (+0.00123), los tres folds mejoran | **0.52218** | ✅ **mejor** (+0.00118 sobre el #24) |
| **30** | **#29 con `nhw_lc4` → `nhw_lc4_sn` (sin relieve ni lugar; it. 186)** (`sub_30`, `experiments/colas/armar_30.sh`, 7-12). b7 46 días +0.008032 vs +0.007615 del #29, los tres folds mejoran | **0.52232** | ✅ **mejor** (+0.00014 sobre el #29) |
| **31** | **#30 con `t3sn` de 10 semillas (5–9 entrenadas en las laptops; it. 192)** (`sub_31`, `experiments/colas/armar_31.sh`, 7-12). b7 46 días +0.008265 vs +0.008032 del #30 (F1 y F2 mejoran, F3 igual) | **0.52250** | ✅ **mejor** (+0.00018 sobre el #30) |
| 32 | #31 con la validación de `vesp` de 10 semillas (it. 203; el test no cambia, solo los pesos de U y V) (`sub_32`, `experiments/colas/armar_32.sh`, 7-12). b7 46 días +0.008384 vs +0.008265 del #31, los tres folds mejoran | 0.52236 | ❌ (−0.00014 frente al #31): mover solo pesos no se traslada |
| 33 | Final B candidata: configuración de la it. 197 (α por hora a las 03, 09, 12, 18 y 21 UTC con α común, como el #26) con los miembros del #31 + viento estirado (`sub_f197`, `experiments/colas/armar_f197.sh`, 7-12). b7 46 días +0.008874 vs +0.008265 del #31 | 0.52209 | ❌ (−0.00041 frente al #31): cuarta vez que el α por hora de 09–21 UTC baja el público (#25, #26, #33); no sirve como final B |
| 34 / 35 | Sondas de amplitud de T y RH (it. 221): #31 con T estirado λ = −0.04 (34) o RH estirado λ = −0.02 (35), `p1_estirar_viento.py sonda` | 0.52210 / 0.52200 | ❌ ambas bajan (−0.00040 / −0.00050): T ya está calibrada (λ* ≈ −0.001); RH pide acercarse a la climatología (λ* ≈ +0.03), sobre todo por un sesgo propio del público. No se aplica nada |
| 36 | **#31 + ResNet-34 preentrenada sin relieve ni lugar** como miembro global (it. 217; pesos de ImageNet de torchvision; validación s5–9, final s0–4; `experiments/colas/armar_36.sh`) | **0.52362** | ✅ **+0.00112** (juez +0.000559: se trasladó al ~200 %). Peso en la mezcla RH 0.10, T 0.29, U 0.22, V 0.24 |
| 37 | **#36 + ResNet-18 preentrenada sin relieve ni lugar** (it. 225; 5 semillas, PC; `experiments/colas/armar_37.sh`) | **0.52375** | ✅ **+0.00013** (juez +0.000269: ~50 %). Pesos rn34 / rn18: RH 0 / 0.23, T 0.28 / 0.01, U 0.20 / 0.04, V 0.08 / 0.27 |
| 38 / 39 | Sondas del viento sobre el #37 (it. 233): U o V estirados λ = −0.04 más, `p1_estirar_viento.py sonda` | 0.52373 / 0.52371 | ❌ las dos bajan apenas (−0.00002 / −0.00004): el estiramiento vigente (U −0.037, V −0.034) ya está cerca del óptimo; no se toca |

| 40 | Sonda P6 (it. 246): #37 con rn18 → ½·rn18 + ½·ConvNeXt-T preentrenada de 20 épocas (it. 245; juez F2 +0.00063, F3 +0.00060, **F1 −0.00050**) | 0.52356 | ❌ (−0.00019): ruido; lo que ConvNeXt gana en junio no aparece en julio–agosto. El F1 (mayo) sigue vetando |

| 41 | **#37 + EDSR preentrenada (superresolución) como miembro global** (it. 272; EDSR-baseline ×2 de DIV2K, procesa a resolución completa; 5 semillas; `experiments/colas/armar_41.sh`). Juez 46 días +0.000344, mejora F1, F2 y F3. En la mezcla final solo cambia U y V | 0.52367 | ≈ (−0.00008): dentro del ruido del público; candidato a final por CV |

| 42 | **#41 + EDSR con 30 épocas** (it. 283; red residual a resolución completa, 5 semillas; `experiments/colas/armar_42.sh`). Juez 46 días +0.000599 sobre el #41, mejora F1, F2 y F3. En la mezcla final cambia T, U y V | **0.52402** | **+0.00027 sobre el #37: nuevo mejor** |

| 43 | **#42 + EDSR con el cuerpo a 0.3 × lr y 30 épocas** (it. 288; 5 semillas; `experiments/colas/armar_mas.sh`). Juez 46 días +0.000523 sobre el #42, mejora F1, F2 y F3. Cambia T, U y V | **0.52437** | **+0.00035 sobre el #42 (+0.00062 sobre el #37): nuevo mejor** |

| 44 | **#43 + EDSR con el cuerpo a 0.3 × lr y 40 épocas** (it. 289; 5 semillas; `experiments/colas/armar_mas.sh`). Juez 46 días +0.000457 sobre el #43, mejora F1, F2 y F3 | **0.52455** | **+0.00018 sobre el #43: mejor LB público** |
| 45 | **#44 + EDSR con relieve (DEM) como entrada** (it. 298; 5 semillas). Juez 46 días +0.000335 sobre el #44, mejora F1, F2 y F3; el mejor en validación (cribado del ensamble 0.5198 · 0.5059) | 0.52450 | ≈ (−0.00005 frente al #44: ruido) |

**Finales elegidas (8-dic):** **#44** (mejor LB público, 0.52455) y **#45** (mejor en validación local, 0.52450). Se arman con `experiments/colas/armar_final.sh 44|45`; el rearmado del #45 es idéntico al CSV enviado (`experiments/logs/armar_final_45_verificacion.txt`). Recetas: `docs/modelo/RECETAS_FINAL_45.md`.

## Dónde está el detalle

- `docs/modelo/registor.md`: registro cronológico de cada experimento y submission, con la regla de aceptación escrita antes de correr.
- `docs/modelo/MODELO_17.md`: composición del #17, cómo reproducirlo y lista de lo que **no** funcionó.
- `submissions/*.json`: miembros de la mezcla y pesos por variable de cada envío.
