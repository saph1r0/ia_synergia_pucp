# Papers · índice (SynergIA)

Los PDF no se suben a GitHub (`.gitignore`: pesan y varios no permiten redistribución). Para regenerar la carpeta,
descargarlos desde los enlaces. ✅ = PDF en esta carpeta · ⬇️ = bajar a mano (el sitio bloquea descargas automáticas).

Numeración: 01–15 Tanda E (`experiments/investigacion_papers.md`) · 16–33 Plan v5.1 de Angelo
(`feat/angelo:experiments/plan_v5_investigacion.md`) · 34–46 búsqueda nueva para las 6 preguntas del plan v5.1.

## 01–15 · Tanda E (optimización explicable)
| # | paper | enlace | |
|---|---|---|---|
| 01 | Höhlein et al. 2020 · CNN para downscaling de viento (DeepRU) | https://arxiv.org/abs/2008.12257 | ✅ |
| 02 | Mardani et al. · CorrDiff, difusión residual correctiva | https://arxiv.org/abs/2309.15214 | ✅ |
| 03 | Sun et al. 2025 · CorrDiff sobre CMA-GFS a 3 km | https://arxiv.org/abs/2512.05377 | ✅ |
| 04 | González-Abad et al. 2023 · XAI para downscaling (JAMES) | https://arxiv.org/abs/2302.01771 | ✅ |
| 05 | González-Abad et al. 2022 · interpretabilidad con U-Net (ICLR AI4ESS) | https://ai4earthscience.github.io/iclr-2022-workshop/camera_ready/iclr_2022_ai4ess_13.pdf | ✅ |
| 06 | Rampal et al. 2022 · downscaling interpretable, Nueva Zelanda (Weather Clim. Extremes) | https://doaj.org/article/7cdf657bd73142f7bd8230dbf4abdc09 | ⬇️ |
| 07 | Steininger et al. 2021 · DenseLoss, regresión desbalanceada | https://doi.org/10.1007/s10994-021-06023-5 | ✅ |
| 08 | Sugiyama et al. 2007 · covariate shift e importance weighting (JMLR) | https://www.jmlr.org/papers/volume8/sugiyama07a/sugiyama07a.pdf | ✅ |
| 09 | Schulz & Lerch 2022 · posprocesamiento de ráfagas de viento | https://arxiv.org/abs/2106.09512 | ✅ |
| 10 | NPG 2023 · funciones de pérdida para downscaling de viento | https://npg.copernicus.org/articles/30/553/2023/ | ✅ |
| 11 | Pérdida penalizada por gradiente para extremos de viento | https://openreview.net/pdf/fba80e75922e93c8ec08000c4dca9f920a003123.pdf | ⬇️ |
| 12 | Sundararajan et al. 2017 · Integrated Gradients | https://arxiv.org/abs/1703.01365 | ✅ |
| 13 | Lundberg et al. 2020 · TreeSHAP | https://arxiv.org/abs/1905.04610 | ✅ |
| 14 | Rosales et al. 2022 · circulación valle–montaña, cuenca del Santa (Atmosphere 13:344, acceso abierto) | https://www.mdpi.com/2073-4433/13/2/344 | ⬇️ |
| 15 | Generalización fuera de distribución en downscaling | https://arxiv.org/abs/2510.13722 | ✅ |

## 16–33 · Plan v5.1 (lista de Angelo; I1 ConvGRU, I2 abrigo, I5 NCL, I7 pseudo-etiquetas)
| # | paper | idea | enlace | |
|---|---|---|---|---|
| 16 | Shi et al. 2015 · ConvLSTM | I1 | https://arxiv.org/abs/1506.04214 | ✅ |
| 17 | Ballas et al. 2015 · ConvGRU | I1 | https://arxiv.org/abs/1511.06432 | ✅ |
| 18 | Afshari et al. 2023 · U-Net espacio-tiempo que emula el WRF horario (Remote Sensing 15:4447) | I1 | https://www.mdpi.com/2072-4292/15/18/4447 | ⬇️ |
| 19 | Gómez González 2022 · DL4DS | I1 | https://arxiv.org/abs/2205.08967 | ✅ |
| 20 | Lian et al. 2024 · TerraWind (GRL) | I2 | https://doi.org/10.1029/2024GL112124 | ⬇️ |
| 21 | Winstral et al. 2002 · índice de abrigo Sx | I2 | https://doi.org/10.1175/1525-7541(2002)003<0524:SMOWRU>2.0.CO;2 | ⬇️ |
| 22 | Dujardin & Lehning 2022 · Wind-Topo (QJRMS) | I2 | https://doi.org/10.1002/qj.4265 | ⬇️ |
| 23 | Le Toumelin et al. 2023 · viento en relieve complejo con DL (AIES) | I2 | buscar por título | ⬇️ |
| 24 | Liu & Yao 1999 · Negative Correlation Learning | I5 | https://doi.org/10.1016/S0893-6080(99)00073-8 | ⬇️ |
| 25 | Brown, Wyatt & Tiňo 2005 · diversidad en ensambles de regresión (JMLR) | I5 | https://www.jmlr.org/papers/volume6/brown05a/brown05a.pdf | ✅ |
| 26 | Reeve & Brown 2018 · diversidad y grados de libertad | I5 | https://arxiv.org/abs/1803.00314 | ✅ |
| 27 | Xie et al. 2020 · Noisy Student | I7 | https://arxiv.org/abs/1911.04252 | ✅ |
| 28 | Ruder & Plank 2018 · semisupervisado con cambio de dominio | I7 | https://arxiv.org/abs/1804.09530 | ✅ |
| 29 | He et al. 2023 · adaptación sin fuente para regresión (TASFAR) | I7 | https://arxiv.org/abs/2312.00540 | ✅ |
| 30 | Pérez et al. 2024 · transformers de super-resolución: dominio completo vs teselas | arquitectura | https://arxiv.org/abs/2410.12728 | ✅ |
| 31 | Operadores neuronales vs Swin en downscaling zero-shot (EDS 2025) | arquitectura | https://www.cambridge.org/core/product/70E4F46811337C0DF5BC99AEEB696544 | ⬇️ |
| 32 | Sha et al. 2026 · emulación regional para downscaling dinámico a km | I1 | https://arxiv.org/abs/2602.18646 | ✅ |
| 33 | ViT multivariable para emular RCM (2025) | arquitectura | https://arxiv.org/abs/2506.22447 | ✅ |

## 34–46 · búsqueda nueva (responde las preguntas 1–6 de `plan_v5_investigacion.md`)
Títulos verificados con la API de arXiv. Qué probar con cada uno: `experiments/analisis_rama_angelo.md`, sección 4.

| # | paper | pregunta | qué aporta | enlace | |
|---|---|---|---|---|---|
| 34 | Havasi et al. 2021 · *Training independent subnetworks for robust prediction* (MIMO, ICLR) | 1 diversidad | M subredes en UNA U-Net (M entradas/salidas), casi el costo de un modelo; miden que los errores son casi independientes | https://arxiv.org/abs/2010.06610 | ✅ |
| 35 | Huang et al. 2017 · *Snapshot Ensembles: Train 1, get M for free* | 1 | ciclos de lr coseno; un miembro por ciclo, gratis | https://arxiv.org/abs/1704.00109 | ✅ |
| 36 | Wen et al. 2020 · *BatchEnsemble* (ICLR) | 1 | ensamble con pesos compartidos + factores de rango 1 por miembro | https://arxiv.org/abs/2002.06715 | ✅ |
| 37 | Fort et al. 2019 · *Deep Ensembles: A Loss Landscape Perspective* | 1 | semillas distintas = modos distintos; snapshots/SWA se quedan en el mismo modo (menos diversidad). Mide la diversidad | https://arxiv.org/abs/1912.02757 | ✅ |
| 38 | Lakshminarayanan et al. 2017 · *Deep Ensembles* (NeurIPS) | 1 | base teórica de promediar semillas | https://arxiv.org/abs/1612.01474 | ✅ |
| 39 | Izmailov et al. 2018 · *SWA* (UAI) | 1 y 2 | promedio de pesos al final del entrenamiento: óptimos más planos, mejor generalización con pocos datos | https://arxiv.org/abs/1803.05407 | ✅ |
| 40 | Garipov et al. 2018 · *Fast Geometric Ensembling* (NeurIPS) | 1 | snapshots con ciclos cortos a lo largo de caminos de bajo error | https://arxiv.org/abs/1802.10026 | ✅ |
| 41 | Krueger et al. 2017 · *Zoneout* (ICLR) | 2 ConvGRU | regulariza el estado recurrente conservándolo al azar; apto para ConvGRU | https://arxiv.org/abs/1606.01305 | ✅ |
| 42 | Gal & Ghahramani 2016 · dropout variacional en RNN (NeurIPS) | 2 | misma máscara de dropout en todos los pasos del día | https://arxiv.org/abs/1512.05287 | ✅ |
| 43 | Li et al. 2016 · *AdaBN* | 6 cambio de régimen | recalcular las estadísticas de BatchNorm con el GFS del test (sin etiquetas) | https://arxiv.org/abs/1603.04779 | ✅ |
| 44 | Rahaman et al. 2019 · *On the Spectral Bias of Neural Networks* (ICML) | 4 viento fuerte | las redes aprenden primero lo suave; explica la contracción de los picos | https://arxiv.org/abs/1806.08734 | ✅ |
| 45 | Doury et al. 2023 · emulador de RCM con DL (Climate Dynamics) | 2 | emulador U-Net de un RCM: diseño de entradas y validación fuera de periodo | https://doi.org/10.1007/s00382-022-06343-9 | ⬇️ |
| 46 | Baño-Medina et al. 2023 · transferibilidad y explicabilidad de emuladores de RCM | 6 | cuándo un emulador extrapola fuera del clima de entrenamiento | https://arxiv.org/abs/2311.03378 | ✅ |

### Física del lugar (sin PDF automático)
| paper | pregunta | enlace |
|---|---|---|
| Helbig et al. 2017 · *Parameterizing surface wind speed over complex topography* (JGR 122:651) | 3 relieve según el flujo: Laplaciano del DEM y pendiente cuadrática media como predictores de aceleración y abrigo | JGR Atmospheres 122:651–667 (buscar por título; DOI sin verificar) |
| Junquas et al. 2018 · influencia de la orografía en el ciclo diario, Andes centrales (Clim. Dyn. 50:3995) | 5 ciclo diario: viento ascendente de día, descendente de noche; canalización por valles | https://doi.org/10.1007/s00382-017-3858-8 |
| Mourre et al. 2016 · WRF y precipitación en la Cordillera Blanca (HESS) | 5 | https://hess.copernicus.org/preprints/12/6635/2015/ |
