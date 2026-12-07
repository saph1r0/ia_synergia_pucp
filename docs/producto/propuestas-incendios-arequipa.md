# Propuestas · Incendios en Perú y Arequipa · SynergIA

**Fecha:** 5-dic-2026 · **Estado:** investigación, sin código. Sirve de insumo para el `docs/producto/plan.md`.
**Decisión de base (del equipo):** el producto y la demo funcionan en **Áncash** (único dominio del modelo). **Arequipa es el mercado de expansión.**
**Convención:** [SUPUESTO] = hipótesis del equipo · [POR VERIFICAR] = dato de prensa o resumen, no confirmado en la fuente primaria. Las fuentes están numeradas al final.

---

## 1. Marco del ganador de hackatones, aplicado a nosotros

| Paso | Qué dice el marco | Dónde estamos | Qué falta (acción concreta) |
|---|---|---|---|
| **0 · Elegir bien el reto (alineación)** | Elegir un problema que encaje con lo que la rúbrica premia y con lo que tu tecnología hace mejor | Incendios encaja: usa las **4 variables**, la temporada coincide con el régimen del modelo y es original frente a la plantilla de heladas (`docs/producto/guias/analisis_producto_negocio.pdf` §5: A = 42 frente a B = 29) | Aceptar la limitación: **no** prometer Arequipa en la demo |
| **1 · Investigar a fondo el problema** | Frecuencia, costo y soluciones existentes, antes de obsesionarse con la tecnología | Áncash muy documentado (`experiments/producto_*.md`). Arequipa: §3 de este documento | Confirmar 3 cifras para el pitch en la fuente primaria (COER Áncash 2024, INDECI 2024, Arequipa 2024) |
| **2 · Un usuario muy específico y su fricción** | Una persona, una decisión, un momento | Candidatos: el agricultor que quema, el responsable de riesgo del municipio y el brigadista comunal | Elegir **uno** como ancla y escribir su día («martes de agosto, 7 a. m., en Marcará…») |
| **3 · Núcleo de alto impacto, poca fricción** | Un flujo crítico que funcione de verdad, no 15 funciones superficiales | Tenemos el modelo y el FFWI prototipo; falta el `predecir()` real | **GFS → modelo #24 → índice → 1 salida accionable** (un parte o mensaje). Nada más hasta que eso corra |
| **4 · Pitch** | Gancho o pregunta → evidencia real → costo del problema → demo del flujo crítico → antes vs. después → Q&A honesto | Tenemos las cifras y el guion sugerido (`docs/producto/guias/analisis_producto_negocio.pdf` §7) | **Antes:** «aviso regional: *sierra norte, incremento de viento*». **Después:** «Mañana en tu quebrada, después de las 13 h, rojo. Si vas a trabajar el terreno, hazlo antes de las 10 h o no quemes». En Q&A: decir el error del viento y que Arequipa necesita un WRF propio |

---

## 2. Síntesis de `docs/reglamento/` y de los análisis previos

### Lo que dicen los documentos oficiales (`docs/reglamento/`)
- **«El reto» (PDF):** «tu modelo al centro, libertad alrededor» (LLMs, quechua, alertas, mapas, otras fuentes). Ejemplos de usuario: agricultores, andinistas, **municipios (riesgo por distrito)** y turismo. «Lo que cuenta es un usuario concreto y una decisión real». Video: «menos diapositivas, más demo».
- **Bases v1.3:** el producto debe usar el **mismo modelo**; el GFS de Open-Meteo es entrada y no data de entrenamiento. Filtro previo: 4 entregables, score > 0, el producto usa el modelo, repo y video accesibles. (Resumen en `CLAUDE.md` §1.)

### Lo rescatable de las propuestas previas (`docs/`, `experiments/producto_*.md`)
| Ya existe | Valor | Fuente |
|---|---|---|
| Propuesta A «Ventana de Quema» (semáforo por celda y hora + parte municipal + mensaje en quechua) | El núcleo más votado | `docs/producto/guias/analisis_producto_negocio.pdf` §4–§7 |
| MVP P0/P1/P2 y guion del video | Plan casi listo | ídem §7 |
| Referencias: CONAF (calendario y aviso de quema), ABT Bolivia, FWI, AFDRS (pocos niveles + acción) | Diseño probado en otros países | `docs/producto/analisis/producto_problemas_soluciones.md` §1 |
| BurnWindow (ventanas dentro, marginal y fuera) | Patrón de interfaz para copiar (diseño, no código) | `docs/producto/analisis/producto_repos_comparacion.md` §1 |
| `p1_decision_quema.py` (FFWI: GFS frente a modelo frente a WRF) | Evidencia «a nivel de decisión» para el pitch | `experiments/` |
| Idea 9 «humo hacia Huaraz» y paquete «Fuego y aire» | Módulo complementario | `docs/producto/guias/ideas_usuarios_originales.pdf` |
| Qasa (web + vista institucional), en otra rama | Armazón de interfaz reutilizable | `feat/downscaling-pipeline` |

### Lo que falta para que sea disruptivo
1. **Un ángulo legal correcto:** en Perú quemar recursos forestales es una falta muy grave (Ley 29763) y en Arequipa hay una ordenanza sobre la prohibición de quemar rastrojos [6]. «Te digo cuándo quemar» puede leerse como incitación. Lo disruptivo y defendible es **«te digo cuándo el fuego se escapa»** (riesgo de escape por hora y quebrada) y orientar a alternativas y a la prevención.
2. **Un canal sin fricción** para quien no abre apps: radio comunitaria, perifoneo, SMS o voz en quechua.
3. **La evidencia a nivel de decisión:** cuántas horas «rojas» habría marcado el GFS crudo frente a nuestro modelo en julio de 2024 (correr y registrar `p1`).
4. **Honestidad como producto:** mostrar el error por zona y hora (D10). Ningún competidor lo hace.

---

## 3. Investigación nueva: incendios en Perú y Arequipa

### 3.1 Perú (nacional)
- **2024 (COEN/INDECI, a noviembre):** 1 754 incendios forestales, 63 710 ha de cobertura natural y 14 972 ha de cultivos perdidas, 285 heridos y 35 fallecidos [1]. INDECI reconoce que sus cifras difieren de las del MINAM y SERFOR [1][2].
- **Área quemada por satélite (MapBiomas, vía Mongabay):** 262 100 ha quemadas por primera vez en 2024, con un pico histórico en octubre [3]. No es comparable uno a uno con el COEN.
- **Detección y alerta existentes:** SENAMHI publica boletines de condiciones atmosféricas para incendios, con focos de calor y FWI, por dirección zonal (la DZ6 cubre Arequipa) [4]. SERFOR hace monitoreo satelital de focos [ver `producto_problemas_soluciones.md`]. **SISMATE** (alerta al celular por Cell Broadcast y SMS) existe, pero **solo INDECI lo activa** y no se encontró su uso para incendios [5].

### 3.2 Arequipa
| Tema | Dato | Fuente |
|---|---|---|
| Magnitud 2024 | 47–56 incendios y más de 2 400 ha a septiembre; agosto fue el pico (22). El COER da 3 834 ha en el año | [7][8] [POR VERIFICAR: las cifras no coinciden] |
| Causa | La principal es la **quema de rastrojos y pasturas** (SERFOR). Según la prensa, el 100 % de los incendios de 2026 fueron de origen humano | [7][9] |
| Dónde (2026) | Caylloma 18, Arequipa 14, Condesuyos 13, La Unión 13, Castilla 11, Caravelí 2 (al 27-oct) | [9] [POR VERIFICAR, una sola fuente de prensa] |
| Zonas críticas | La Unión (Cotahuasi), Caylloma (Tisco, valle del Colca), Castilla y las laderas del Chachani y el Misti (periurbano de la ciudad) | [9][10][11][12] |
| Ecosistemas | Pastizales de puna, **queñuales** (*Polylepis*), la Reserva Nacional Salinas y Aguada Blanca y la reserva paisajística de Cotahuasi (400 ha de puna en 2025) | [11][12] |
| Evento reciente | Chachani (Cayma), nov-2026: ~250 ha según una fuente y ~2 000 ha según otra | [11] [POR VERIFICAR] |
| Alertas | El COER Arequipa emitió una alerta de **nivel extremo** (1–5 sep 2026) para Caylloma y La Unión. En ago-2025, el 46 % de La Unión estaba en condiciones «muy altas» | [9][13] |
| Respuesta | Caylloma formó la **primera brigada forestal de voluntarios**. Participan bomberos, SERNANP, el Ejército e INDECI | [14][11] |
| Norma | Ordenanza regional 487 (adecuada por la 552): prevención y sensibilización frente a la **prohibición** de quemar rastrojos, paja y granza; OEFA fiscaliza | [6] [POR VERIFICAR la fecha y la vigencia] |
| Crítica local | «Temporada intensa sin ninguna prevención» (prensa local) | [15] |

**Lectura para el producto.** El patrón de Arequipa (quema humana, puna y queñuales, provincias altas como Caylloma y La Unión, pico en ago–sep) es **el mismo que en Áncash**. Eso hace creíble la expansión: el mismo producto con otro dominio. Pero el modelo **no** sirve allá sin un WRF de Arequipa para entrenar. Hay que decirlo así en el pitch.

### 3.3 Actores en Arequipa (para la expansión)
COER Arequipa (GORE) · SERFOR y su ATFFS · SENAMHI DZ6 (boletines de incendios) · SERNANP (Salinas y Aguada Blanca) · Compañía de Bomberos · municipalidades provinciales y distritales (Caylloma, La Unión, Castilla, Cayma) · brigadas voluntarias (Caylloma) · comunidades campesinas y juntas de usuarios · OEFA (fiscalización) · universidades (UNSA) como posible socio de un WRF regional [SUPUESTO].

---

## 4. Abanico de opciones disruptivas

Cada ficha tiene: **idea** · **usuario y fricción** · **modelo** · **viabilidad (Áncash / Arequipa)** · **riesgos** · **prueba rápida (24–48 h)**.

### Opción 1 · «Pronóstico de escape»: el riesgo de que el fuego se escape, por quebrada y hora
- **Idea:** en vez de «permiso para quemar», un pronóstico de **cuándo cualquier fuego se vuelve incontrolable** (HDW/FFWI a 3 km de 0 a 72 h), con pocos niveles y una acción por nivel (estilo AFDRS). **Disruptivo:** en Perú todo es detección posterior a la ignición; esto es preventivo y local.
- **Usuario y fricción:** el agricultor o ganadero que prepara la tierra en jul–sep. Hoy recibe avisos por provincia o ninguno.
- **Modelo:** RH + T + viento → índice. Las mañanas son la hora de menor error del viento.
- **Viabilidad:** Áncash ✅ (es la propuesta A afinada). Arequipa: encaja con la norma (es alerta, no permiso) cuando exista el dominio.
- **Riesgos:** umbrales importados; «verde» seguido de un incendio. *Mitigación:* lenguaje de riesgo, nunca de permiso.
- **Prueba rápida:** correr `p1` en julio de 2024 y cruzar con las fechas de incendios reportados en Áncash (prensa o COER).

### Opción 2 · Radio y voz primero: el parte en quechua para la radio comunitaria y el perifoneo
- **Idea:** el sistema genera cada tarde un **guion de 30 s** (texto y audio con TTS) por distrito: «Mañana, en las quebradas de Marcará y Vicos, después del mediodía el viento sube y el aire está muy seco…». **Disruptivo:** baja fricción total, sin app, sin datos y sin alfabetización digital.
- **Usuario:** el locutor de la radio local o el encargado del perifoneo municipal, y, a través de ellos, la familia campesina.
- **Modelo:** las mismas salidas del índice, agregadas por distrito. Un LLM **solo redacta** y no cambia los números.
- **Viabilidad:** Áncash ✅ alta. Arequipa ✅ como canal (Caylloma y La Unión tienen radio local) [SUPUESTO].
- **Riesgos:** calidad del quechua (validarlo con hablantes); la voz sintética puede sonar ajena.
- **Prueba rápida:** generar 3 guiones de días de julio de 2024 y pedir feedback a un hablante o a un locutor por WhatsApp.

### Opción 3 · El brigadista comunal con «tarde peligrosa» y pre-posicionamiento
- **Idea:** un aviso de 24–48 h a los brigadistas comunales (SERFOR capacitó a 95 en Áncash) y a los guardaparques: **qué quebradas y qué horas vigilar**, y dónde dejar el equipo. **Disruptivo:** convierte una brigada reactiva en una **patrulla preventiva**.
- **Usuario:** el coordinador de la brigada comunal o el jefe de guardaparques (Parque Nacional Huascarán).
- **Modelo:** el ranking de celdas por índice y horas en rojo + **el viento dominante** para saber hacia dónde iría el fuego.
- **Viabilidad:** Áncash ✅. Arequipa: la brigada voluntaria de Caylloma es el socio natural de la expansión [14].
- **Riesgos:** pocos usuarios (nicho), pero de alto impacto.
- **Prueba rápida:** un mapa de «top 10 celdas de riesgo» para un día de julio y mostrárselo a un guardaparque o a SERNANP.

### Opción 4 · Tablero del COER y la municipalidad: «distritos en rojo mañana» y mensaje listo
- **Idea:** un parte diario por distrito (PDF o PNG y texto para WhatsApp) con las horas en rojo, listo para reenviar. **Disruptivo:** baja la alerta de la región a la **quebrada**, con costo marginal casi cero.
- **Usuario:** el responsable de gestión de riesgo municipal y el COER Áncash. Es quien **paga** (B2G).
- **Modelo:** agregación por distrito (polígonos del INEI) del índice horario.
- **Viabilidad:** Áncash ✅ (P1 del MVP previo). Arequipa: el mismo formato que la alerta de nivel extremo del COER, pero más fino.
- **Riesgos:** ciclo de venta largo; hay que conseguir los polígonos.
- **Prueba rápida:** un PDF de ejemplo y un mensaje al COER o a una municipalidad pidiendo opinión (sirve como «validación con usuario» en el video).

### Opción 5 · Corredor de propagación y humo con viento a 3 km
- **Idea:** si ya hay un foco (FIRMS o un reporte), dibujar **hacia dónde irían el frente y el humo** en las próximas 6–12 h, con el viento del modelo y un cono de incertidumbre. **Disruptivo:** une la detección satelital existente con el pronóstico local.
- **Usuario:** el COER y los bomberos al despachar; la Diresa para el humo sobre Huaraz.
- **Modelo:** U y V (la variable débil) → **mostrar el cono de error obligatoriamente**.
- **Viabilidad:** Áncash ⚠️ (el viento de la tarde es lo peor del modelo). Arequipa: el periurbano del Chachani y el Misti sería un caso fuerte en el futuro.
- **Riesgos:** decisiones de despacho con el viento débil; puede exagerar la precisión.
- **Prueba rápida:** reconstruir un incendio conocido de Áncash de 2024 (fecha y lugar de la prensa) con el GFS histórico y ver si el corredor tiene sentido.

### Opción 6 · Interfaz periurbana: cerros cerca de la ciudad
- **Idea:** foco en los bordes urbanos (laderas de Huaraz e Independencia; en Arequipa, Cayma y Cerro Colorado al pie del Chachani), donde la quema de basura y pastos amenaza viviendas. **Disruptivo:** casi nadie trata el **incendio periurbano andino**.
- **Usuario:** la junta vecinal o el serenazgo y el área de riesgo municipal.
- **Modelo:** índice por celda en las laderas pegadas a la ciudad + viento hacia los barrios.
- **Viabilidad:** Áncash ✅ (Huaraz está dentro del dominio). Arequipa: un caso de expansión muy visible (Chachani, nov-2026) [11].
- **Riesgos:** a 3 km, un borde urbano son pocas celdas; la resolución es justa.
- **Prueba rápida:** identificar las celdas de las laderas de Huaraz en el DEM y ver su índice en julio de 2024.

### Opción 7 · «Caja negra del incendio»: reconstrucción posterior para la fiscalización y los seguros
- **Idea:** con el GFS histórico (Open-Meteo *historical forecast*) y el mismo modelo, reconstruir **las condiciones hora por hora del día y el lugar del incendio**. Sirve a OEFA, SERFOR o la fiscalía (¿se quemó en condiciones extremas pese a la alerta?) y a la evaluación de daños. **Disruptivo:** es evidencia meteorológica local donde no hay estaciones.
- **Usuario:** el fiscalizador (OEFA/ATFFS) o el analista del COER.
- **Modelo:** el mismo modelo, en modo histórico, sin reentrenar ✅ (cumple las reglas).
- **Viabilidad:** Áncash ✅ técnica alta. Arequipa: encaja con la ordenanza (OEFA fiscaliza) [6], pero requiere el dominio.
- **Riesgos:** valor legal dudoso (emula al WRF, no es una medición); adopción lenta.
- **Prueba rápida:** generar el informe de una fecha de julio de 2024.

### Opción 8 · Capa de confianza honesta como producto
- **Idea:** cada aviso trae «qué tan seguro estoy aquí y a esta hora» (error del modelo por zona y hora, D10, + dispersión entre semillas). **Disruptivo:** ningún competidor (apps de clima ni repos de incendios) muestra su propio error. Genera confianza institucional.
- **Usuario:** cualquier usuario institucional; es el mejor argumento ante el jurado en Q&A.
- **Modelo:** usa los errores ya medidos (`experiments/informe_D10_*`). No requiere entrenar.
- **Viabilidad:** Áncash ✅ bajo costo. Arequipa: igual.
- **Riesgos:** puede confundir al usuario rural → mostrarla solo en el tablero, no en el mensaje.
- **Prueba rápida:** una tabla de error por hora y zona para la vertiente oeste.

### Opción 9 · Alternativa a la quema: conectar el riesgo con la acción sustituta
- **Idea:** cuando el pronóstico marca riesgo alto, el mensaje ofrece la **alternativa concreta** (incorporar el rastrojo, compostar, cortafuego, apoyo de la agencia agraria) y registra un «compromiso de no quema» de la comunidad. **Disruptivo:** ataca la causa conductual, no solo el clima.
- **Usuario:** la comunidad campesina y la agencia agraria o SERFOR (campañas).
- **Modelo:** decide **cuándo y dónde** enfocar la campaña (los días y distritos de más riesgo).
- **Viabilidad:** Áncash ✅. Arequipa ✅ **encaja de lleno con la ordenanza** (prevención y sensibilización) [6].
- **Riesgos:** depende de que existan alternativas reales y de un aliado; es difícil de demostrar en 3 días.
- **Prueba rápida:** una plantilla de mensaje + consultar a la agencia agraria qué alternativas promueve [POR VERIFICAR].

### Opción 10 · Ruta Arequipa: el emulador como servicio regional
- **Idea:** presentar el pipeline (WRF → emulador → alerta) como **replicable**: con una corrida WRF de Arequipa (p. ej. con una universidad local), el mismo código entrena otro emulador. **Disruptivo:** convierte un modelo físico caro en un servicio barato que cualquier gobierno regional puede pedir.
- **Usuario:** el GORE Arequipa / COER, SENAMHI DZ6 y la UNSA como socio técnico [SUPUESTO].
- **Modelo:** la arquitectura y el método (no los pesos) se reusan; **hay que reentrenar** con un WRF nuevo.
- **Viabilidad:** Áncash: es la prueba de concepto. Arequipa: plazo de meses, no de días.
- **Riesgos:** sin un WRF de Arequipa no hay nada que mostrar. Prometerlo en la demo sería deshonesto.
- **Prueba rápida:** una diapositiva de «escala» con el mapa de las provincias críticas de Arequipa (§3.2) y el requisito explícito del WRF.

---

## 5. Matriz comparativa (juicio del equipo, no una medición)

Escala 1–5. **Valor** (20 pts de la rúbrica), **Punta a punta** (15), **Originalidad** (10), **Encaje** con la precisión del modelo y **Viable al 8-dic** (3 días).

| # | Opción | Valor | Punta a punta | Original | Encaje | Viable 8-dic | Comentario |
|---|---|---|---|---|---|---|---|
| 1 | Pronóstico de escape | 5 | 5 | 4 | 4 | 4 | **Núcleo recomendado** |
| 2 | Radio y voz en quechua | 4 | 4 | 5 | 4 | 4 | Canal que acompaña a la 1 |
| 3 | Brigadista y pre-posicionamiento | 4 | 4 | 4 | 3 | 4 | Buen segundo usuario |
| 4 | Tablero COER y municipio | 4 | 4 | 3 | 4 | 3 | El que paga (B2G) |
| 5 | Corredor de propagación y humo | 4 | 3 | 4 | 2 | 2 | El viento débil es un riesgo |
| 6 | Periurbano | 3 | 4 | 4 | 3 | 3 | Huaraz es visual en la demo |
| 7 | Caja negra posterior al incendio | 3 | 5 | 4 | 4 | 4 | Modo histórico: útil para la demo |
| 8 | Capa de confianza | 3 | 3 | 5 | 5 | 5 | Diferenciador barato, transversal |
| 9 | Alternativa a la quema | 4 | 2 | 4 | 3 | 2 | Bueno para la narrativa en Arequipa |
| 10 | Ruta Arequipa | 3 | 1 | 4 | — | 1 | Solo como «escala» en el pitch |

**Combinación sugerida (para discutir):** el núcleo **1** (pronóstico de escape en Áncash), con **2** como canal (parte en quechua para la radio y WhatsApp), **8** como diferenciador y **10** como diapositiva de escala a Arequipa. La **7** sirve para que la demo funcione en diciembre con una fecha de julio de 2024.

---

## Fuentes
[1] INDECI (gob.pe): 1 754 incendios forestales registrados en 2024. https://www.gob.pe/institucion/indeci/noticias/1064254-1754-incendios-forestales-fueron-registrados-en-lo-que-va-del-ano · y Actualidad Ambiental: https://www.actualidadambiental.pe/?p=96566
[2] Andina, 15 fallecidos y 98 heridos (sep-2024): https://andina.pe/agencia/noticia-incendios-forestales-peru-dejan-15-fallecidos-y-98-heridos-lo-va-del-ano-1000637.aspx
[3] Mongabay (dic-2025), MapBiomas: https://es.mongabay.com/2025/12/incendios-forestales-millones-hectareas-quemadas-peru/
[4] SENAMHI, boletines de condiciones atmosféricas para incendios, DZ6 Arequipa (p. ej.): https://www.senamhi.gob.pe/load/file/04012SENA-69.pdf · https://www.senamhi.gob.pe/load/file/04012SENA-46.pdf
[5] SISMATE: Andina, https://andina.pe/agencia/noticia-sismate-envia-segundo-mensaje-prueba-te-llego-alerta-a-tu-celular-892819.aspx · UIT/INDECI, https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Documents/2017/Bogota/Presentations/S3_Experiencia%20Peruana%20en%20el%20Uso%20de%20las%20TIC%20en%20la%20Gesti%C3%B3n%20del%20Riesgo%20de%20Desastres_Carlos%20Valdez.pdf
[6] El Peruano, ordenanza regional de Arequipa (adecuación de la 487): https://busquedas.elperuano.pe/dispositivo/NL/2517386-1 [POR VERIFICAR la fecha y la vigencia]
[7] El Búho (sep-2024), 47 incendios y 2 400 ha: https://elbuho.pe/2024/09/incendios-forestales-en-arequipa-que-causo-47-incendios-durante-2024-destruyendo-2-400-hectareas/ · El Búho, pico de agosto: https://elbuho.pe/2024/09/incendios-forestales-en-arequipa-agosto-registra-pico-historico-con-22-emergencias-y-acumulado-de-54-siniestros-en-el-2024/
[8] Gestión, 54 incendios en 2024: https://gestion.pe/peru/arequipa-en-lo-que-va-del-ano-2024-se-han-registrado-54-incendios-forestales-noticia/ · Diario Correo: https://diariocorreo.pe/edicion/arequipa/se-registraron-47-incendios-forestales-en-arequipa-que-danaron-2-mil-400-hectareas-noticia/
[9] El Búho, nivel extremo en Caylloma y La Unión: https://elbuho.pe/?p=434368 · temporada 2026: https://elbuho.pe/?p=435092
[10] RPP, Tisco (Caylloma): https://rpp.pe/peru/arequipa/incendio-forestal-en-caylloma-arrasa-con-al-menos-50-hectareas-de-areas-naturales-en-tisco-noticia-1655342 · Peru21, 120 ha en Caylloma: https://peru21.pe/peru/arequipa-incendio-forestal-arrasa-con-120-hectareas-en-caylloma/
[11] El Búho, Chachani (nov-2026): https://elbuho.pe/?p=443839 · https://elbuho.pe/?p=444136 · El Peruano: https://elperuano.pe/noticia/309612-controlan-incendio-forestal-en-las-faldas-del-volcan-chachani-con-apoyo-del-ejercito-e-indeci-video
[12] Infobae, Cotahuasi (400 ha de puna, sep-2025): https://www.infobae.com/peru/2025/09/10/incendio-en-la-reserva-de-cotahuasi-fue-controlado-tras-afectar-400-hectareas-de-puna/ · El Búho, Misti: https://elbuho.pe/2025/09/arequipa-por-incendio-en-faldas-del-misti-tardarian-3-anos-en-recuperar-ecosistema/
[13] El Búho (ago-2025), condiciones altas en un cuarto del territorio: https://elbuho.pe/2025/08/arequipa-alertan-inminentes-incendios-forestales-y-altas-condiciones-en-un-cuarto-del-territorio/
[14] Andina, primera brigada forestal de voluntarios en Caylloma: https://andina.pe/agencia/noticia-arequipa-caylloma-forma-primera-brigada-forestal-voluntarios-para-combatir-incendios-898722.aspx
[15] El Búho, «temporada intensa sin ninguna prevención»: https://elbuho.pe/?p=441413
[16] Fuentes de Áncash y de soluciones internacionales: ver `docs/producto/guias/analisis_producto_negocio.pdf` (Fuentes) y `docs/producto/analisis/producto_problemas_soluciones.md`.

> **Notas de rigor:** las cifras de Arequipa vienen de prensa y de los resúmenes del buscador; varias no coinciden entre sí. Antes de citarlas en el pitch, abrir la fuente y, de ser posible, el reporte del COER. La relación entre el índice y los incendios reales **no está medida** todavía en nuestro repo.
