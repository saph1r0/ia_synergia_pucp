# Papers · optimización explicable (ver `docs/modelo/investigacion_papers.md`)

Los PDF no se suben a GitHub (pesan ~117 MB y algunos no permiten redistribución): están en `.gitignore`.
Para regenerar la carpeta, descargar desde los enlaces.

## Artículo base del reto
| archivo sugerido | paper | enlace |
|---|---|---|
| 00_Carhuancho2025_IA_WRF_Andes.pdf | Carhuancho, Villanueva, Yarleque, Principe y Castromonte 2025 · *Generating high-resolution climate data in the Andes using artificial intelligence: A lightweight alternative to the WRF model* (Artificial Intelligence in Geosciences 6, 100143; acceso abierto, CC BY 4.0). Regiones R1/R2/R3, R2 con el mayor error del viento (Tabla 7). Se usa en `docs/modelo/APORTE_R2_VIENTO.md` y `docs/modelo/RESUMEN_MODELO_24.md` | https://doi.org/10.1016/j.aiig.2025.100143 |

| archivo | paper | enlace |
|---|---|---|
| 01 | Höhlein et al. 2020 · CNN para downscaling de viento (DeepRU) | https://arxiv.org/abs/2008.12257 |
| 02 | Mardani et al. · CorrDiff, difusión residual correctiva | https://arxiv.org/abs/2309.15214 |
| 03 | Sun et al. 2025 · CorrDiff sobre CMA-GFS a 3 km | https://arxiv.org/abs/2512.05377 |
| 04 | González-Abad et al. 2023 · XAI para downscaling (JAMES) | https://arxiv.org/abs/2302.01771 |
| 05 | González-Abad et al. 2022 · interpretabilidad con U-Net (ICLR AI4ESS) | https://ai4earthscience.github.io/iclr-2022-workshop/camera_ready/iclr_2022_ai4ess_13.pdf |
| 07 | Steininger et al. 2021 · DenseLoss, regresión desbalanceada | https://doi.org/10.1007/s10994-021-06023-5 |
| 08 | Sugiyama et al. 2007 · covariate shift e importance weighting (JMLR) | https://www.jmlr.org/papers/volume8/sugiyama07a/sugiyama07a.pdf |
| 09 | Schulz & Lerch 2022 · posprocesamiento de ráfagas de viento | https://arxiv.org/abs/2106.09512 |
| 10 | NPG 2023 · funciones de pérdida para downscaling de viento | https://npg.copernicus.org/articles/30/553/2023/ |
| 12 | Sundararajan et al. 2017 · Integrated Gradients | https://arxiv.org/abs/1703.01365 |
| 13 | Lundberg et al. 2020 · TreeSHAP | https://arxiv.org/abs/1905.04610 |
| 15 | Generalización fuera de distribución en downscaling | https://arxiv.org/abs/2510.13722 |

## Faltan (bajar a mano desde el navegador; el sitio bloquea descargas automáticas)
| archivo sugerido | paper | enlace |
|---|---|---|
| 06_Rampal2022_interpretable_DL_NZ.pdf | Rampal et al. 2022 · downscaling interpretable, Nueva Zelanda (Weather Clim. Extremes, acceso abierto) | https://doaj.org/article/7cdf657bd73142f7bd8230dbf4abdc09 |
| 11_gradient_penalized_loss_wind_extremes.pdf | Pérdida penalizada por gradiente para extremos de viento | https://openreview.net/pdf/fba80e75922e93c8ec08000c4dca9f920a003123.pdf |
| 14_Rosales2022_WRF_Santa_basin.pdf | Rosales et al. 2022 · WRF en la cuenca del Santa (Atmosphere, acceso abierto) | https://www.mdpi.com/2073-4433/13/2/344 |
| — | Shimodaira 2000 · covariate shift (J. Stat. Plan. Inference, de pago) | https://doi.org/10.1016/S0378-3758(00)00115-4 |
| — | Llanganuco, WRF en valle (AGU 2015, solo resumen, sin PDF) | https://agu.confex.com/agu/fm15/webprogram/Paper64126.html |

## Plan v5.1 (29-11) · docs/referencias/papers nuevos por idea (ver `docs/modelo/plan_v5_investigacion.md`)
Revisados por resumen o búsqueda; los marcados con ⚠️ tienen la cita de memoria y hay que verificar el enlace.

| archivo sugerido | paper | idea | enlace |
|---|---|---|---|
| 16_Shi2015_ConvLSTM.pdf | Shi et al. 2015 · Convolutional LSTM Network (NeurIPS) | I1 | https://arxiv.org/abs/1506.04214 |
| 17_Ballas2015_ConvGRU.pdf | Ballas et al. 2015 · Delving Deeper into Convolutional Networks for Learning Video Representations (ConvGRU) | I1 | https://arxiv.org/abs/1511.06432 |
| 18_Afshari2023_WRF_emulador_hora.pdf | Afshari, Vogel y Chockalingam 2023 · U-Net espacio-tiempo que emula la temperatura horaria del WRF (Remote Sensing 15:4447) | I1 | https://www.mdpi.com/2072-4292/15/18/4447 |
| 19_DL4DS_2022.pdf | DL4DS 2022 · Deep Learning for empirical DownScaling, revisión de redes para downscaling (incluye ConvLSTM y ConvGRU) | I1 | https://arxiv.org/abs/2205.08967 |
| 20_Lian2024_TerraWind.pdf | Lian et al. 2024 · TerraWind: downscaling de viento en relieve complejo (GRL 51, e2024GL112124) | I2 | https://doi.org/10.1029/2024GL112124 |
| 21_Winstral2002_Sx.pdf | Winstral, Elder y Davis 2002 · índice de abrigo Sx (J. Hydrometeorology 3) ⚠️ | I2 | https://doi.org/10.1175/1525-7541(2002)003<0524:SMOWRU>2.0.CO;2 |
| 22_Dujardin2022_WindTopo.pdf | Dujardin y Lehning 2022 · Wind-Topo (QJRMS) ⚠️ | I2 | https://doi.org/10.1002/qj.4265 |
| 23_LeToumelin2023_viento_relieve.pdf | Le Toumelin et al. 2023 · Emulating the adaptation of wind fields to complex terrain with deep learning (AIES) ⚠️ | I2 | buscar por título |
| 24_Liu1999_NCL.pdf | Liu y Yao 1999 · Ensemble learning via negative correlation (Neural Networks 12) ⚠️ | I5 | https://doi.org/10.1016/S0893-6080(99)00073-8 |
| 25_Brown2005_diversidad.pdf | Brown, Wyatt y Tiňo 2005 · Managing diversity in regression ensembles (JMLR 6) | I5 | https://www.jmlr.org/papers/volume6/brown05a/brown05a.pdf |
| 26_Reeve2018_NCL_profundo.pdf | Reeve y Brown 2018 · Diversity and degrees of freedom in regression ensembles | I5 | https://arxiv.org/abs/1803.00314 |
| 27_Xie2020_NoisyStudent.pdf | Xie et al. 2020 · Self-training with Noisy Student (CVPR) | I7 | https://arxiv.org/abs/1911.04252 |
| 28_Ruder2018_semisup_shift.pdf | Ruder y Plank 2018 · Strong baselines for neural semi-supervised learning under domain shift | I7 | https://arxiv.org/abs/1804.09530 |
| 29_TASFAR2023_regresion.pdf | Adaptación de dominio sin fuente para regresión (TASFAR) | I7 | https://arxiv.org/abs/2312.00540 |
| 30_Perez2024_Swin_vs_UNet.pdf | Pérez et al. 2024 · Swin v2 frente a U-Net para downscaling (CERRA) | arquitectura (descartada por ahora) | https://arxiv.org/abs/2410.12728 |
| 31_neural_operators_downscaling.pdf | Operadores neuronales frente a Swin en downscaling *zero-shot* (Environmental Data Science, 2025) | arquitectura | https://www.cambridge.org/core/product/70E4F46811337C0DF5BC99AEEB696544 |
| 32_emulacion_regional_km.pdf | AI-based Regional Emulation for Kilometer-Scale Dynamical Downscaling (2026) | I1 | https://arxiv.org/abs/2602.18646 |
| 33_ViT_multivariable_RCM.pdf | Vision Transformers for Multi-Variable Climate Downscaling (2025) | arquitectura | https://arxiv.org/abs/2506.22447 |

## Plan v6 (29-11, noche) · docs/referencias/papers para las soluciones F, A, G y D (ver `docs/modelo/registor.md`, "Plan v6")
Buscados con el contexto de las fallas del #9 y revisados contra el PDF (DOI o arXiv leídos del propio archivo).

| archivo | paper | solución | enlace |
|---|---|---|---|
| 34_Liu2023_DSAF_NWP_downscaling.pdf | Liu et al. 2023 · DSAF: corrección y downscaling en dos etapas con pesos por incertidumbre (más ganancia en viento) | A · multitarea | https://arxiv.org/abs/2312.12476 |
| 35_Sha2020_UNet_AE_downscaling_terreno.pdf | Sha, Gagne, West y Stull 2020 · UNet-AE: salida extra que reconstruye el relieve (JAMC 59) | A · multitarea | https://doi.org/10.1175/JAMC-D-20-0057.1 |
| 36_Wang2023_multitarea_precipitacion_GMD.pdf | Wang, Tian y Carroll 2023 · tarea auxiliar de clasificación de lluvia; advierte que la ganancia puede ser marginal (GMD 16) | A · multitarea | https://gmd.copernicus.org/articles/16/535/2023/ |
| 37_Serifi2021_downscaling_espaciotemporal.pdf | Serifi, Günther y Ban 2021 · downscaling espacial y temporal con redes que predicen el error (Front. Clim. 3) | A · multitarea | https://doi.org/10.3389/fclim.2021.656479 |
| 38_Kendall2018_multitarea_incertidumbre.pdf | Kendall, Gal y Cipolla 2018 · pesar las pérdidas de cada tarea por su incertidumbre (CVPR) | A · multitarea | https://openaccess.thecvf.com/content_cvpr_2018/html/Kendall_Multi-Task_Learning_Using_CVPR_2018_paper.html |
| 39_Rasp_Lerch2018_embeddings_postproceso.pdf | Rasp y Lerch 2018 · embeddings aprendidos por estación en posproceso (= nuestro mapa estático) | ya aplicado | https://arxiv.org/abs/1805.09091 |
| 40_Horat2024_embedding_hora_solar.pdf | Horat, Klerings y Lerch 2024 · embedding por hora del día en pronóstico solar | B/F | https://arxiv.org/abs/2406.04424 |
| 41_Getter2024_CNN_viento_superresolucion.pdf | Getter, Bessac, Rudi y Feng 2024 · CNN de superresolución de viento; la hora codificada empeora fuera de la región de entrenamiento (AIES 3) | F (advertencia) | https://journals.ametsoc.org/view/journals/aies/3/1/AIES-D-23-0009.1.xml |
| 42_Dupuy2021_vientos_valle_ANN.pdf | Dupuy et al. 2021 · vientos de valle: las mejores entradas son estabilidad (Δθ), viento, radiación neta y humedad; la hora no quedó (Atmosphere 12) | **F y G** | https://www.mdpi.com/2073-4433/12/2/128 |
| 43_Chinyoka2021_viento_valle_ANN.pdf | Chinyoka, Hedde y Steeneveld 2021 · ANN para viento en un valle no resuelto; fallan en las transiciones de mañana y tarde (Wea. Forecasting 36) | F | https://doi.org/10.1175/WAF-D-21-0054.1 |
| 44_Dutra2020_lapse_rate_downscaling.pdf | Dutra et al. 2020 · gradiente vertical de temperatura variable para downscaling (Earth Space Sci.) | G | https://doi.org/10.1029/2019EA000984 |
| 45_Dupuy2023_CNN_viento_NPG.pdf | Dupuy, Durand y Hedde 2023 · CNN para viento WRF 9→1 km en los Alpes (NPG 30); = archivo 10 de la lista original | ya en la lista | https://doi.org/10.5194/npg-30-553-2023 |
| 46_Dujardin2022_WindTopo.pdf | Dujardin y Lehning 2022 · Wind-Topo (QJRMS); DOI verificado | ya en la lista | https://doi.org/10.1002/qj.4265 |
| 47_Druel2025_radiacion_terreno_complejo.pdf | Druel et al. 2025 · radiación en terreno complejo desde el DEM: pendiente, orientación, sombras y cielo visible (Biogeosciences 22) | **F** | https://doi.org/10.5194/bg-22-1-2025 |
| 48_Harder2023_restricciones_duras.pdf | Harder et al. 2023 · restricciones duras en downscaling (JMLR 24); prioridad baja | — | https://jmlr.org/papers/v24/23-0158.html |
| 49_Dryden2022_spatial_MoE.pdf | Dryden y Hoefler 2022 · Spatial Mixture-of-Experts: un peso por experto y por lugar (NeurIPS) | D | https://proceedings.neurips.cc/paper_files/paper/2022/file/4c5e2bcbf21bdf40d75fddad0bd43dc9-Paper-Conference.pdf |
| 50_Chakraborty2025_MoWE.pdf | Chakraborty et al. 2025 · MoWE: mezcla de expertos meteorológicos por punto de malla | D | https://arxiv.org/abs/2509.09052 |
| 51_Orlova2022_ensembles_pesos_espaciales.pdf | Orlova et al. 2022 · pesos de ensamble que varían en el espacio (U-Net) | D | https://arxiv.org/abs/2211.15856 |
| 52_Sekiyama2023_ensemble_SRCNN_viento.pdf | Sekiyama, Hayashi, Kaneko y Fukui 2023 · ensamble de SRCNN para viento (AIES); DOI verificado | ya aplicado (semillas) | https://doi.org/10.1175/AIES-D-23-0007.1 |
