# Producto · repositorios públicos que atacan los mismos problemas, y cómo se compara nuestro modelo

**SynergIA · 2-12-2026.** Sigue a `producto_problemas_soluciones.md` (en la rama `feat/product-mau`). Para el modelo interesan sobre todo las secciones 4 (TerraFNO frente a nuestro modelo) y 6 (código de la tesis del paper base). Para cada problema (incendios, heladas, montaña,
salud por frío o calor, lagunas glaciares) se buscó código abierto que intente resolverlo y se respondió:

- si usa un modelo **parecido al nuestro** (downscaling con redes): ¿cuál está mejor preparado para el problema?
- si **no**: ¿qué mejoraría nuestro modelo?, y si la mejora **no es destacable**, se dice.

> **Cómo se buscó.** 21 búsquedas en la API de GitHub (ordenadas por estrellas) más búsquedas web, el 2-12-2026. Se
> leyeron los README (no se ejecutó código). **Las métricas de otros repos son las que declaran sus autores; no se
> verificaron.** Se excluyeron los repositorios de otros equipos de esta hackathon (aparecieron 5 o 6 al buscar
> "Cordillera Blanca" y "downscaling"): no se abrieron, porque las bases prohíben compartir código entre equipos.

---

## 0. Nuestro modelo, como punto de comparación

| | |
|---|---|
| Entrada | GFS 0.25° (~27 km), horas t−2, t−1 y t; en el producto llega desde Open-Meteo (`app/gfs_forecast.py`) |
| Salida | Mapas de **RH, T, U y V a 3 km** (70×35 celdas), **cada hora**, sobre la Cordillera Blanca y alrededores |
| Modelo | Mezcla de U-Net y FNO que corrigen el GFS interpolado (o el ridge), con el relieve como entrada (#17, LB público 0.51503) |
| Objetivo de entrenamiento | La salida del **WRF a 3 km** (no observaciones), feb–jun 2024 |
| Error frente al WRF | T ≈ 0.75–0.95 K y RH ≈ 7.5–9.5 % (estimados con el LB público, `registor.md`); V ≈ 1.5 m/s (sub #3, RMSE/c ≈ 0.7) |
| Referencias propias (CV, `CONTEXTO_SYNERGIA.md` §8) | GFS interpolado **crudo**: T 3.67 K; con corrección fija de 6.5 K/km: 3.62 K (casi no ayuda). GFS interpolado **+ sesgo por píxel y hora**: T 1.28 K, U 1.93, V 1.75 m/s, RH 13.6 % |
| No tiene | Lluvia, ráfagas, nubosidad, radiación, humedad del suelo; celdas de 3 km (el DEM llega a ~5 780 m, el Huascarán tiene 6 768 m) |
| Ventaja propia | Aprende del WRF cómo el relieve cambia T, RH **y viento** hora a hora (valle vs. ladera vs. cresta), sin necesitar estaciones |

**Ojo al comparar:** nuestro error se mide contra el WRF, y el de casi todos los demás contra estaciones o productos
observacionales (PISCO). No son números comparables uno a uno; la comparación de abajo es sobre **qué puede hacer
cada enfoque**, y los números se dan solo como referencia.

---

## 1. Incendios forestales

### Repos encontrados

| Repo | Qué hace | Datos y método | Madurez |
|---|---|---|---|
| [alexanderquispe/incendios-peru](https://github.com/alexanderquispe/incendios-peru) | Tablero de la temporada 2026 en todo el Perú (curso de Data Science, 32 alumnos). Pestaña "Clima y riesgo": **índice de crecimiento a 72 h**, horas críticas y **corredor del viento** | Focos VIIRS, Sentinel-2, WorldPop; clima de **Open-Meteo** (pronóstico horario). Índice = percentil 90 del **FFWI de Fosberg** (usa T, RH y viento) × sequía antecedente; horas críticas = RH < 30 %, ráfaga ≥ 30 km/h, sin lluvia. El propio README dice que usa "un modelo de ~10 km" | **El más completo del Perú.** Publicado en GitHub Pages |
| [fastestShipper/incendios-peru-en-vivo](https://github.com/fastestShipper/incendios-peru-en-vivo) | Mapa 3D en vivo (no oficial) de focos FIRMS e incidentes COEN/COER | T, RH, viento y días sin lluvia de Open-Meteo **en cada incendio activo**; aclara que no es un índice oficial y remite al SENAMHI | Operativo (actualiza cada ~30 min) |
| [av-gomez/incendios-peru-2026](https://github.com/av-gomez/incendios-peru-2026) | Informe de la ola de incendios de octubre de 2026 | Open-Meteo con la **regla 30-30-30** como referencia visual | Trabajo de curso |
| [ItsLouis30/sistema-difuso-incendios-amazonas](https://github.com/ItsLouis30/sistema-difuso-incendios-amazonas) | Índice 0–100 de "preparación preventiva" en Chachapoyas (Amazonas) | **Lógica difusa Mamdani** (192 reglas) con RH mínima, días secos, viento máximo y humedad del suelo; serie **histórica** ERA5 / ERA5-Land 2000–2025 | Completo (API + web + pruebas), pero **sin pronóstico** |
| [karl-dykema/burnwindow](https://github.com/karl-dykema/burnwindow) (EE. UU.) | **Decisión go / no-go para quemas prescritas**, con ventanas horarias "dentro / marginal / fuera" para 5 días | FWI canadiense, NFDRS, KBDI; Open-Meteo + estaciones RAWS/ASOS; umbrales de RH, viento, T, lluvia, ráfagas y FWI que define el usuario | v1.0.8, un solo HTML, GPL-3.0; se declara experimental |
| [ofuhrer/fwi-forecast](https://github.com/ofuhrer/fwi-forecast) (Suiza) | FWI a 5 días con probabilidad de superar FWI ≥ 10 | **ICON-CH2-EPS de MeteoSwiss (~2 km, ensamble)** + `xclim` | Experimental |
| [CeMeHNcTblN/FireRiskBot](https://github.com/CeMeHNcTblN/FireRiskBot) | Bot de Telegram con peligro de incendio por región | **Índice de Nesterov** (T, punto de rocío, lluvia) con ERA5 de Open-Meteo + focos FIRMS | Funcional; se declara "estimación gruesa" |
| [bcgov/wps](https://github.com/bcgov/wps) (Columbia Británica) | Sistema **gubernamental** de servicios predictivos de incendios | CFFDRS / FWI; modelos HRDPS (~2.5 km) y GDPS con T y RH corregidas por estación | Operativo, Apache-2.0, ~2 700 commits |
| [pyronear/pyro-risks](https://github.com/pyronear/pyro-risks) | Pronóstico de riesgo con ML para la plataforma pyronear | ERA5 + FWI de EFFIS + FIRMS, scikit-learn | Activo, Apache-2.0 |
| Monitoreo con satélite: [Incendios-EDA-Peru](https://github.com/Maks04092002/Incendios-EDA-Peru), [Amazonia-Osinfor-Wildfire](https://github.com/abraham7007/Amazonia-Osinfor-Wildfire) (Edge AI + LoRaWAN), [PatagonIA](https://github.com/aformen9/PatagonIA) | Detectan o clasifican **después** de que hay fuego, o riesgo climatológico (no pronóstico) | FIRMS, NASA POWER, RF / XGBoost | Académicos |

### Comparación y qué mejoraría nuestro modelo

Ninguno usa downscaling con redes. Todos toman el clima de un modelo global o regional tal cual (Open-Meteo, ERA5,
ICON) y le aplican un índice (Fosberg, FWI, Nesterov) o reglas.

| Repo | ¿Qué mejoraría nuestro modelo? | ¿Destacable? |
|---|---|---|
| incendios-peru, incendios-peru-en-vivo, 30-30-30 | Cambiar su entrada de ~10 km (o 27 km) por **RH, T y viento a 3 km y por hora** en la Cordillera Blanca: separa la quebrada seca y ventosa de la ladera húmeda que hoy caen en la misma celda | **Sí, pero solo dentro de nuestro dominio.** Ellos cubren todo el Perú. Además nos faltan las **ráfagas y la lluvia**, que sus reglas usan: habría que tomarlas de Open-Meteo |
| sistema-difuso (Mamdani) | Le daríamos lo que le falta: **pronóstico** de RH mínima y viento máximo a 3 km (hoy solo evalúa el pasado) | Moderada: su índice también depende de días secos y humedad del suelo, que no predecimos |
| BurnWindow | Mejores datos en los Andes, donde no hay estaciones RAWS y Open-Meteo es grueso | **Sí en datos.** Su **diseño** (ventanas horarias dentro / marginal / fuera) es justo el "calendario de quemas" que falta en Áncash: conviene copiarlo |
| fwi-forecast (ICON-CH2 a 2 km) | **Ninguna.** Ellos usan un modelo físico a 2 km con ensamble, más que lo nuestro | No. Es el estándar al que apuntamos; **en Perú no existe un modelo así abierto**, y ese es nuestro nicho: emular un WRF de 3 km a costo casi cero |
| FireRiskBot (Nesterov) | Poca: Nesterov depende sobre todo de la temperatura diaria y de la lluvia, que no predecimos | **No destacable** |
| bcgov/wps | Ninguna: es un sistema operativo con modelos de 2.5 km y estaciones | No. Sirve como referencia de cómo se ve un sistema real |
| Monitoreo satelital | Ninguna sobre la detección: es otro problema (después de la ignición) | No; son **complementarios** (nosotros, antes de quemar; ellos, cuando ya hay fuego) |

---

## 2. Heladas

### Repos encontrados

| Repo | Qué hace | Datos y método | Madurez |
|---|---|---|---|
| [Luismartinsuarez/pronostico_heladas](https://github.com/Luismartinsuarez/pronostico_heladas) | Heladas a **1–6 h** en la estación J2 El Mantaro (Junín, 3 314 m) | Datos horarios 2022–2026, sensor de humedad de hoja, nubosidad de Open-Meteo; **gradient boosting** calibrado (Platt) + tipo de helada; un notebook compara **GFS y ECMWF crudos y corregidos** | Notebooks; datos no incluidos; sin métricas en el README |
| [OscarTired/WayraFrost](https://github.com/OscarTired/WayraFrost) | Producto completo para Junín: predicción multiclase + **SMS (Twilio)** + explicación con Gemini | ML con datos horarios de estación 2018–2025 + Open-Meteo; backend Flask, frontend React | Funcional; sin métricas en el README |
| [MarvinMR24/altiplano-frost-alert](https://github.com/MarvinMR24/altiplano-frost-alert) (Bolivia) | "FrostWatch": a las 18:00 predice si habrá helada esa noche en 8 zonas; app con push y explicación en **español, aymara y quechua** | **ERA5-Land (~9 km), 8 celdas, 1985–2026**; 24 variables a las 18:00; **regresión logística**; validación 2010–2017 y prueba 2018–2025 congelada | Muy cuidado, pero **sin pronóstico en vivo**: reproduce noches pasadas (ERA5 llega con días de retraso) |
| [VB-Builds/frost-night-forecaster](https://github.com/VB-Builds/frost-night-forecaster) (Suiza) | Tmin de la noche y probabilidad de helada para viñedos | Estación a las 18:00 → enfriamiento radiativo + gradient boosting; **mapa de riesgo a 10 m con un índice de acumulación de aire frío del DEM**; alarma con histéresis y hora de inicio de protección | **Tmin MAE 1.75 K** (ridge 1.82, climatología 2.71); detecta 84 % de las heladas con 47 % de falsas alarmas; prueba 2021–2026 |
| Menores: [Abad-cyber/riesgo-heladas-xgboost-peru](https://github.com/Abad-cyber/riesgo-heladas-xgboost-peru), [beatrizbravo538-wq/prediccion-heladas-peru](https://github.com/beatrizbravo538-wq/prediccion-heladas-peru) (LSTM en TensorFlow.js), [antuanetcuro190-star/sistema-alertas-heladas](https://github.com/antuanetcuro190-star/sistema-alertas-heladas) (Flask con **datos de demo**), [hedruno/PredicciondeHeladas](https://github.com/hedruno/PredicciondeHeladas) (Puno) | Clasificadores con datos de estación o de Kaggle | XGBoost, LSTM | Académicos, poca documentación |

### Comparación y qué mejoraría nuestro modelo

Ninguno hace downscaling: todos predicen **en un punto** (una estación o una celda de ERA5).

| Repo | ¿Qué mejoraría nuestro modelo? | ¿Destacable? |
|---|---|---|
| El Mantaro, WayraFrost | Llegar a los **cientos de caseríos sin estación**, con 48 h de anticipación y la T de cada quebrada a 3 km. Ellos son más precisos **en su estación** (usan observaciones), pero no salen de ese punto | **Sí en cobertura**, no en precisión puntual. Lo ideal es **combinar**: nuestro mapa + su corrección donde haya estación |
| FrostWatch Altiplano | Darle **pronóstico en vivo** (ellos solo reproducen el pasado) y 3 km en vez de ~9 km | Pronóstico en vivo: **sí**. Resolución: **poca en el Altiplano**, que es plano; en la Cordillera Blanca, con 20 °C de diferencia entre valle y nevado, sí importa. Ellos tienen 40 años de etiquetas y nosotros 4 meses |
| frost-night-forecaster | Cubrir la región sin estaciones | **No en precisión:** su diseño (probabilidad calibrada, histéresis, hora de protección, mapa de aire frío a 10 m) está más maduro. **Conviene copiar su diseño de alarma** sobre nuestra T |
| Menores | Lo mismo que El Mantaro | Sí en cobertura; son prototipos |

---

## 3. Andinismo y montaña

### Repos encontrados

| Repo | Qué hace | Método |
|---|---|---|
| [jalmeida17/mcp-meteoblue](https://github.com/jalmeida17/mcp-meteoblue) | Servidor MCP con pronóstico **a la altura de la cumbre** y ventanas go / marginal / no-go | API de meteoblue (comercial) |
| peak-window (paquete npm; no se confirmó el repo) | Ordena ventanas de ascenso con varios modelos | Corrige T a la altura de la cumbre con **−6.5 °C/km** |
| AtsMOS ([GMD 2024](https://gmd.copernicus.org/articles/17/7629/2024/gmd-17-7629-2024.pdf)) | Kit abierto de MOS (estadística sobre el pronóstico) probado **en la cumbre del Everest**; da sensación térmica y tiempo de congelamiento facial | Necesita observaciones en el sitio |
| [AlexanderAndreChavezCabana/agentic-ia-tourist](https://github.com/AlexanderAndreChavezCabana/agentic-ia-tourist) | **HuarazAI**: chatbot de turismo para la Cordillera Blanca (tours, clima, Laguna 69) | IA generativa + RAG; el clima es de **Huaraz** (un punto) |
| [characat0/NowcastingHuascaran](https://github.com/characat0/NowcastingHuascaran) (2024, Julia) | Nowcasting en el Huascarán | README mínimo. **No se pudo confirmar** si es parte de Meteo-Huascarán (SENAMHI) |
| [martingrzzler/rutadinamica](https://github.com/martingrzzler/rutadinamica) (2023) | Red social para compartir condiciones de las montañas de la Cordillera Blanca | README de plantilla; no se ve si usa pronóstico |

### Comparación y qué mejoraría nuestro modelo

| Repo | ¿Qué mejoraría nuestro modelo? | ¿Destacable? |
|---|---|---|
| peak-window y similares (−6.5 °C/km) | Medimos que esa corrección fija casi no ayuda contra el WRF (T 3.67 → 3.62 K), y nuestro modelo baja a ~0.85 K porque **aprende el efecto real del relieve hora a hora** | **Sí para trekking y campos base** (Laguna 69 a 4 600 m, Churup a 4 450 m, Pastoruri: dentro del rango del DEM) |
| mcp-meteoblue, AtsMOS (cumbres) | Poca: nuestras celdas de 3 km no llegan a las cumbres (DEM máximo ~5 780 m; Huascarán 6 768 m) y el **viento es nuestra variable más débil** | **No destacable para cumbres.** AtsMOS es mejor si hay estación en el sitio |
| HuarazAI | Pasar del clima de Huaraz al de **cada ruta** (viento y frío a 3 km) | Sí para el contenido, pero el núcleo de ese repo es el chatbot, no el clima |
| NowcastingHuascaran | Ninguna: el nowcasting de tormentas necesita lluvia y nubes, que no predecimos | No; complementario |
| rutadinamica | Podríamos sumar el pronóstico a los reportes de la comunidad | No se puede evaluar (README sin contenido) |

---

## 4. Salud por frío o calor: aquí está el modelo más parecido al nuestro

### Repos encontrados

| Repo | Qué hace | Modelo | Resultados declarados |
|---|---|---|---|
| [LuisContreras73/olas-de-calor-peru-utec](https://github.com/LuisContreras73/olas-de-calor-peru-utec) (UTEC, nov-2026) | Pieza sobre olas de calor y salud pública. Cierra con una cadena de pronóstico **GFS → SFNO (modelo global) → TerraFNO** que lleva el pronóstico de 11 km a **1 km sobre el Perú**, 10 días en 5 minutos | **TerraFNO: operador neuronal en forma de U-Net con bloques de Fourier, 2.5 M de parámetros.** Entra ERA5-Land diario (6 campos) + 6 estáticos (relieve, distancia al mar, temperatura de superficie satelital). Predice la **anomalía diaria de T** a 0.01°. Objetivo: **PISCOt v1.2 del SENAMHI** (basado en estaciones); entrenamiento 1981–2010, validación 2011–2015, prueba 2018–2020 | Error frente a la interpolación: **1.81 → 1.38 °C (−24 %)** en 2018–2020; 1.42 → 0.82 °C (−42 %) en el episodio de feb-2019 |
| [Cristhianbgf/CMIP6-CUSCO](https://github.com/Cristhianbgf/CMIP6-CUSCO) | Proyecciones climáticas a 10 km para Cusco (2050 y 2100) | Corrección de sesgo QDM + **U-Net** de 1° a 0.1° entrenada con PISCO + difusión residual (8 miembros) | Lluvia: U-Net RMSE 3.55 mm/d frente a 5.59 de la interpolación; **la difusión no le gana a la U-Net** (4.06). Ellos mismos dicen que en temperatura la U-Net da r ≈ 1.00 porque PISCOt es suave: no prueba que reconstruya el detalle fino |
| [Cristhianbgf/friaje-ai-benchmark](https://github.com/Cristhianbgf/friaje-ai-benchmark) | ¿Los modelos globales de IA ven venir los friajes de la Amazonía? | Pangu-Weather vs ECMWF HRES con un catálogo 1979–2022 | Pangu supera a HRES en CSI a 5 y 7 días; a 3 días no es concluyente |
| Prototipos de friaje y salud: [sat-friaje-salud-manu](https://github.com/daniramosmarin2023-oss/sat-friaje-salud-manu) (datos simulados), [Aviso_Friaje_MDD](https://github.com/GorkyFlorez/Aviso_Friaje_MDD) | Amazonía, fuera de nuestro dominio | — | — |

**No se encontró ningún repo de alerta de salud por frío para la sierra** (como las Cold-Health Alerts del Reino Unido).

### TerraFNO frente a nuestro modelo: ¿cuál está mejor preparado?

| | **TerraFNO** (UTEC) | **Nuestro modelo** |
|---|---|---|
| Arquitectura | FNO en forma de U-Net, 2.5 M parámetros | Mezcla de U-Net y FNO sobre el GFS o el ridge |
| Resolución | **1 km** | 3 km |
| Paso de tiempo | **Diario** (anomalía de T) | **Horario** |
| Variables | Solo **T** | **RH, T, U, V** |
| Objetivo | **PISCOt** (observacional, suavizado) | **WRF** (modelo físico) |
| Datos de entrenamiento | **30 años** (1981–2010) | **4 meses** (feb–jun 2024) |
| Cobertura | **Todo el Perú** | Cordillera Blanca y alrededores |
| Anticipación | **10 días** (con SFNO) | ~48 h (GFS de Open-Meteo) |
| Mejora frente a una referencia | −24 % frente a la interpolación (prueba 2018–2020) | T: −34 % frente al GFS + sesgo (1.28 → ~0.85 K) y −77 % frente al GFS crudo; **no comparable** con el −24 % (otro objetivo, otros datos) |

**Veredicto, por problema:**
- **Olas de calor y Tmin/Tmax diarias a escala nacional: TerraFNO está mejor preparado.** Tiene un objetivo
  observacional, 30 años de datos, todo el país y 10 días de anticipación.
- **Heladas en la Cordillera Blanca: empate con matices.** TerraFNO tiene más datos y 1 km, pero es diario y su
  objetivo (PISCOt) es suave. El nuestro dice **a qué hora** baja la temperatura y aprende del WRF cómo se enfría
  cada valle, pero con 4 meses de datos.
- **Incendios, sensación térmica y viento en ruta: el nuestro está mejor preparado**, porque es el único de los dos
  con **humedad y viento** cada hora. TerraFNO solo predice temperatura.

### Qué mejoraría nuestro modelo en los otros repos
- **CMIP6-CUSCO:** ninguna. Ellos proyectan el clima a décadas y nosotros pronosticamos 48 h. Su hallazgo de que la
  difusión no le gana a la U-Net coincide con nuestra decisión de no usar difusión.
- **friaje-ai-benchmark:** ninguna, y es una lección: **nuestro modelo no corrige los errores de gran escala del
  GFS**. Si el GFS no ve venir una masa de aire frío, nuestro mapa a 3 km tampoco.

---

## 5. Lagunas glaciares (aluviones)

| Repo | Qué hace |
|---|---|
| [brunogamarra08/lagunas-glaciares-cordillera-blanca](https://github.com/brunogamarra08/lagunas-glaciares-cordillera-blanca) | Susceptibilidad de **lagunas glaciares nuevas** en la Cordillera Blanca con MapBiomas Perú y XGBoost |
| [Achi98/prediction_of_glacial_retreat_rate](https://github.com/Achi98/prediction_of_glacial_retreat_rate) | ML para la tasa de retroceso anual del frente de un glaciar |
| [Solainch/FUNDAMENTOS-DE-DISE-O-G3](https://github.com/Solainch/FUNDAMENTOS-DE-DISE-O-G3) (2022) | Prototipo de diseño de baja fidelidad para proteger a Huaraz de un desborde de Palcacocha |
| Internacionales: [GLOF-EARLY-WARNING-SYSTEM](https://github.com/AkshithaReddy005/GLOF-EARLY-WARNING-SYSTEM), [SARAB-GLOF](https://github.com/Ahlam-Hussain/SARAB-GLOF) (Pakistán), [New-EWS-GLOF-SIH-2024](https://github.com/aerostorm19/New-EWS-GLOF-SIH-2024) (India) y otros | Alertas con sensores IoT, imágenes satelitales y deep learning, casi todos de hackathones |

**¿Qué mejoraría nuestro modelo? Nada destacable.** El aluvión lo dispara una avalancha o un sismo, o un cambio
de años en el glaciar, y no la T, RH o el viento de las próximas 48 h. No conviene presentarlo como parte del producto.

---

## 6. Downscaling con el mismo objetivo (WRF de la Cordillera Blanca)

- **Tesis PUCP de Carhuancho (2026)**, del paper base del reto: su índice menciona una sección "GitHub" (1.3.4), pero
  el repositorio de tesis de la PUCP bloquea las descargas automáticas y **no se pudo obtener el enlace**. Si alguien
  del equipo la abre en el navegador, vale revisar ese código.
- No se encontró otro repo público que emule el WRF en los Andes, aparte de los de otros equipos de esta hackathon
  (excluidos).

---

## 7. Resumen: ¿quién está mejor preparado para cada problema?

| Problema | Mejor preparado hoy | ¿Qué aporta nuestro modelo? |
|---|---|---|
| Quemas e incendios en Áncash | Nadie lo cubre con pronóstico local. Lo más cercano: incendios-peru (Open-Meteo a ~10 km, todo el Perú) | **Destacable:** RH, T y viento a 3 km y por hora, que es justo la entrada de los índices de incendio. Faltan ráfagas y lluvia (de Open-Meteo) |
| Heladas | En un punto con estación: los modelos de estación (El Mantaro, frost-night-forecaster). A escala nacional diaria: TerraFNO | **Destacable en cobertura y en la hora** de la helada; **no** en precisión donde hay estación |
| Trekking y campos base | Nadie con relieve real; hoy se usan servicios globales con −6.5 °C/km | **Destacable** por debajo de ~5 800 m |
| Cumbres | Servicios comerciales (meteoblue) o MOS con estación (AtsMOS) | **No destacable:** celdas de 3 km y viento débil |
| Salud por calor (nacional) | **TerraFNO** | No destacable: TerraFNO está mejor preparado |
| Salud por frío (sierra) | Nadie encontrado | Moderada: misma T que heladas, otro usuario (la posta) |
| Lagunas glaciares | Monitoreo con sensores y satélite | **Ninguna** |

## 8. Ideas de diseño para copiar (no código)

| De | Idea |
|---|---|
| BurnWindow | Ventanas **horarias** dentro / marginal / fuera para quemar, con umbrales que el usuario puede ajustar |
| incendios-peru | Regla simple de "horas críticas" (RH < 30 %, ráfaga ≥ 30 km/h, sin lluvia) y el "corredor del viento" |
| frost-night-forecaster | Probabilidad de helada (no solo sí/no), **alarma con histéresis**, hora estimada para empezar a proteger |
| FrostWatch Altiplano | Alerta a las **18:00**, explicación en **quechua** y validación con años de prueba congelados |
| WayraFrost | SMS con Twilio y explicación con un LLM |
| TerraFNO | Mostrar el error **frente a la interpolación** en una tabla simple: es la forma más clara de explicar al jurado qué gana el modelo |
