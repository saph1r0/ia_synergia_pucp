# Producto · problemas reales de la zona y soluciones que ya existen

**SynergIA · 2-12-2026.** Investigación para elegir el usuario y la decisión del producto. Todo ocurre **dentro del
dominio de los datos** (lat −10.26 a −8.40, lon −78.03 a −77.10): Huaraz, Recuay, Carhuaz, Yungay, Sihuas, Llanganuco,
Pastoruri, Huascarán, Churup y Palcacocha.

Para cada problema: qué pasa, qué se ha hecho en Perú (y en Áncash si existe), **qué falta**, qué han hecho otros
países o instituciones y cómo encaja nuestro modelo (RH, T, U, V a 3 km, cada hora, desde el GFS).

> **Cómo se verificó:** búsquedas web del 2-12-2026 (notas de prensa, páginas oficiales y documentos públicos). La
> mayoría se leyó por resumen o fragmento, no el documento completo; donde una cifra es dudosa o las fuentes no
> coinciden, se indica. Antes de citar una cifra en el pitch o el reporte, abrir la fuente.

---

## Resumen

| Problema | ¿Encaja con el modelo? | ¿Hay solución en Perú? | Vacío que podría llenar el producto |
|---|---|---|---|
| 1. Incendios por quema agrícola | **Muy bien** (RH + T + viento) | Parcial: boletines nacionales del SENAMHI, brigadas comunales | No hay un sistema de **cuándo se puede quemar** (calendario o aviso de quema) ni un riesgo por quebrada y hora |
| 2. Heladas en agricultura y ganadería | Bien (T) | Sí, pero **reactivo**: kits, cobertizos, seguro | Los avisos son por región y "sobre X m"; no hay un aviso **por parcela y noche** ni por celular en Áncash |
| 3. Andinismo y trekking | Medio (viento, T; el viento es la variable más débil del modelo) | Parcial: Meteo-Huascarán (piloto del SENAMHI, 2024), guías y rescate policial | No se encontró un pronóstico público **por ruta y altura** para la Cordillera Blanca |
| 4. Salud respiratoria por frío | Medio (T) | Sí: vacunación, "Abrigamos Vidas", viviendas Sumaq Wasi / Wasiymi | Las campañas son por temporada, no se activan según el pronóstico de cada comunidad |
| 5. Vientos fuertes | Bajo dentro del dominio | Solo avisos del SENAMHI, casi todos para la costa | No se encontraron soluciones específicas en la sierra de Áncash |
| 6. Laguna Palcacocha (aluvión) | **No** (lo dispara una avalancha o un sismo) | Sí: sifones desde 2011, sistema de alerta con fallas | Fuera del alcance del modelo; no prometer nada aquí |

---

## 1. Incendios forestales por quema agrícola

### El problema
- **2024:** 396 incendios y 8 590 ha destruidas en Áncash, uno de sus peores años según el COER. El gobierno regional
  pidió declarar la emergencia (unas 5 000 ha y cuatro fallecidos a mediados de septiembre), pero el Ejecutivo solo
  la declaró en Amazonas, San Martín y Ucayali.
- **2026 (al 12-oct):** 203 incendios y más de 4 880 ha. Septiembre fue el peor mes (65); Huaraz la provincia con más
  casos (42), seguida de Carhuaz, Yungay y Sihuas (11 cada una).
- **Parque Nacional Huascarán (2026):** seis incendios, unas 900 ha. Uno en Llanganuco (desde el 2-oct, más de 50 ha,
  bosques de *Polylepis*); el SERNANP cerró temporalmente la quebrada a los visitantes.
- **Causa principal:** la quema de pastos para preparar la tierra (EFE, COER).

### Qué se ha hecho en Perú
| Quién | Qué | Alcance / resultado |
|---|---|---|
| **SENAMHI** | Boletín **diario** de condiciones atmosféricas para incendios (humedad, viento, precipitación, días sin lluvia), boletín semanal, perspectiva trimestral (en prueba) y avisos por umbrales para las autoridades del SINAGERD | Escala **nacional y regional**. Una tesis de La Molina (2026) evaluó los pronósticos semanales de 2022–2024 contra los registros del INDECI y los consideró útiles como alerta temprana |
| **SERFOR** + programa Bosques Productivos Sostenibles | Capacitó a **95 brigadistas comunales** de 8 comunidades de Áncash (oct-2026), con el INDECI y el personal del Parque | Primera respuesta: avisar a las autoridades y proteger a la población, **sin combatir el fuego** |
| **SERFOR** | Monitoreo permanente de focos de calor y alertas a las autoridades | Nacional; detecta el incendio **cuando ya existe** |
| **MINAM / SERNANP** | Equipamiento a 21 guardaparques del Parque Nacional Huascarán (oct-2026); meta nacional de 900 guardaparques bomberos | Respuesta, no prevención |

### Qué falta (vacío)
- **No se encontró en Perú un sistema que diga cuándo se puede quemar**: ni calendario de quemas, ni aviso o
  autorización de quema ligada al pronóstico. Todo lo encontrado es detección y respuesta.
- Los boletines del SENAMHI no bajan a la escala de una quebrada ni de una hora del día.

### Lo que han hecho otros países
| País / institución | Qué hace | Qué se puede copiar |
|---|---|---|
| **Chile · CONAF** | **Calendario de Quemas** anual con fechas, horarios y condiciones meteorológicas permitidas por zona. El agricultor da **aviso de quema** (web o una de 106 oficinas) y recibe un comprobante que solo vale **para la fecha y horas asignadas**. Las direcciones regionales suspenden o cambian el calendario según el clima; Carabineros, SAG y CONAF fiscalizan | **El ejemplo más directo.** El producto puede dar el equivalente: "hoy entre las X y las Y en tu quebrada, sí / no conviene quemar" |
| **Bolivia · ABT** (Ley 1171 de 2019) | Calendario de quemas **regionalizado**; quien quema con autorización debe informar el día y la hora a la ABT y a la unidad forestal municipal. En 2024 un decreto suspendió todas las autorizaciones (no se verificó si sigue vigente) | El calendario por zona y el aviso a la municipalidad |
| **Canadá · Fire Weather Index (FWI)** | Seis componentes. El código de humedad del combustible fino (FFMC) usa **temperatura, humedad relativa, viento y lluvia**; el índice de propagación inicial (ISI) usa el **viento** y el FFMC | Base técnica para el índice: nuestro modelo da T, RH y viento; la lluvia habría que tomarla de Open-Meteo o asumir días secos |
| **Australia · AFDRS** (desde el 1-sep-2022, igual en todo el país) | Calificación diaria del peligro (Moderado, Alto, Extremo, Catastrófico) según el pronóstico, el tipo de vegetación y el combustible; no se emite en días de riesgo mínimo | Cómo comunicarlo: **pocos niveles, con acciones claras** por nivel |

### Cómo encaja nuestro modelo
Es el problema que mejor encaja: **usa las 4 variables**, la temporada (jul–oct) coincide con el periodo de test
(jul–ago) y tiene una decisión diaria concreta (*¿quemo hoy, a qué hora?*). Usuarios: el agricultor que quema, el
guardaparque o la brigada comunal y el COER o la municipalidad que vigila.

---

## 2. Heladas en agricultura y ganadería

### El problema
- **Julio de 2025:** −8 °C en Pastoruri (SENAMHI). En Recuay, la Liga Agraria reportó pastos y cultivos secos en una
  semana; los afectados acuden al Seguro Agrario Catastrófico.
- **2026:** Áncash en las alertas naranja del 15–16 de mayo (0 a −4 °C sobre 3 200 m) y del 10–12 de junio.
- **Alpacas:** Gestión advierte riesgo en 328 distritos (Áncash entre ellos) y mortalidad de crías de hasta 20 % (nota
  de alrededor de 2024).

### Qué se ha hecho en Perú
| Quién | Qué | Alcance / resultado |
|---|---|---|
| **MIDAGRI / Agro Rural** · Plan Multisectorial ante Heladas y Friaje 2026 | **3 766 cobertizos** (para 451 920 animales), **3 290 fitotoldos**, **17 805 kits veterinarios** (antiparasitarios, antibiótico, vitamina); 429 distritos, unas 43 000 familias | **Áncash recibió 610 kits veterinarios.** Los kits llegaron al 100 % de la meta; a julio de 2026 los cobertizos y fitotoldos seguían en ejecución. Algunas notas dicen que el plan cubre 2025–2027 |
| **Agro Rural** | Entrega de kits para proteger cultivos frente a heladas en 14 regiones | Nacional |
| **MIDAGRI** · Seguro Agrícola Catastrófico (SAC) | Paga entre S/ 800 y S/ 1 000 por hectárea afectada y verificada (las fuentes no coinciden), hasta 10 ha por beneficiario | Áncash: cobertura de hasta **76 000 ha** en la campaña 2025–2026; granizadas y heladas fueron los principales peligros de 2024–2025. A nivel nacional la campaña 2024–2025 indemnizó 14 083 ha de 12 192 productores (S/ 10.9 millones). **No se encontraron cifras de heladas solo para Áncash** |
| **SENAMHI** | Avisos de heladas por región y franja de altura | Puno tiene una sección de avisos de heladas y friaje; el SENAMHI y Helvetas validaron un **sistema de alerta temprana para sequía** en Puno (2021), no para heladas |

### Qué falta (vacío)
- Casi todo es **reactivo** (kits, cobertizos, seguro después del daño) o por región.
- **No se encontró un sistema de alerta de heladas que llegue al celular del agricultor en Áncash**, ni avisos por
  parcela o quebrada. Tampoco un sistema de alerta temprana de heladas en el sector agrario como el de sequía de Puno.

### Lo que han hecho otros países
| País / institución | Qué hace | Qué se puede copiar |
|---|---|---|
| **Argentina · INTA San Pedro** (desde 1998) | **Servicio de alarma de heladas** para productores de durazno y arándano: SMS desde 2011, Twitter desde 2014, **WhatsApp y Facebook desde 2015**. El productor se inscribe y elige el canal | Inscripción simple y aviso por **WhatsApp** |
| **Argentina · INTA y Universidad Nacional de San Luis** (nov-2026) | Sensores + inteligencia artificial que anticipan heladas y ráfagas **hasta 6 horas** antes, con un panel en el celular (hortalizas bajo cubierta) | Muestra que la IA ya se usa para esto en la región |
| **Chile · Red Agroclimática Nacional (RAN-AGROMET)** · INIA, FIA y otros | 433 estaciones automáticas; alertas de heladas y golpes de calor al **celular o correo**; la alerta sale a las **22 h**; los asesores técnicos pueden inscribir a los productores que atienden | La hora fija del aviso (antes de dormir) y que el **técnico inscriba** al agricultor |
| **Colombia · Boyacá** (papa, Oicatá) | Modelo predictivo que envía **SMS automáticos** cuando detecta un escenario de helada | El caso más parecido en cultivo andino (papa) |

### Cómo encaja nuestro modelo
Encaja bien con la temperatura por hora y por celda de 3 km. Vacío claro: avisar **la noche anterior y por
quebrada**. Riesgo: es la idea del ejemplo oficial (`app/ejemplo_producto.py`, eliminado el 6-dic-2026), así que otros equipos probablemente
también la usen.

---

## 3. Andinismo y trekking en la Cordillera Blanca

### El problema
- **2025:** cuatro muertes en el Huascarán y el Artesonraju; un porteador murió sepultado por una avalancha.
- **2026:** dos turistas israelíes con **hipotermia y mal de altura** en la laguna Churup (mayo; una murió);
  tres andinistas perdieron comunicación a unos 6 400 m en el Huascarán (julio; las fuentes no coinciden sobre el
  desenlace); un montañista chileno murió en la cara noreste del Huascarán (agosto; el rescate se complicó por el frío).
- Ninguna nota atribuye las muertes al viento o al frío como causa principal: fueron sobre todo caídas y avalanchas.

### Qué se ha hecho en Perú
| Quién | Qué | Alcance / resultado |
|---|---|---|
| **SENAMHI · Meteo-Huascarán** (FONDECYT #75907; taller de cierre en **junio de 2024**) | **El antecedente más parecido a nuestro producto:** modelos de *deep learning* para vigilar el tiempo y anticipar peligros en el Parque Nacional Huascarán; alertas de **tormentas eléctricas a muy corto plazo** y pronósticos de varios días para un ecoturismo seguro. Usó imágenes de webcam y sensores | **No se pudo confirmar** que esté operando hoy para los visitantes. Su foco son tormentas y corto plazo |
| **SERNANP / Parque Nacional Huascarán** | Registro de andinistas; guía certificado u operador autorizado cada vez más exigido en 2026; cierres temporales (p. ej. prohibición sobre 5 000 m del 24-dic-2025 al 31-mar-2026) | Las fuentes no coinciden sobre si basta el carné de un club. Confirmar en la oficina del Parque en Huaraz |
| **Policía · rescate de alta montaña** | Contactos publicados en el portal de visitantes del SERNANP | Respuesta, no prevención |
| **SENAMHI Huaraz** | Pronósticos y avisos generales; una línea de WhatsApp de 24 h aparece en un documento antiguo (confirmar) | **No se encontró un pronóstico de montaña público para la Cordillera Blanca** |

### Qué falta (vacío)
- No se encontró un **pronóstico público por ruta y altura** (viento y sensación térmica en el campo base, el campo
  alto y la cumbre). Hoy los andinistas usan servicios globales como mountain-forecast o Meteoblue.

### Lo que han hecho otros países
| País / institución | Qué hace | Qué se puede copiar |
|---|---|---|
| **Escocia · Mountain Weather Information Service (MWIS)**, financiado por el gobierno escocés vía Mountaineering Scotland | Pronóstico diario por región de montaña que responde preguntas del andinista: **cuánto viento hay en las cumbres**, cuánta lluvia, si se despejan las nubes; más una sección "Looking ahead" | El **formato por preguntas**, pensado para decidir si se sube o no |
| **Argentina · Parque Provincial Aconcagua** (proyecto Wayra, 2025) | Cinco estaciones meteorológicas en los campos base (Plaza de Mulas 4 300 m, Plaza Argentina 4 200 m, Glaciar Horcones Superior 4 350 m) para pronósticos más ajustados a las expediciones | Ubicar el pronóstico en los **puntos de la ruta** (campos base), no en la cumbre genérica |

### Cómo encaja nuestro modelo
Medio. La decisión es clara (subir o no, a qué hora), pero el viento es la variable más débil del modelo (informe D10),
sobre todo en la vertiente oeste, y la celda de 3 km no representa bien una cumbre aislada. Hay que diferenciarse
de Meteo-Huascarán: ellos se enfocan en tormentas; nosotros podríamos dar **viento y frío por ruta** a 48 h.

---

## 4. Salud respiratoria por frío

### El problema
- Julio de 2025: un médico de Huaraz advirtió un aumento de neumonías en niños y adultos mayores por el frío extremo.
- Andina: la Red de Salud Pacífico Sur reportó **8 658 infecciones respiratorias agudas en menores de 5 años** y un
  aumento de neumonías del 50 % en niños (**no se confirmó el año** de esa nota).

### Qué se ha hecho en Perú
| Quién | Qué | Alcance / resultado |
|---|---|---|
| **MINSA** | Vacunación contra influenza y neumococo en regiones con heladas y friaje (niños menores de 5 años y adultos mayores); campaña **"Abrigamos Vidas"** | Las notas de 2025 encontradas son de Cusco y Puno; **no se encontró una campaña 2025–2026 específica de Áncash**. La DIRESA Áncash recibió más de 150 000 vacunas de influenza en algún año (sin año en la nota) |
| **Ministerio de Vivienda · Sumaq Wasi / Wasiymi** | Viviendas bioclimáticas para zonas altoandinas; el ministerio afirma que llegan a **hasta 14 °C más que afuera** | Más de 6 300 Wasiymi a nivel nacional; **106 en Áncash**. La cifra de 14 °C es del propio ministerio. Una tesis PUCP en Chuna (Chavín de Huántar, Áncash) plantea que mejoran frente a la vivienda tradicional pero podrían quedarse cortas en confort |

### Qué falta (vacío)
- Las campañas son **por temporada**, no se activan según el pronóstico de cada comunidad.
- No se encontró un sistema de alerta de **salud por frío** en el Perú.

### Lo que han hecho otros países
| País / institución | Qué hace | Qué se puede copiar |
|---|---|---|
| **Reino Unido · UKHSA + Met Office · Cold-Health Alerts** (1-nov al 30-mar) | Alertas por colores (amarillo, ámbar, rojo) según el **impacto en la salud** y su probabilidad, no solo un umbral de temperatura (cambio de junio de 2023). El amarillo es para los más vulnerables. Inscripción por región y tablero en vivo | El enfoque **"por impacto"**: avisar a la posta y al colegio qué hacer, no solo la temperatura |

### Cómo encaja nuestro modelo
Medio: solo usa la temperatura y la evidencia local es más débil. Puede ser una **capa extra** del producto de
heladas (mismo pronóstico, otro usuario: la posta de salud).

---

## 5. Vientos fuertes

- Andina reporta entre 74 y 78 emergencias por vientos fuertes en un año en Áncash (viviendas, colegios, líneas de
  agua), pero **el año no está claro**.
- Casi todos los avisos del SENAMHI de 2026 son **para la costa de Áncash**, fuera del dominio.
- **No se encontraron soluciones específicas** para el viento en la sierra de Áncash más allá de los avisos del
  SENAMHI y la respuesta del INDECI. Tampoco un ejemplo extranjero que encaje mejor que el enfoque "por impacto" del
  punto 4.

---

## 6. Laguna Palcacocha (riesgo de aluvión sobre Huaraz)

### Qué se ha hecho en Perú
| Quién | Qué | Estado |
|---|---|---|
| **Gobierno Regional de Áncash** | **Sifones** para bajar el nivel de la laguna desde 2011 (medida temporal) | En 2026, 10 sifones operativos y volumen bajo 15 millones de m³ |
| **Sistema de alerta temprana (SAT)** | Instalado en la laguna | Denuncia (ago-2026) de que **no recibe mantenimiento desde 2021**; el gobierno regional lo niega y dice que coordina con el INAIGEM y el IGP. La Contraloría verificó el sistema (ago-2026) |
| **INAIGEM / CENEPRED** | Actualización del mapa de peligro de la subcuenca Quilcay y modelado del aluvión (sep-2026); escenarios para Palcacocha y Tullpacocha | En curso |
| **Proyecto Glaciares+ (COSUDE / CARE Perú)** | Sistemas de alerta en Carhuaz y Cusco | En 2019 el SAT de Palcacocha seguía pendiente; no se encontró su resultado |

### Lo que han hecho otros países
| País | Qué hace | Lección |
|---|---|---|
| **Nepal** · Tsho Rolpa e Imja | Bajaron el nivel de las lagunas (unos 3 m en Tsho Rolpa en 2000; unos 3.4 m en Imja en 2016–2017). Los científicos dicen que **no basta** (el plan original de Tsho Rolpa era hasta 20 m) y los sistemas de alerta instalados **dejaron de funcionar** | Igual que en Palcacocha: obras a medias y sistemas sin mantenimiento |
| **Nepal** · proyecto GLOF-Sanjibani (PNUD, 2026–2033) | Bajar otras cuatro lagunas (Dona, Lumding Tsho, Lower Barun y Hongu 2) y reinstalar equipos de alerta | Financiamiento de largo plazo |

### Cómo encaja nuestro modelo
**No encaja.** El aluvión lo dispara una avalancha o un sismo, no la temperatura del día. Sirve solo como contexto
(pérdida glaciar de alrededor de 42 % en Perú en seis décadas, sobre todo en la Cordillera Blanca). No prometer
nada sobre Palcacocha en el producto.

---

## Canales para llegar al usuario (transversal)

| Canal | Qué es | Ojo |
|---|---|---|
| **SISMATE** (MTC, administrado por el INDECI) | Alertas a todos los celulares por *cell broadcast*. Se usó el 9-ene-2026 para un aviso de lluvias del SENAMHI | Solo lo activan las autoridades. En mayo de 2026 fue **vulnerado** y envió mensajes falsos. No se encontró su uso para heladas o incendios |
| **WhatsApp** | Lo que usa el INTA desde 2015 | El canal más realista para un MVP |
| **Técnico intermediario** | En Chile el asesor técnico inscribe a los productores que atiende | En Áncash podrían ser la Agencia Agraria, el guardaparque o la brigada comunal |

## Conclusión para el producto

1. **El vacío más claro y mejor documentado es el de incendios:** en Perú hay detección y respuesta, pero **no un
   "calendario de quemas" ligado al pronóstico** como el de la CONAF en Chile. Nuestro modelo da justo lo que necesita
   (RH, T y viento por quebrada y hora).
2. **Heladas** es la segunda capa: lo que hay en Perú es reactivo (kits, cobertizos, seguro); el vacío es el aviso la
   noche anterior y por quebrada, como el INTA o el RAN-AGROMET.
3. **Meteo-Huascarán** (SENAMHI, 2024) es el antecedente más parecido en la zona: hay que citarlo y diferenciarse
   (ellos se enfocan en tormentas para el ecoturismo).
4. **No hay solución encontrada** para el viento en la sierra de Áncash ni para una alerta de salud por frío ligada al
   pronóstico; y **Palcacocha está fuera del alcance** del modelo.

---

## Fuentes

**Incendios**
- Andina, 187 incendios en 2026: https://andina.pe/agencia/noticia-incendios-forestales-suman-187-la-region-ancash-lo-va-del-2026-1094978.aspx
- Áncash Noticias, 203 incendios y 4 880 ha: https://ancashnoticias.com/2026/10/12/ancash-registra-203-incendios-forestales-y-mas-de-4880-hectareas-de-cobertura-natural-destruidas
- Áncash Noticias, 900 ha en el PN Huascarán: https://ancashnoticias.com/2026/10/12/seis-incendios-forestales-afectan-900-hectareas-del-parque-nacional-huascaran
- Áncash Noticias, Llanganuco: https://ancashnoticias.com/2026/10/08/ancash-mas-de-50-hectareas-del-parque-nacional-huascaran-fueron-afectadas-por-incendio-en-llanganuco
- SWI/EFE, quema de pastos: https://www.swissinfo.ch/spa/la-regi%C3%B3n-peruana-de-%C3%81ncash-reporta-47-incendios-forestales-en-lo-que-va-de-2026/91846489
- Exitosa, pedido de emergencia 2024: https://www.exitosanoticias.pe/exitosa-peru/exigen-declarar-ancash-estado-emergencia-incendios-forestales-son-5-mil-hectareas-afectadas-n135124
- Gob.pe, emergencia en 3 regiones (2024): https://www.gob.pe/institucion/presidencia/noticias/1024206-gobierno-declara-en-emergencia-regiones-de-amazonas-san-martin-y-ucayali-por-presencia-de-incendios-forestales
- Andina, 2024 vs 2026: https://andina.pe/agencia/noticia-incendios-forestales-aumentan-ancash-las-ultimas-semanas-pero-cifra-es-menor-a-2024-1040632.aspx
- SENAMHI, boletín diario de incendios (dic-2025): https://www.senamhi.gob.pe/load/file/02256SENA-1274.pdf
- SENAMHI, procedimiento de avisos PR-DMA-006: https://www.senamhi.gob.pe/load/file/00711SENA-107.pdf
- SENAMHI, perspectiva trimestral: https://www.senamhi.gob.pe/load/file/02259SENA-40.pdf
- Tesis La Molina, evaluación de pronósticos de incendios: https://repositorio.lamolina.edu.pe/items/62824471-790e-47c5-ad5e-9483158c31f9
- SERFOR, 95 brigadistas comunales: https://www.agroperu.pe/ancash-serfor-capacita-a-95-brigadistas-comunales-para-prevenir-incendios-forestales/
- SERFOR, monitoreo de incendios: https://www.gob.pe/institucion/serfor/noticias/1452499-serfor-realiza-monitoreo-permanente-de-incendios-forestales-y-emite-alerta-a-autoridades-competentes-a-nivel-nacional
- MINAM, respuesta en Áncash: https://www.agroperu.pe/minam-refuerza-la-respuesta-ante-incendios-forestales-en-ancash/
- El Peruano, equipamiento al SERNANP: https://elperuano.pe/noticia/306654-ministro-huaroc-entrego-equipamiento-al-sernanp-para-la-atencion-de-incendios-forestales
- CONAF, aviso de quema controlada (ChileAtiende): https://www.chileatiende.gob.cl/fichas/742-aviso-de-quema-controlada
- Chile, Reglamento sobre roce a fuego: https://www.bcn.cl/leychile/navegar?idNorma=147733
- CNN Chile, CONAF actualiza el uso del fuego: https://www.cnnchile.com/pais/conaf-actualizo-informacion-uso-fuego-quema-controlada-cinco-regiones-modificaron-estatus/
- Bolivia, Ley 1171: https://www.lexivox.org/norms/BO-L-N1171.html
- Bolivia, pausa ambiental 2024: https://correodelsur.com/politica/20240912/gobierno-decreta-pausa-ambiental.html
- Canadá, Fire Weather Index: https://natural-resources.canada.ca/forests-forestry/wildland-fires/canada-fire-weather-index-system
- Australia, AFDRS (CSIRO): https://publish.csiro.au/wf/wf23140

**Heladas**
- Áncash Noticias, Recuay 2025: https://ancashnoticias.com/2025/07/14/ancash-heladas-extremas-en-recuay-danan-cultivos-y-pastos/
- Infobae, alerta mayo 2026: https://www.infobae.com/peru/2026/05/13/senamhi-activa-alerta-naranja-durante-47-horas-por-temperaturas-bajo-cero-en-14-regiones-del-pais/
- Gestión, alpacas: https://gestion.pe/peru/crias-de-alpaca-no-resistirian-fuertes-heladas-y-tasa-de-mortalidad-aumentaria-las-razones-clima-bajas-temperaturas-en-la-sierra-ascalpe-midagri-noticia/
- Andina, Plan ante Heladas y Friaje 2026: https://andina.pe/agencia/noticia-plan-ante-heladas-y-friaje-2026-protegera-a-mas-2-millones-cabeza-ganado-1063499.aspx
- Agropress, kits veterinarios: https://agropress.pe/noticias/gobierno-culmina-entrega-de-kits-veterinarios-para-proteger-a-1-78-millones-de-ovinos-y-camelidos/
- Agro Rural, kits para cultivos: https://www.gob.pe/institucion/agrorural/noticias/1423226-midagri-culmino-la-entrega-de-kits-para-fortalecer-los-cultivos-frente-a-las-heladas-en-14-regiones
- Agraria, SAC en Áncash 2025–2026: https://agraria.pe/noticias/seguro-agricola-catastrofico-preve-dar-cobertura-hasta-en-76-41658
- Congreso, SAC 2024–2025: https://www.congreso.gob.pe/Docs/comisiones2024/Agraria/files/ca_sesion_07.03.2025_(1).pdf
- Expreso, SAC hasta S/ 1 000/ha: https://www.expreso.com.pe/economia/seguro-agricola-catastrofico-cubre-hasta-s-1000-por-hectarea-ante-lluvias-y-heladas-informa-midagri-noticia/1331640/
- SENAMHI Puno, avisos de heladas: https://www.senamhi.gob.pe/main.php?dp=puno&p=heladas-y-friajes-avisos
- SENAMHI, SAT de sequía en Puno: https://senamhi.gob.pe/main.php?dp=puno&n=1324&p=prensa
- INTA, servicio de alarma de heladas: https://intainforma.inta.gob.ar/ya-funciona-el-servicio-de-alarma-para-control-de-heladas/
- INTA y UNSL, IA para heladas: https://dataportuaria.com/es/argentina/agro/un-sistema-del-inta-y-la-unsl-anticipa-heladas-con-hasta-seis-horas-de-aviso
- FIA, alertas de la Red Agroclimática Nacional: https://www.fia.cl/agricultores-podran-ser-alertados-de-heladas-o-golpes-de-calor-en-su-celular-gracias-a-nueva-herramienta-de-la-red-agroclimatica-nacional/
- AGROMET, sistema de alertas: https://www.agromet.cl/nuevo-sistema-de-monitoreo-y-alertas-agromet
- FAO AGRIS, SAT de heladas en Boyacá: https://agris.fao.org/search/en/providers/124867/records/69427ca9f2f3b97244069c14

**Andinismo**
- Infobae, muertes 2025: https://www.infobae.com/peru/2025/06/28/muerte-en-el-huascaran-y-artesonraju-cuatro-montanistas-perdieron-la-vida-y-otra-quedo-grave-en-una-aventura-que-termino-en-tragedia/
- Infobae, julio 2026: https://www.infobae.com/peru/2026/07/18/nevado-mortal-la-historia-de-los-tres-montanistas-desaparecidos-en-el-huascaran-y-las-vidas-perdidas-en-la-nieve/
- Infobae, agosto 2026: https://www.infobae.com/peru/2026/08/05/tragedia-en-el-huascaran-turista-chilena-murio-tras-caida-en-la-montana-mas-alta-del-peru/
- Infobae, Churup: https://www.infobae.com/peru/2026/05/21/rescatan-a-turistas-israelies-en-huaraz-sufrieron-grave-caida-durante-trekking-a-la-laguna-churup/
- Andina, Meteo-Huascarán: https://andina.pe/agencia/noticia-senamhi-usara-inteligencia-artificial-para-monitorear-tiempo-y-clima-el-huascaran-990032.aspx
- TV Perú, Meteo-Huascarán: https://www.tvperu.gob.pe/novedades/tvperu/parque-nacional-huascaran-senamhi-empleara-inteligencia-artificial-para-el-monitoreo-del-tiempo-y-clima
- SENAMHI, tesis del proyecto Meteo-Huascarán: https://www.gob.pe/institucion/senamhi/noticias/502008-convocatorias-para-tesis-de-maestria-y-pregrado-proyecto-meteo-huascaran
- Evolution Treks, reglas del Parque 2026: https://www.evolutiontreksperu.com/huascaran-peru-guide-history-hiking-facts-maps-and-tours/
- Rock Climbing Realms, permisos y cierre sobre 5 000 m: https://rockclimbingrealms.com/peru-climbing-permits-logistics/
- MWIS, ejemplo de pronóstico: https://www.mwis.org.uk/assets/forecasts/wh-mwi-wm14324_2025-12-08_160114_5920.pdf
- El Sol, estaciones en el Aconcagua: https://www.elsol.com.ar/mendoza/instalaron-cinco-estaciones-meteorologicas-en-el-aconcagua-para-monitoreo-climatico-y-seguridad/
- Los Andes, estaciones en el Aconcagua: https://www.losandes.com.ar/sociedad/nuevas-estaciones-meteorologicas-el-aconcagua-como-impactaran-la-vida-cotidiana-mendoza-n5940649

**Salud**
- Áncash Noticias, neumonías en Huaraz: https://ancashnoticias.com/2025/07/03/huaraz-medico-advierte-aumento-de-neumonias-en-ninos-y-adultos-mayores-por-frio-extremo/
- Andina, IRAs en Áncash: https://andina.pe/agencia/noticia-ancash-alerta-incremento-infecciones-respiratorias-agudas-bajas-temperaturas-993417.aspx
- Andina, vacunas de influenza en Áncash: https://andina.pe/ingles/noticia-region-ancash-recibe-mas-150000-vacunas-contra-influenza-estacional-794969.aspx
- Andina, "Abrigamos Vidas": https://andina.pe/agencia/noticia-regiones-se-suman-a-campana-abrigamos-vidas-del-minsa-para-enfrentar-heladas-y-friaje-1032704.aspx
- El Peruano, viviendas Wasiymi: https://elperuano.pe/noticia/286705-mas-de-6300-viviendas-wasiymi-construidas-para-proteger-a-familias-ante-bajas-temperaturas
- Tesis PUCP, Sumaq Wasi en Chuna (Áncash): https://tesis.pucp.edu.pe/items/184c9cdf-83c4-4b84-af81-8ac792667523
- Gob.pe, acciones del Estado ante heladas y friaje: https://www.gob.pe/22681
- UKHSA, Weather-Health Alerting: https://www.gov.uk/guidance/weather-health-alerting-system
- UKHSA, guía de usuario: https://assets.publishing.service.gov.uk/media/65450c2b59b9f5001385a240/User-guide-impact-based-weather-and-health-alerting-system.pdf

**Vientos**
- Andina, emergencias por vientos: https://andina.pe/agencia/noticia-ancash-acumula-78-emergencias-vientos-fuertes-lo-va-del-ano-1087391.aspx

**Palcacocha y glaciares**
- Infobae, mapa de peligro: https://www.infobae.com/peru/2026/09/02/palcacocha-bajo-revision-huaraz-actualiza-el-mapa-de-riesgo-por-un-posible-desborde-de-su-laguna/
- Áncash Noticias, Contraloría verifica el sistema: https://ancashnoticias.com/2026/08/28/ancash-contraloria-verifica-sistema-de-vigilancia-de-palcacocha-y-advierten-riesgo-ante-eventual-desprendimiento-del-huascaran
- Prensa Regional Huaraz, lagunas en riesgo: https://prensaregionalhuaraz.com.pe/index.php/2026/08/28/ancash-concentra-la-mayor-cantidad-de-lagunas-glaciares-en-riesgo-critico-de-desborde/
- Mongabay / Glaciares+, falta de prevención (2019): https://proyectoglaciares.care.org.pe/peru-falta-de-prevencion-en-laguna-palcacocha-podria-ocasionar-desastre-en-huaraz/
- Kathmandu Post, Nepal drena cuatro lagunas: https://kathmandupost.com/climate-environment/2026/09/06/nepal-is-draining-four-glacial-lakes-scientists-say-it-is-not-enough
- Dialogue Earth, Tsho Rolpa: https://dialogue.earth/en/water/nepal-worries-about-tsho-rolpa-glacial-lake/
- Infobae, 42 % de pérdida glaciar: https://www.infobae.com/peru/2026/06/09/peru-perdio-cerca-del-42-de-su-superficie-glaciar-en-seis-decadas-especialista-del-inaigem-alerta-sobre-los-riesgos-del-deshielo/

**Canales**
- La República, SISMATE y aviso del SENAMHI (ene-2026): https://larepublica.pe/sociedad/2026/01/09/por-que-sono-la-alarma-de-sismate-hoy-en-peru-todo-sobre-la-alerta-meteorologica-de-senamhi-atmp-231534
- Infobae, vulneración del SISMATE (may-2026): https://www.infobae.com/peru/2026/05/22/como-vulneraron-el-sistema-de-alerta-temprana-sismate-para-enviar-mensajes-falsos/
