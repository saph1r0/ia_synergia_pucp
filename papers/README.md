# Papers · optimización explicable (ver `experiments/investigacion_papers.md`)

Los PDF se descargan desde sus fuentes. El PDF de Li et al. (2020) se incluye con atribución y licencia CC BY 4.0.
Para regenerar la carpeta, descargar desde los enlaces.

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

## Referencias adicionales

| PDF local | Artículo | Aplicación al reto |
|---|---|---|
| [PDF en arXiv](https://arxiv.org/pdf/1201.2612) | Schuhen, Thorarinsdottir y Gneiting (2012), *Ensemble Model Output Statistics for Wind Vectors*. [Artículo](https://arxiv.org/abs/1201.2612) | El modelo calibra conjuntamente U y V y representa su dependencia según la dirección prevista. Para el reto, evaluar una adaptación determinista: aprender una corrección lineal regularizada de ambas componentes que permita que U contribuya a corregir V y viceversa. Compararla con la recalibración E4 del ensamble usando predicciones fuera de muestra y RMSE de cada componente por bloque. |
| [PDF incluido](Li2020_robust_importance_weighting.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Li, Lam y Prusty (2020), *Robust Importance Weighting for Covariate Shift*. [Artículo](https://proceedings.mlr.press/v108/li20b.html) | Combina una regresión con una corrección reponderada de sus residuos para estimar cantidades en la distribución objetivo. Para el reto, permite evaluar si un candidato que gana en validación general también gana bajo una mezcla de regímenes similar al test. Aplicar la idea al MSE fuera de muestra por variable, con descriptores GFS por hora y validación por bloques. Comparar con la estimación simple ponderada de E1 y comprobar el solapamiento de regímenes. |
