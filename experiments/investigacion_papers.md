# Investigación · Papers para optimizar el modelo de forma explicable

Fecha: 29-11-2026. Punto de partida: sub #2 = R19 (U-Net residual EMA, 5 semillas) + LightGBM, CV 0.4672, LB 0.46977.

## 1. Diagnóstico propio (de `registor.md` y `informe_D10_viento.md`)
| # | Problema medido | Evidencia |
|---|---|---|
| P1 | **Cambio de distribución train → test** | Test (2 jul–4 ago) más seco (58 % vs 33 % de horas), más ventoso (53 % vs 33 %) y con más viento del E (71 % vs 50 %). F3 solo tiene 30 de 112 horas de viento fuerte. |
| P2 | **El viento fuerte se subestima** | Ridge: −1.5 a −4.5 m/s cuando el viento real supera 6 m/s. El 20 % de los píxeles = 45 % de la pérdida del viento; la vertiente oeste = 75 %; la peor hora es 21 UTC. |
| P3 | **Pocos datos por celda: más capacidad sobreajusta** | Más lags (R16), U-Net más ancha (R15) y peso por hora (R17) empeoran. |

## 2. Papers y qué tomamos de cada uno
| Paper | Idea | Cómo se aplica aquí | Problema |
|---|---|---|---|
| Höhlein et al. 2020, *A comparative study of CNN models for wind field downscaling*, Meteorol. Appl. ([arXiv 2008.12257](https://arxiv.org/abs/2008.12257v2)) | DeepRU: U-Net con bloques residuales + campos estáticos de alta resolución; supera a la regresión multilineal en relieve complejo (Alpes). | **Ya es la base de m7.** Confirma que no hace falta cambiar de arquitectura: las ganancias vienen de cómo se entrena y combina. | P3 |
| Mardani et al. 2023/2025, *Residual Corrective Diffusion (CorrDiff)* ([arXiv 2309.15214](https://arxiv.org/abs/2309.15214v4)); Sun et al. 2025 (CorrDiff sobre CMA-GFS a 3 km, [arXiv 2512.05377](https://arxiv.org/html/2512.05377v2)) | Regresión (U-Net, media) + difusión que modela el residuo para recuperar detalle y extremos. | **No se adopta la difusión**: la métrica es RMSE, y para RMSE lo óptimo es la media condicional (la parte de regresión, que ya tenemos). La difusión mejora el espectro y el CRPS, no el RMSE. Sí respalda el diseño "base + corrección residual". | — |
| Shimodaira 2000 (*J. Stat. Plan. Inference*); Sugiyama et al. 2007, importance weighting ante *covariate shift* | Si p(x) cambia pero p(y\|x) no, se reponderan las muestras del train por p_test(x)/p_train(x). | **E1**: peso de cada hora = p_test/p_train de su régimen (humedad × viento × sector E), calculado **solo con el GFS** (la entrada), que sí existe para el test. Se explica en una frase: "entrenamos como si el train tuviera la mezcla de días del test". | P1 |
| Steininger et al. 2021, *Density-based weighting for imbalanced regression* (DenseLoss, Mach. Learn.); citado para viento en [NPG 2023](https://npg.copernicus.org/articles/30/553/2023/) | La pérdida se pondera por la rareza del valor objetivo: los extremos pesan más. | **E2**: peso por píxel en U y V según la rareza de la velocidad real, w ∝ densidad^(−α), con α ∈ {0.5, 1}. | P2 |
| Pérdidas para extremos del viento (MSE contrae la amplitud; [OpenReview](https://openreview.net/pdf/fba80e75922e93c8ec08000c4dca9f920a003123.pdf); Wiener-L1 en [NPG 2023](https://npg.copernicus.org/articles/30/553/2023/)) | MSE encoge las componentes de alta frecuencia y la amplitud de los extremos. | Explica el sesgo P2. **E4** lo corrige post-hoc con Y ≈ a·P + b por (vertiente, hora): dos números por celda, legibles. Las pérdidas espectrales/Wiener se descartan porque empeoran el RMSE. | P2 |
| Schulz & Lerch 2022, *ML methods for postprocessing ensemble forecasts of wind gusts* ([arXiv 2106.09512](https://arxiv.org/pdf/2106.09512)) | Los modelos "localmente adaptativos" (por estación/zona) superan a los globales. | **E3**: pesos del ensamble por (variable, vertiente E/O, bloque horario 00–09 / 12–21 UTC) en vez de solo por variable. La tabla de pesos se puede leer directamente. | P2, P3 |
| González-Abad, Baño-Medina & Gutiérrez 2023, *Using explainability to inform statistical downscaling based on deep learning beyond standard validation approaches*, JAMES ([arXiv 2302.01771](https://arxiv.org/pdf/2302.01771)); versión U-Net en [ICLR 2022 AI4ESS](https://ai4earthscience.github.io/iclr-2022-workshop/camera_ready/iclr_2022_ai4ess_13.pdf) | Mapas de saliencia agregados (ASM) y de dispersión (SDM): revelan modelos que aciertan por motivos equivocados (miran lejos o a artefactos). | **X1 parte 4**: Integrated Gradients agregado en píxeles clave (cresta, valle, peor píxel de viento). Debe concentrarse cerca del píxel y en GFS + relieve. | Explicabilidad |
| Rampal et al. 2022, *High-resolution downscaling with interpretable deep learning: rainfall extremes over New Zealand*, Weather Clim. Extremes ([DOAJ](https://doaj.org/article/7cdf657bd73142f7bd8230dbf4abdc09)) | CNN interpretable en relieve muy complejo, con atribuciones físicamente coherentes. | Modelo de cómo reportar la explicabilidad en terreno andino. | Explicabilidad |
| Sundararajan et al. 2017, *Axiomatic attribution for deep networks* (Integrated Gradients); Lundberg et al. 2020 (TreeSHAP) | Atribuciones con garantías (completitud) para redes y árboles. | X1 partes 4 y 5. TreeSHAP sale de `pred_contrib` de LightGBM, sin dependencias nuevas. | Explicabilidad |
| Rosales et al. 2022, WRF en la cuenca del río Santa, Atmosphere 13(2):344 ([MDPI](https://mdpi.com/2073-4433/13/2/344)); póster de WRF en el valle de Llanganuco ([AGU 2015](https://agu.confex.com/agu/fm15/webprogram/Paper64126.html)) | Viento de ladera ascendente a media tarde que decae al anochecer; los vientos de valle convergen con el flujo del E en altura. | Explicación física de por qué 21 UTC (16 h local) y la vertiente oeste concentran el error: el GFS de 27 km no resuelve la circulación de valle. Justifica los grupos de E3/E4. | P2 |
| Generalización fuera de distribución en downscaling ([arXiv 2510.13722](https://arxiv.org/html/2510.13722v1)) | Los downscalers con DL pierden calidad fuera de su dominio de entrenamiento. | Motiva E1: nuestro "fuera de dominio" es temporal (estación seca). | P1 |

## 3. Experimentos propuestos (reglas en `registor.md`, sección "Tanda E")
| id | qué | archivo / flag | una frase para explicarlo |
|---|---|---|---|
| E1 | Importance weighting por régimen | `m7 --peso-regimen` | "Las horas del train que se parecen al test pesan más." |
| E2 | Peso por rareza del viento (α 0.5, 1) | `m7 --peso-viento α` | "Los vientos fuertes, raros en el train y comunes en el test, pesan más en la pérdida." |
| E3 | Ensamble por vertiente × bloque horario | `m10 --grupos vertiente,bloque` | "Cada modelo pesa distinto de día y de noche, y a cada lado de la cordillera." |
| E4 | Recalibración lineal del viento | `m10 --recal-viento` | "Si el modelo da 6 m/s donde el WRF da 7.5, se estira la predicción (a > 1)." |

Se descartan: la difusión (no mejora el RMSE), las pérdidas espectrales, más lags, una red más ancha y los transformers (con unas 120 muestras por celda y hora sobreajustan; ver P3).

## 4. Explicabilidad (`x1_explicabilidad.py` → `informe_X1_explicabilidad.md`)
1. Mapas de "confianza en el GFS" del ridge por hora y relieve.
2. Error por régimen, vertiente, relieve, banda de altura y hora (%pérdida vs %muestras), más el sesgo del viento por rango.
3. Importancia por permutación de grupos de canales de la U-Net.
4. Integrated Gradients agregado (ASM) en cresta, valle y el peor píxel de viento.
5. TreeSHAP del LightGBM residual.
