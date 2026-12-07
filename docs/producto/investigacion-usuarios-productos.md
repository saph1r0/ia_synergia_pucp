# Investigación amplia · posibles problemas, usuarios, productos y soluciones · SynergIA

**Fecha:** 5-dic-2026 · **Estado:** investigación, sin código. Sirve para **elegir**, no para ejecutar todavía.
**Objetivo:** abrir el abanico completo (no solo incendios) de **qué problemas** puede atacar nuestro modelo, **quiénes** son los usuarios, **qué productos** se podrían vender y **qué soluciones** concretas armar.
**Convención:** [SUPUESTO] = hipótesis del equipo · [POR VERIFICAR] = dato de prensa o resumen, no confirmado. Los puntajes son juicio del equipo, no mediciones.
**Complementa a:** `docs/producto/propuestas-incendios-arequipa.md` (el detalle de incendios), `docs/producto/analisis-detallado.md` (el estado del modelo), `docs/producto/guias/ideas_usuarios_originales.pdf` (9 ideas) y `experiments/producto_*.md`.

---

## 0. El filtro: qué puede y qué no puede vender nuestro modelo

| Entrega (cada hora, celdas de 3 km) | No entrega |
|---|---|
| **T a 2 m** (la mejor: ≈ 0.8 K de error frente al WRF) | Lluvia, nubes, radiación solar, ráfagas |
| **RH a 2 m** (≈ 8–9 %) | Humedad del suelo, nieve, caudales, huaicos |
| **Viento U/V a 10 m** (≈ 1.4–1.5 m/s; peor a las 16 h de Lima) | Calidad del aire (PM2.5), focos de fuego |
| Derivables: punto de rocío, déficit de vapor (VPD), sensación térmica, ET0 (con radiación estimada), horas bajo 0 °C, índices de fuego (FFWI/HDW) | Condiciones en cumbres > ~5 800 m (el DEM es de 3 km) |

- **Dominio fijo:** Áncash / Cordillera Blanca (lat −10.26 a −8.40, lon −78.03 a −77.10). Para otra región (Arequipa, Puno, Cusco) **hace falta un WRF nuevo para reentrenar**. Lo que sí se vende fuera de Áncash es **el método** (Opción «emulador como servicio», §4).
- **Regla del reto:** el producto debe usar **este mismo modelo**. Lo que se agregue (lluvia de Open-Meteo, focos FIRMS, LLM, mapas) es capa externa.
- **Regla de diseño:** las ideas que dependen de **T y RH** parten con ventaja. Las que dependen **solo del viento** de la tarde son riesgosas.

---

## 1. Catálogo de problemas (22), agrupados

Columnas: **Encaje** con el modelo (1–5) · **Evidencia** de que el problema es real y grave (1–5) · **Variables** usadas.

### A. Riesgos y desastres
| # | Problema | Encaje | Evidencia | Variables | Nota |
|---|---|---|---|---|---|
| A1 | **Incendios por quema agrícola** | 5 | 5 | RH, T, U, V | Áncash 2024: 396 incendios, 8 590 ha, 4 muertos (`docs/producto/guias/analisis_producto_negocio.pdf` [2]). Perú 2024: 1 754 incendios, 35 fallecidos [1] |
| A2 | **Heladas en cultivos** (papa, maíz, haba) | 5 | 4 | T, RH | Plan Multisectorial de Heladas y Friaje 2025–2027, 853 distritos (`docs/producto/guias/analisis_producto_negocio.pdf` [13]). Áncash: pérdidas locales, p. ej. Ocros (4 ha) [2] |
| A3 | **Heladas y nevadas en alpacas y ovinos** (mortalidad de crías) | 4 | 4 | T, RH, viento (sensación) | Las heladas pueden multiplicar por 4 la mortalidad de crías de alpaca [3] [POR VERIFICAR, fuente gremial]. Se invirtieron S/ 326 M en cobertizos (`docs/...` [14]) |
| A4 | **Vientos fuertes** (techos, tendidos, estructuras) | 2 | 2 | U, V | El viento es la variable débil y los avisos del SENAMHI son sobre todo costeros |
| A5 | **Humo de quemas sobre ciudades** (Huaraz) | 3 | 2 | U, V, RH | Idea 9 de `docs/producto/guias/ideas_usuarios_originales.pdf`; PM2.5 solo por sensores IQAir |
| A6 | Huaicos y aluviones (Palcacocha) | 1 | 5 | — | **Fuera del alcance**: depende de la lluvia y las avalanchas. No prometer |

### B. Agua y agricultura
| # | Problema | Encaje | Evidencia | Variables | Nota |
|---|---|---|---|---|---|
| B1 | **Riego por evapotranspiración (ET0)** en el Santa alto | 4 | 4 | T, RH, U, V (+ radiación estimada FAO-56) | Hay conflicto por el agua del Santa (`docs/producto/guias/ideas_usuarios_originales.pdf` [11–14]) |
| B2 | **Rancha o tizón tardío de la papa** (hongo que prospera con humedad alta y temperatura templada) | 4 | 4 [POR VERIFICAR para Áncash] | RH, T por hora | Los modelos clásicos de alerta usan horas con RH ≥ 90 % y rango de T [SUPUESTO: criterios tipo Hutton/Smith]. **Nueva y original**: usa la RH horaria, que el GFS no resuelve por ladera |
| B3 | **Ventana de fumigación** (mochila o dron) | 2 | 3 | Viento, T, RH | El rendimiento de los drones depende del viento [4], pero la ventana de viento es estrecha frente a nuestro error |
| B4 | **Secado de granos y forraje** (cuándo cosechar o tender) | 3 | 2 | RH, T | [SUPUESTO] Las horas de RH baja aceleran el secado; falta evidencia local |
| B5 | **Calendario de siembra** (riesgo de helada al emerger) | 4 | 3 | T | Usa el modo histórico para el riesgo por ladera |
| B6 | **Verificación de siniestros del Seguro Agrícola** (SAC) | 4 | 4 | T | El SAC 2024–25 indemnizó S/ 10.9 M (`docs/producto/guias/ideas_usuarios_originales.pdf` [19]) |

### C. Salud y servicios públicos
| # | Problema | Encaje | Evidencia | Variables | Nota |
|---|---|---|---|---|---|
| C1 | **Hora de entrada escolar por helada** | 5 | 5 | T | Hay una norma de Minedu con un retraso de 15 min a 1 h (`docs/producto/guias/ideas_usuarios_originales.pdf` [1–5]). Es la base de Qasa |
| C2 | **Neumonía o IRA infantil por noches frías** (focalizar brigadas) | 4 | 4 | T, RH | 16 129 episodios de neumonía en < 5 años a la SE28-2025 (`docs/...` [6]) |
| C3 | Adultos mayores y frío en viviendas (Sumaq Wasi, «Abrigamos Vidas») | 3 | 3 | T | Las campañas son por temporada y no se activan por pronóstico (`docs/producto/analisis/producto_problemas_soluciones.md`) |
| C4 | Hipotermia de trabajadores al aire libre (obras, minería artesanal) | 3 | 2 | T, viento | [SUPUESTO] |

### D. Turismo, montaña y transporte
| # | Problema | Encaje | Evidencia | Variables | Nota |
|---|---|---|---|---|---|
| D1 | **Trekking y visitantes del Parque Nacional Huascarán** (Churup, Laguna 69, Pastoruri) | 3 | 4 | T, viento | ~66 000 visitantes (jul-24 a jul-25) (`docs/producto/guias/analisis_producto_negocio.pdf` [18]); el modelo no ve las cumbres |
| D2 | **Ventanas de vuelo para rescate en helicóptero** (< 4 300 m) | 3 | 4 | Viento, T | Le faltan visibilidad y nubes (`docs/producto/guias/ideas_usuarios_originales.pdf` idea 6) |
| D3 | Hielo o escarcha en pasos de carretera (Punta Olímpica, Conococha) | 4 | 2 | T, RH | Falta probar que el problema exista (idea 7) |
| D4 | Operación de drones (topografía, delivery, inspección) | 2 | 3 | Viento | Mercado creciente [4]; nuestro viento es débil |

### E. Energía, construcción, minería y ciencia
| # | Problema | Encaje | Evidencia | Variables | Nota |
|---|---|---|---|---|---|
| E1 | **Curado de concreto en obras de altura** (heladas dañan el concreto fresco) | 4 | 3 [SUPUESTO para la escala local] | T mínima | Las normas técnicas piden protección por debajo de umbrales de T [POR VERIFICAR la norma peruana E.060]. Cliente B2B con capacidad de pago |
| E2 | Emplazamiento de energía eólica o solar | 1 | 3 | Viento | Le falta radiación y el viento es débil; el potencial nacional es de 937 GW solar y 20 GW eólico [5] |
| E3 | Polvo y dispersión en minería (Antamina está en Áncash) | 2 | 2 | U, V, RH | No se encontró evidencia pública de monitoreo [5]. Posible B2B, de nicho |
| E4 | Grados-día de fusión en lagunas glaciares sin estación | 3 | 4 | T | Es investigación (INAIGEM), no una decisión diaria |
| E5 | Datos climáticos de 3 km para estudios (tesis, ONG, consultoras de impacto ambiental) | 4 | 3 | Todas | Producto de datos, no de alerta |

---

## 2. Catálogo de usuarios (quién decide y quién paga)

| Segmento | Usuario concreto | Decisión que toma | ¿Paga? | Problemas del §1 |
|---|---|---|---|---|
| **Productor rural** | Agricultor de papa del Callejón de Huaylas; alpaquero de puna | Quemar o no; regar; cubrir; fumigar; guardar crías | No (bien público, lo financia el Estado) | A1, A2, A3, B1–B5 |
| **Organizaciones de productores** | Junta de usuarios de riego, cooperativa, asociación alpaquera | Turnos de agua; campañas; compras | Poco, en cuotas [SUPUESTO] | B1, A3, B2 |
| **Gobierno local** | Gerencia de riesgo de la municipalidad distrital o provincial | Alerta y perifoneo; brigadas; restricciones | **Sí**, por presupuesto de gestión de riesgo [POR VERIFICAR la partida] | A1, A2, A5, C3 |
| **Gobierno regional** | COER Áncash; DRA; DRE / UGEL; Diresa | Alertas regionales, focalización de kits, horarios, brigadas | **Sí** (convenio) | A1–A3, C1, C2 |
| **Estado nacional** | Midagri / Agro Rural, SERFOR, SERNANP, INDECI, SENAMHI | Focalizar cobertizos y fitotoldos; vigilancia; mejorar boletines | **Sí**, licencia o convenio | A1, A3, B6, todos |
| **Seguros** | La aseguradora del SAC; aseguradoras privadas agrícolas | Verificar siniestros; diseñar seguros paramétricos | **Sí** (B2B) | B6, A2 |
| **Empresas** | Constructora en altura; minera; operador de drones; agencia de trekking | Vaciar concreto; operar; salir o no | **Sí** (B2B, SaaS) | E1, E3, D4, D1 |
| **Respuesta y rescate** | Policía de Alta Montaña, FAP, guardaparques, brigadas comunales | Despegar; pre-posicionar | Indirecto (Estado) | D2, A1 |
| **Educación y salud** | Director de escuela rural; jefe del puesto de salud | Retrasar la entrada; visitar centros poblados | No (lo paga la UGEL o la Diresa) | C1, C2 |
| **Academia y ONG** | Investigadores, tesistas, ONG de adaptación climática | Estudios y proyectos | Sí, poco (datos) | E4, E5 |
| **Turista** | Andinista o visitante extranjero | Ruta y hora | Sí, poco (freemium) | D1 |

---

## 3. Catálogo de productos que se podrían vender (formatos)

Un mismo motor (GFS → modelo → mapas de 3 km) puede empaquetarse de muchas formas:

| # | Producto | Para quién | Modelo de cobro | Esfuerzo en el MVP | Comentario |
|---|---|---|---|---|---|
| P1 | **Alerta por mensaje** (WhatsApp, SMS o voz) por punto o celda | Productores, directores, brigadas | Gratis para el usuario; lo paga la institución | Bajo–medio | El canal de menor fricción |
| P2 | **Parte para radio y perifoneo** (guion o audio en español y quechua) | Radios locales, municipios | Convenio municipal | Bajo | Sin internet en el último tramo |
| P3 | **Tablero institucional** (mapa + ranking de distritos + exportar PDF) | COER, UGEL, Diresa, Agro Rural | SaaS B2G anual | Medio | El que paga |
| P4 | **API o feed de datos de 3 km** por hora | Empresas, apps de terceros, investigadores | Por uso o suscripción | Bajo (si ya hay inferencia) | Ojo con la licencia no comercial de Open-Meteo |
| P5 | **Informe histórico o «caja negra»** de una fecha y un lugar | Aseguradoras, fiscalización (OEFA/SERFOR), peritos | Por informe | Bajo | Usa el mismo modelo con el GFS histórico |
| P6 | **Índice para un seguro paramétrico** (paga si T < umbral en tu celda) | Aseguradoras, Agro Rural | Licencia del índice | Alto (actuarial) | Muy disruptivo; plazo largo |
| P7 | **Módulo integrado en apps existentes** (operadores de drones, apps agro, Qasa) | Empresas tecnológicas | Licencia o *white label* | Medio | Distribución a través de otros |
| P8 | **Emulador regional como servicio** (WRF → emulador para otra región) | GORE Arequipa, Puno, Cusco; SENAMHI | Proyecto y licencia | Alto (necesita un WRF) | La ruta de escala a Arequipa |
| P9 | **App de consumo** (pronóstico de 3 km por punto) | Turistas, población | Freemium o publicidad | Medio | Compite con Windy y Meteoblue; la diferenciación es la resolución |
| P10 | **Capa de confianza** (error por zona y hora) incluida en todo lo anterior | Todos los institucionales | Incluida | Bajo | Diferenciador, no producto aparte |

---

## 4. Soluciones concretas: combinaciones problema × usuario × producto

Cada solución es una combinación vendible. **Fit** = encaje con el modelo y la rúbrica (1–5). **3 días** = ¿cabe antes del 8-dic?

| # | Solución | Problema | Usuario ancla | Producto | Fit | 3 días | Por qué es disruptiva |
|---|---|---|---|---|---|---|---|
| S1 | **Pronóstico de escape del fuego** por quebrada y hora | A1 | Agricultor que quema + municipalidad | P1 + P3 | 5 | ✅ | Preventivo antes de la ignición; no existe en Perú (`producto_problemas_soluciones.md`) |
| S2 | **Parte de radio en quechua** «tarde peligrosa» | A1, A2 | Radio local, perifoneo | P2 | 4 | ✅ | Llega sin internet ni app |
| S3 | **Hora de entrada escolar** por helada | C1 | Director / UGEL | P1 + P3 | 5 | ✅ (Qasa ya existe) | La decisión ya está normada (15 min a 1 h) |
| S4 | **Alerta de helada por parcela** + la acción (riego, humo, cubierta) | A2 | Agricultor de papa | P1 | 5 | ✅ | Es la plantilla, pero a 3 km. **Baja originalidad** |
| S5 | **Noche de riesgo para crías de alpaca** (guardar en cobertizo) | A3 | Alpaquero / asociación | P1 + P2 | 4 | ✅ | Le da uso a los cobertizos que ya construyó el Estado |
| S6 | **Alerta de rancha** (horas de RH alta y T templada) | B2 | Agricultor de papa / agencia agraria | P1 | 4 | ⚠️ (umbrales por validar) | Una enfermedad, no el clima: un ángulo nuevo |
| S7 | **Riego inteligente por ET0** | B1 | Junta de usuarios del Santa alto | P3 + P1 | 4 | ⚠️ media | Gestión del agua sin pronóstico de lluvia |
| S8 | **Verificador de helada o incendio para seguros y fiscalización** | B6, A1 | Aseguradora / OEFA | P5 | 4 | ✅ | Evidencia local donde no hay estaciones |
| S9 | **Concreto seguro en obra de altura** | E1 | Residente de obra / constructora | P1 + P4 | 4 | ✅ | B2B que paga; nadie lo piensa |
| S10 | **Focalización de brigadas de salud** por noches frías | C2 | Red de Salud / Diresa | P3 | 4 | ✅ | Prioriza, no predice casos |
| S11 | **Pre-posicionamiento de brigadas forestales** | A1 | Brigada comunal / guardaparques | P3 + P1 | 4 | ✅ | Pasa de reactivo a patrulla preventiva |
| S12 | **Ventanas de vuelo para rescate** | D2 | FAP / Policía de Alta Montaña | P3 | 3 | ⚠️ | Llamativo en el pitch; viento débil y pocos clientes |
| S13 | **Corredor de humo y propagación** | A1, A5 | COER / Diresa | P3 | 3 | ⚠️ | Une FIRMS con el viento local |
| S14 | **Feed de datos de 3 km** para apps, drones y tesis | E5, D4 | Empresas tecnológicas / academia | P4 + P7 | 3 | ✅ técnico | Abre un mercado B2B |
| S15 | **Emulador regional para Arequipa** | A1 y otros, en Arequipa | GORE Arequipa / SENAMHI DZ6 | P8 | 3 (a futuro) | ❌ | La escala real del negocio |
| S16 | **Seguro paramétrico de helada** | A2, B6 | Aseguradora + Agro Rural | P6 | 3 | ❌ | Paga automático sin peritaje |

### Paquetes posibles (un motor, varios módulos, un usuario ancla)
| Paquete | Soluciones | Ancla para el pitch | A favor | En contra |
|---|---|---|---|---|
| **«Fuego»** | S1 + S2 + S11 + S8 | Agricultor que quema / municipalidad | Usa las 4 variables; original; es el foco elegido | Viento débil; ángulo legal (ver `docs/producto/propuestas-incendios-arequipa.md` §2) |
| **«Frío»** | S3 + S4 + S5 + S10 | Director / UGEL o alpaquero | T es la mejor variable; Qasa ya avanzado | Menos original (la plantilla es de heladas) |
| **«Agua y cultivo»** | S6 + S7 + S4 | Agricultor de papa / junta de riego | Muy técnico, usa RH y ET0 | Umbrales por validar; más difícil en 3 días |
| **«Datos y riesgo financiero»** | S8 + S14 + S16 | Aseguradora / OEFA | Modelo de negocio claro (B2B) | Usuario menos «humano» para la rúbrica |
| **«Plataforma territorial»** | S1 + S3 + S5 (un tablero, 3 capas) | COER Áncash | Muestra escala con un solo motor | Riesgo de dispersarse (la rúbrica pide un usuario concreto) |

---

## 5. Modelos de negocio posibles
1. **B2G (gobierno paga y el usuario final recibe gratis):** municipios, COER, UGEL, Diresa, Agro Rural. Es el más realista en Perú [SUPUESTO; validar la partida presupuestal].
2. **B2B SaaS o API:** constructoras, aseguradoras, operadores de drones, consultoras. Cobro por suscripción o por consulta.
3. **Por informe (pericial):** caja negra de eventos para seguros, OEFA o juicios.
4. **Licencia de método:** emulador regional para otros GORE (la ruta a Arequipa).
5. **Freemium de consumo:** turismo, poco ingreso; sirve como marketing.
6. **Cooperación e impacto:** ONG, PNUD, banca de desarrollo (adaptación climática) [SUPUESTO].

> **Costo operativo:** el GFS es gratis y la inferencia corre en CPU (latencia por medir). La API gratuita de Open-Meteo es **no comercial**: para vender hace falta su plan comercial o descargar el GFS de NOAA (`docs/producto/guias/analisis_producto_negocio.pdf` §8).

---

## 6. Cómo elegir (y validar rápido)

**Criterio sugerido:** máximo **Fit** × posibilidad de demo en 3 días × originalidad, con **un** usuario ancla y los demás como «escala».

| Validación de 24 h | Para qué solución | Cómo |
|---|---|---|
| Mensaje o llamada al COER Áncash o a una municipalidad | S1, S11, S13 | «¿Usarían un parte por distrito con horas en rojo?» |
| Mensaje a una UGEL o a un director | S3 | «¿Quién decide el retraso y con qué dato?» |
| Agencia agraria o INIA | S6, S4 | «¿Qué umbrales usan para la rancha y las heladas?» |
| Residente de obra (un conocido) | S9 | «¿Cómo deciden si vaciar con helada?» |
| Hablante de quechua o locutor | S2 | Revisar un guion de 30 s |
| Correr `experiments/p1_decision_quema.py` | S1 | Evidencia de «GFS crudo frente a nuestro modelo» |

---

## Fuentes nuevas de esta investigación
[1] INDECI, 1 754 incendios en 2024: https://www.gob.pe/institucion/indeci/noticias/1064254-1754-incendios-forestales-fueron-registrados-en-lo-que-va-del-ano
[2] Radio RSD, heladas en Ocros (Áncash): https://radiorsd.pe/noticias/ancash-bajas-temperaturas-danan-cuatro-hectareas-de-cultivos-en-ocros · CENEPRED, escenario de bajas temperaturas en Áncash: https://sigrid.cenepred.gob.pe/sigridv3/documento/14565/descargar
[3] Gestión, crías de alpaca y heladas: https://gestion.pe/peru/crias-de-alpaca-no-resistirian-fuertes-heladas-y-tasa-de-mortalidad-aumentaria-las-razones-clima-bajas-temperaturas-en-la-sierra-ascalpe-midagri-noticia/ · gob.pe, protege a tus animales: https://www.gob.pe/22680-protege-a-tus-animales-y-cultivos-de-las-heladas-y-el-friaje
[4] Agraria.pe, drones agrícolas: https://agraria.pe/index.php/noticias/all4drones-ofrece-drones-para-agricultura-de-precision-18757 · La Cámara: https://lacamara.pe/?p=90770
[5] Industrial Info, potencial solar y eólico del Perú: https://www.industrialinfo.com/news/article/ministro-peruano-destaca-un-potencial-solar-de-ms-de-937-gw-y-20-gw-de-energa-elica--362554
[6] Fuentes previas del equipo: `docs/producto/guias/analisis_producto_negocio.pdf`, `docs/producto/guias/ideas_usuarios_originales.pdf`, `docs/producto/analisis/producto_problemas_soluciones.md`, `docs/producto/analisis/producto_analisis_economico.md`.

> **Pendiente de investigar** (no se encontró evidencia suficiente): pérdidas por heladas en Áncash en 2025–2026; criterios locales de la rancha (INIA); la norma peruana de concreto en clima frío; monitoreo de polvo en minería de Áncash; la partida presupuestal municipal para alertas.
