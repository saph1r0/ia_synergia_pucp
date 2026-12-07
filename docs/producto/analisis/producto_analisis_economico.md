# Producto · análisis económico: qué problema cuesta más y qué solución rinde más

**SynergIA · 3-12-2026.** Sigue a `producto_problemas_soluciones.md` y `producto_repos_comparacion.md`. Busca responder
tres preguntas con datos reales: **qué problema genera la mayor pérdida de dinero**, **qué solución rinde más por sol
invertido** y **dónde agrega valor económico nuestro modelo** (RH, T, U, V a 3 km, cada hora, desde el GFS).

> **Cómo se verificó.**
> - **Leídos en el texto completo del PDF** (las cifras de estos documentos se citan con su página o sección):
>   - Defensoría del Pueblo, Informe Defensorial 225 (incendios 2024, septiembre de 2024).
>   - CIES y MEF, *Los costos de la inacción: efectos de los friajes y las heladas* (Orihuela, Pérez y López, PUCP,
>     noviembre de 2023).
>   - MEF, *Estimación del costo social por fallecimiento prematuro* (valor estadístico de la vida, Seminario, 2017).
>   - SENAMHI, nota técnica sobre sistemas de alerta temprana (firmada digitalmente en abril de 2021).
>   - Presentación y resumen del proyecto Climandes (SENAMHI y MeteoSwiss) en la conferencia EMS 2018.
> - **El resto viene de notas de prensa** leídas por el resumen del buscador; se marcan como "prensa".
> - **Estimaciones propias:** la sección 4 hace cuentas propias con supuestos explícitos. No son cifras oficiales.
> - **Tipo de cambio:** S/ 3.8 por US$, el implícito en la cifra de incendios 2024 (US$ 57.9 M ≈ S/ 220 M). Solo sirve
>   para comparar órdenes de magnitud.

---

## Respuesta corta

1. **El problema que más dinero pierde cada año en el país son las heladas y el friaje.** No existe una cifra
   nacional consolidada de pérdidas, pero sobran indicios:
   - El SENAMHI las pone como el desastre natural más frecuente del Perú.
   - Hay 7 millones de personas en riesgo alto o muy alto.
   - Cada día bajo 0 °C recorta entre 0.3 % y 0.5 % el valor de la producción agrícola del hogar (CIES/MEF).
   - El Estado gasta decenas de millones de soles cada año en respuesta: S/ 94 M del MIDAGRI en 2024 y S/ 326 M en
     cobertizos entre 2019 y 2025.
2. **La mayor pérdida medida en un solo año la dejaron los incendios forestales de 2024:**
   - US$ 57.9 M (≈ S/ 220 M) **solo** en tierras agrícolas y recursos forestales, con 16 muertos (Defensoría).
   - El presupuesto de prevención del SERFOR ese año quedó en S/ 2.69 M. **La pérdida fue unas 80 veces lo que se
     destinó a prevenir.**
3. **La mayor pérdida potencial en un solo evento es un aluvión de Palcacocha**, con unas 29 000 personas expuestas
   en Huaraz e Independencia según el INDECI (2015). **Nuestro modelo no puede hacer nada ahí.**
4. **La solución que más rinde por sol invertido es la alerta temprana barata y local.**
   - La literatura reporta beneficios de 2 a 10 veces el costo.
   - En Puno, un aviso de heladas aumentaría la cosecha real en ~10 % (SENAMHI y MeteoSwiss).
   - **Para nuestro producto, la mayor ganancia marginal está en el aviso de quema (incendios) en la temporada seca de
     Áncash:**
     - La brecha entre pérdida y prevención es enorme.
     - El 95 % de los incendios los causa el ser humano, así que la decisión de quemar o no es controlable.
     - El modelo usa justo las variables del riesgo de incendio (RH, T y viento).
     - La temporada seca (julio–agosto) es el régimen en el que se evaluó el modelo.
   - **En segundo lugar va el aviso de heladas por parcela y noche:** el pozo de pérdidas es mayor, pero ya hay mucho
     gasto estatal y la campaña agrícola cae fuera de los meses en que se entrenó y evaluó el modelo.

---

## 1. Cuánto se pierde: problema por problema

| Problema | Pérdida a nivel nacional (dato real) | Áncash / dominio del modelo | Gasto del Estado (dato real) | Confiabilidad |
|---|---|---|---|---|
| **Heladas y friaje** | Sin cifra consolidada. 7 M de personas en riesgo alto o muy alto; 3.5 M ha agrícolas comprometidas; −0.3 % a −0.5 % del valor de la producción agrícola por cada día bajo 0 °C | Sin consolidado regional. Prensa: 22 ha en Tarica y Cátac, ~100 ha en Macashica (dic-2025) | S/ 94 M (MIDAGRI, 2024); S/ 326 M en 19 197 cobertizos (2019–2025); S/ 13.8 M en 3 290 fitotoldos (2026); Seguro Agrícola Catastrófico (SAC): S/ 10.9 M en 2024–2025 | Alta en los efectos (CIES/MEF); media en los montos (prensa) |
| **Incendios forestales** | **US$ 57.9 M (≈ S/ 220 M) en 2024**, solo tierras agrícolas y forestales; 16 muertos y 140 heridos | **2024: 396 incendios, 4 muertos, 8 590 ha de cobertura natural y 57 ha de cultivos.** 2026 (al 20-oct): 224 incendios, +24 % frente a 2025 | Prevención del SERFOR: S/ 7.5 M asignados, **recortados a S/ 2.69 M**, de los que se ejecutó el 67.5 % | Alta (Defensoría); el monto en US$ la Defensoría lo toma de la prensa |
| **Salud respiratoria por frío** | Incluida en el costo de las heladas: +1.89 % de infecciones respiratorias agudas (IRA) en niños por cada día bajo 0 °C | 8 658 IRA en menores de 5 años en la Red Pacífico Sur (año no confirmado) | Vacunación, "Abrigamos Vidas", viviendas Sumaq Wasi (sin monto encontrado) | Alta en el efecto; baja en el costo por caso |
| **Andinismo y turismo** | No aplica | 4 muertos en 2025 (caídas y avalanchas, no por el clima); 231 000 a 273 568 visitas al año al Parque Nacional Huascarán | Rescate policial, Meteo-Huascarán (piloto) | Media |
| **Aluvión de Palcacocha** | Potencial, no anual | **28 916 personas expuestas** (INDECI, 2015); ~50 000 según otro mapa de peligro | Sifones, estudio de la ANA por S/ 2.1 M | Media (cifras de distintos años) |
| *Contexto: lluvias e inundaciones* | El Niño Costero 2017: **más de US$ 3 100 M** | — | — | Alta (SENAMHI citando al INDECI); **fuera del modelo, que no pronostica lluvia** |

### 1.1 Heladas y friaje: la pérdida recurrente más grande

**Escala del problema**
- **Es el desastre más frecuente.** Según la nota técnica del SENAMHI: "después de las heladas, las lluvias intensas
  y las inundaciones ocupan el segundo lugar como desastres naturales".
- **Población y área expuestas** (CIES/MEF, p. 4, citando al CENEPRED 2022 y al IPCC 2022): 7 millones de personas
  en riesgo alto o muy alto, repartidas en ~43 000 centros poblados de 18 departamentos, y 3.5 M ha agrícolas
  comprometidas.
- **Riesgo muy alto** (CENEPRED vía ComexPerú, prensa): 1 642 026 ha en 328 distritos.

**Cuánto daña cada helada** (CIES/MEF, sección 5, regresiones con ENAHO y ENDES; efecto de un día adicional bajo
0 °C):

| Indicador | Efecto | Página |
|---|---|---|
| Valor de la producción agrícola | **−0.3 % a −0.5 %** (robusto con variables instrumentales) | p. 55 |
| Horas trabajadas en la semana | **−1.7 %** | p. 46 |
| Tos en niños | +0.73 p.p. (+1.7 %) | p. 47 |
| IRA en niños | +0.36 p.p. (+1.89 %) | p. 47 |
| Fiebre en niños | +0.68 p.p. (+2.73 %) | p. 47 |
| Asistencia escolar | −0.2 p.p. | p. 52 |

- **Según el estudio, un día entre 0 y 3 °C suele dañar casi tanto como uno bajo cero.** El producto no debe avisar solo con el
  umbral de 0 °C. La tesis de La Molina sobre Áncash usa umbrales de temperatura mínima de **5.8 °C para la papa** y
  **7.6 °C para el maíz amiláceo**.
- **El estudio no encontró relación estadística entre las heladas y la muerte de ganado** en la ENAHO. Las muertes
  masivas de alpacas que reporta la prensa no se ven en la encuesta. No basar el argumento económico en el ganado.

**Pérdidas regionales** (prensa)
- **Ayacucho 2025:** más de mil hectáreas de cultivos perdidas. La Dirección Regional pedía más de S/ 2 M y tenía
  S/ 148 mil.
- **Puno:** 24 111 ha de papa perdidas, sumando lluvias, heladas e inundaciones.
- **Alpacas:** la mortalidad de crías suele ser de 5–10 % y puede subir a 20 % con heladas fuertes (Ascalpe, vía
  Gestión).
- **Áncash:** solo hay notas sueltas; **no se encontró un consolidado regional de heladas.**

**Gasto del Estado (cada año)**
- **MIDAGRI:** S/ 94 M en 2024 para heladas en 14 departamentos (ComexPerú).
- **Agro Rural:** más de S/ 89 M ejecutados en 2025, el 95.5 % de lo asignado (ProActivo).
- **Cobertizos:** 19 197 en 15 regiones por S/ 326 M entre 2019 y 2025, es decir, **≈ S/ 17 000 por cobertizo**
  (cálculo propio).
- **Fitotoldos (2026):** S/ 13.8 M por 3 290, **≈ S/ 4 200 cada uno** (cálculo propio).
- **SAC:** en la campaña 2024–2025 indemnizó S/ 10.9 M por 14 083 ha de 12 192 productores, por varios peligros a la
  vez (Congreso). Paga entre **S/ 800 y S/ 1 000 por hectárea**, hasta 10 ha por productor.

### 1.2 Incendios forestales: la mayor pérdida medida en un año

**A nivel nacional, 2024** (Defensoría, Informe 225, datos al 17-09-2024)
- **Personas:** 16 fallecidos, 140 heridos, 1 876 personas afectadas en sus medios de vida y 216 viviendas afectadas.
- **Superficie:** al menos 17 867 ha de cobertura vegetal y 27 118 ha de ecosistemas (bosques y pastizales). El
  Parque Nacional Huascarán aparece entre las áreas protegidas dañadas.
- **Agro:** 1 495.33 ha de cultivos perdidas y 1 264.85 dañadas; 334 cabezas de ganado perdidas y 4 347 afectadas.
- **Monto:** "pérdidas directas solo en tierras agrícolas y recursos forestales de US$ 57,9 millones". Ojo: la
  Defensoría toma esta cifra de la prensa (La República, El País e Infobae), no es un cálculo propio. Gestión la
  reporta como un mínimo de S/ 220 M.
- **Lo que no entra en el monto:** salud por el humo, turismo, combate del fuego, carbono y vidas.

**Prevención: el dato más fuerte para el pitch**
- El Congreso asignó al SERFOR **S/ 7 505 986** para reducir la vulnerabilidad.
- El propio sector lo **recortó a S/ 2 685 762** y ejecutó el 67.5 %, unos **S/ 1.8 M**.
- La Defensoría vincula ese recorte con la falta de información de los agricultores, que "continúan realizando
  prácticas de quema".
- **El 95 % de los incendios forestales tiene causa humana** (SERFOR, citado por la Defensoría).
- **Multa por causar daño con fuego:** de 10 a 5 000 UIT (de S/ 51 500 a S/ 21.75 M en 2024).

**Áncash** (COER, vía Andina y otros medios)

| Año | Incendios | Daños |
|---|---|---|
| 2024 | **396** | 4 fallecidos, 10 heridos, 52 damnificados, **8 590 ha de cobertura natural y 57 ha de cultivos destruidas** |
| 2025 | 180 | — |
| 2026 (al 20 de octubre) | **224** (+24.4 % frente a todo 2025) | 45 ha de cultivos perdidas y 26 afectadas; 10 viviendas afectadas; **17 850 m de tubería de riego destruidos** (al 30-sep) |

- Las cifras de cultivos **no coinciden entre medios** (45 ha, 4 280 ha, 32 685 ha); aquí se usa la más
  conservadora.
- **No se encontró ningún monto en soles** de las pérdidas en Áncash.
- **Turismo en riesgo:**
  - El Parque Nacional Huascarán recibe entre 231 000 y 273 568 visitas al año, según la fuente.
  - Solo en Semana Santa de 2024, 16 990 visitas dejaron más de S/ 200 000 en entradas.
  - El turista extranjero gasta en promedio **US$ 1 696** en Áncash, con 7 días de estadía (PromPerú, 2018).
  - Un incendio en temporada alta (julio–agosto) obliga a cerrar quebradas.

### 1.3 Salud por frío
- **Efectos:** ver la tabla de 1.1. Los efectos sobre la salud son reales pero **se superponen al costo de las
  heladas**; no conviene sumarlos como un problema aparte.
- **Costo por caso:** no se encontró una tarifa oficial del SIS ni del MINSA por neumonía infantil. Un estudio en
  adultos mayores hospitalizados por neumonía adquirida en la comunidad estimó **S/ 2 089 por caso** (US$ 629; año del
  estudio no verificado).
- **Valor estadístico de la vida (MEF):** **S/ 465 784** (US$ 138 008) con la tasa social de descuento oficial del
  8 %; S/ 691 723 al 6 % y S/ 1 149 079 al 4 % (tabla 12). Son soles de 2017 y es el valor que usa la inversión
  pública para valorar vidas salvadas.

### 1.4 Andinismo y turismo
- **Muertes:** 4 en 2025 en el Huascarán y el Artesonraju, sobre todo por caídas y avalanchas. Valoradas con el MEF
  serían ≈ S/ 1.9 M, pero **no son atribuibles a un pronóstico** de viento o temperatura.
- **El valor económico está en el turismo, no en el andinismo.** Lo que lo amenaza en julio–agosto son los incendios
  (punto 1.2), más que el viento en las cumbres.

### 1.5 Palcacocha
- **Personas expuestas:** el estudio del INDECI de 2015 cuenta 28 916 en el cono aluviónico (16 523 en Huaraz y
  12 393 en Independencia). Un mapa de peligro de las universidades de Zúrich y Texas, citado por Mongabay en 2019,
  eleva la cifra a ~50 000. En el peor escenario habría ~1 hora para evacuar.
- **Volumen:** el reporte de riesgo 2025 de la Mesa de Concertación habla de 17 M de m³, 34 veces más que en 1974.
  En 2026 hay 10 sifones operativos y el volumen está por debajo de 15 M de m³.
- **Es la mayor exposición por evento, pero el modelo no la pronostica**: el aluvión lo dispara una avalancha o un
  sismo. Ganancia económica del producto: **cero**.

---

## 2. Ranking por pérdida económica

| # | Problema | Por qué ocupa ese lugar | ¿El modelo ayuda? |
|---|---|---|---|
| 1 | **Heladas y friaje** (pérdida recurrente) | El desastre más frecuente; 7 M de personas expuestas; recorta producción, trabajo, salud y escuela; S/ 89–94 M al año solo del MIDAGRI, sin contar Vivienda, Salud ni Educación | **Sí** (T), con la advertencia de estacionalidad de la sección 4 |
| 2 | **Incendios forestales** (pérdida medida más grande en un año) | US$ 57.9 M en 2024, solo agro y bosque; 16 muertos; en Áncash crecen en 2026 | **Sí, el mejor encaje** (RH + T + viento) |
| 3 | Salud respiratoria por frío | Ya está dentro del costo de las heladas | Como capa del aviso de heladas |
| 4 | Turismo y andinismo | El ingreso está en riesgo sobre todo por incendios y cierres | Indirecto, vía el aviso de incendios |
| — | Palcacocha (potencial, no anual) | Mayor exposición por evento único | **No** |
| — | Lluvias e inundaciones | La pérdida más grande del país (El Niño 2017) | **No** (el modelo no pronostica lluvia) |

---

## 3. Cuánto cuestan y cuánto rinden las soluciones (evidencia)

| Solución | Costo (dato real) | Beneficio documentado | Fuente | Comentario |
|---|---|---|---|---|
| **Alerta temprana (en general)** | US$ 800 M en países en desarrollo | Evita US$ 3 000–16 000 M al año; **24 h de aviso reducen el daño en 30 %**; la OMM lo resume como una relación de 1:9 | Global Commission on Adaptation 2019, vía Scientific American y la OMM | Cifras globales; la OMM escribe "1:9", que se lee como 9 de beneficio por 1 de costo |
| **Servicios del SENAMHI** | — | Beneficio potencial de **US$ 957 M** (agro 234, salud 96, riesgo de desastres 627) | Nota técnica del SENAMHI, citando una nota conceptual del Banco Mundial de 2014 | No dice si es por año |
| **Aviso de heladas en Puno** (Climandes) | — | **"Frost warning would increase actual harvest by ~10%"** | SENAMHI y MeteoSwiss, EMS 2018 | Las barreras halladas fueron **acceso, aceptación, comprensión y precisión local**. La última es la que ataca un modelo a 3 km |
| Servicios climáticos en Cusco (café y maíz) | — | US$ 10 M para Cusco y más de US$ 100 M para el Perú en 10 años | MeteoSwiss, SEB Cusco 2016 (por resumen, no leído completo) | Otra región y otros cultivos |
| Prevención de incendios (tratamiento de combustibles, EE. UU.) | — | **US$ 3.75 evitados por cada dólar** | Estudio en *Science* (UC Davis) | Otra intervención (quemas prescritas y raleo); solo muestra que prevenir rinde más que apagar |
| SAC (seguro catastrófico) | Prima estatal; paga S/ 800–1 000 por ha | Cubre **≈ 4 %–20 %** del valor de una hectárea de papa (cálculo propio, sección 4) | MIDAGRI, Expreso | Compensa después; no evita la pérdida |
| Cobertizos | ≈ S/ 17 000 cada uno | Protegen al ganado (el CIES encontró uso real) | El Peruano; CIES/MEF | Infraestructura cara y sin mantenimiento según el CIES |
| Fitotoldos | ≈ S/ 4 200 cada uno | Protegen cultivos de huerto | El Peruano | Escala pequeña |
| Valoración del pronóstico de heladas en Áncash | — | No se pudo valorar: la campaña 2016/2017 tuvo muy pocos eventos (Niño Costero) | Tesis de La Molina (modelo costo-pérdida) | **Lección:** el valor de un aviso varía mucho entre años; hay que evaluarlo en varias campañas |

**Conclusión de esta sección:** las soluciones estatales actuales (cobertizos, fitotoldos, seguro) son **caras por
beneficiario y reactivas**. La alerta temprana es la que reporta mejor relación beneficio-costo en la literatura, y en
Perú el obstáculo para aprovecharla no es el pronóstico nacional sino **el acceso y la precisión local**.

---

## 4. Cuánto podría rendir nuestro producto (estimación propia, supuestos explícitos)

### 4.1 Cuánto cuesta operarlo
| Componente | Costo | Fuente / nota |
|---|---|---|
| Datos de entrada (GFS) | Open-Meteo: gratis para uso no comercial | Revisar la licencia antes de un uso comercial |
| Cómputo | Despreciable frente a correr un WRF | FiLMeR reporta un emulador unas 38 000 veces más rápido que el WRF; **no lo medimos para nuestro modelo** |
| WhatsApp (plantilla de utilidad, Perú) | **US$ 0.0345 por mensaje** desde el 1-oct-2026 | Tabla de SleekFlow; confirmar en la página de precios de Meta |
| SMS (Twilio, Perú) | ≈ **US$ 0.25 por mensaje** | Close, que reproduce la tarifa de Twilio; varía según el operador |
| SISMATE (cell broadcast) | Lo opera el MTC para alertas oficiales | No lo puede usar el equipo directamente; requiere convenio con el Estado |

- **Un destinatario, una alerta diaria durante 120 noches o días de temporada:**
  - Por WhatsApp: 120 × US$ 0.0345 = **US$ 4.14 ≈ S/ 16 por temporada**.
  - Por SMS: ≈ US$ 30 ≈ S/ 113.
- **No incluye:** desarrollo, mantenimiento, capacitación ni el costo de que el usuario actúe.

### 4.2 Heladas: ¿cuánto vale avisar en una hectárea de papa?
**Valor bruto de una hectárea**
- Con el rendimiento nacional de 2025 (20.6 t/ha, MIDAGRI) y un precio en chacra entre S/ 0.60/kg (el mínimo que
  MIDAGRI considera aceptable) y ~S/ 1.00/kg: **S/ 12 360 a S/ 20 600 por ha**.
- La papa nativa sin mejoras rinde 8–10 t/ha según pilotos en Áncash: **S/ 4 800 a S/ 10 000 por ha**.
- **El SAC paga S/ 800–1 000 por ha, es decir, entre ~4 % y ~20 % de ese valor.**

**Lo que vale el aviso**

| Escenario | Cuenta | Beneficio por ha |
|---|---|---|
| Pérdida por un día de helada (CIES) | 0.3 %–0.5 % del valor | **S/ 14 a S/ 103 por ha y por helada** |
| Techo del aviso perfecto (Climandes, Puno) | ~10 % del valor | **S/ 480 a S/ 2 060 por ha y por campaña** |

- **Punto de equilibrio:** los S/ 16 de WhatsApp por temporada se pagan si el aviso evita el daño de **entre 0.15 y
  1.1 heladas por hectárea**. Basta con que ayude a proteger una sola noche crítica.

**Advertencia de estacionalidad (importante)**
- El modelo se entrenó con febrero–junio y se evaluó en julio–agosto.
- Las heladas que más dañan cultivos caen **en la campaña (octubre–abril)**; las notas de diciembre de 2025 en Tarica,
  Cátac y Macashica lo confirman.
- **En esos meses el modelo no está validado.** En julio–agosto las heladas pegan más al ganado y a la salud que a los
  cultivos.

### 4.3 Incendios: ¿cuánto vale un aviso de quema en Áncash?
**Pérdida medible en Áncash en 2024 (cota inferior)**
- 4 vidas × S/ 465 784 (MEF) = **S/ 1.86 M**.
- 57 ha de cultivos × S/ 4 800–20 600 por ha = **S/ 0.27–1.17 M**, si fueran de papa.
- **Total: S/ 2.1 a S/ 3.0 M al año.**
- **No incluye** las 8 590 ha de cobertura natural, el daño al turismo, la salud por el humo, la tubería de riego ni
  el costo de combatir el fuego. La pérdida real es mayor.

**Costo de operar**
- 1 000 destinatarios (brigadistas comunales, tenientes gobernadores, juntas de regantes, agencias agrarias) con un
  aviso diario durante 120 días de temporada seca cuestan **US$ 4 140 ≈ S/ 15 700 al año**.

**Punto de equilibrio**
- El producto se paga si evita **entre 0.5 % y 0.75 % de la pérdida medible**.
- Equivale a evitar **1 de cada ~140–190 incendios**, suponiendo un daño promedio igual por incendio. Con 396 incendios
  en 2024, son **2 o 3 incendios evitados al año**.

### 4.4 Ranking de soluciones para nuestro producto (ganancia marginal)
| # | Producto | Pérdida que ataca | Encaje del modelo | Competencia / gasto existente | Ganancia marginal esperada |
|---|---|---|---|---|---|
| 1 | **Aviso de quema / riesgo de incendio por quebrada y hora** | US$ 57.9 M nacional; ≥ S/ 2–3 M medibles en Áncash | **Muy alto**: RH + T + viento; temporada seca = régimen evaluado | Prevención con S/ 1.8 M ejecutados en todo el país; no existe un aviso de quema en Perú | **La más alta**: brecha de ~80× entre pérdida y prevención, decisión controlable (95 % humana) y costo de operación mínimo |
| 2 | **Aviso de heladas por parcela y noche** | El pozo más grande (7 M de personas; −0.3 % a −0.5 % por helada) | Alto en T; **no validado en la campaña** | S/ 89–94 M al año solo del MIDAGRI (kits, cobertizos), más el seguro y avisos regionales del SENAMHI | Alta por hectárea (equilibrio con menos de 1 helada evitada), pero compite por atención con mucho gasto existente |
| 3 | Capa de salud (aviso a postas y colegios) | Incluida en las heladas | Medio (solo T) | Vacunación por temporada | Costo marginal ≈ 0 sobre el producto 2; beneficio difuso |
| 4 | Pronóstico por ruta para andinistas | Pocas muertes y no atribuibles al clima | Bajo (el viento es la variable más débil) | Meteoblue y mountain-forecast, gratis | Baja |
| — | Palcacocha | La mayor exposición | Nulo | Sifones, sistema de alerta, estudio de la ANA | **Cero; no prometer** |

**Idea a explorar (no verificada):** el SAC paga después de **verificar en campo** cada hectárea. Una temperatura
mínima a 3 km podría servir como **índice para priorizar o pre-verificar** las zonas con helada y bajar el costo de esa
verificación. Habría que confirmar cómo verifica hoy la aseguradora.

---

## 5. Frases para el pitch (con cifra y fuente)

1. "En 2024 los incendios forestales costaron al Perú **US$ 57.9 millones solo en tierras agrícolas y bosques**, y
   el presupuesto de prevención del SERFOR se recortó a **S/ 2.7 millones**." (Defensoría, Informe 225)
2. "El **95 % de los incendios los causa el ser humano**: la pregunta no es si habrá fuego, es **cuándo no se debe
   quemar**." (SERFOR, vía la Defensoría)
3. "Cada día bajo cero recorta **entre 0.3 % y 0.5 %** el valor de la producción agrícola, y los días entre 0 y 3 °C
   hacen casi el mismo daño." (CIES/MEF 2023)
4. "En Puno, un aviso de heladas aumentaría la cosecha real en **~10 %**. Lo que falta no es el pronóstico nacional,
   sino que llegue y que sea **preciso en cada lugar**." (SENAMHI y MeteoSwiss, Climandes)
5. "Avisar a 1 000 brigadistas por WhatsApp toda la temporada seca cuesta **~S/ 16 000**: se paga evitando **2 o 3
   incendios de los 396** que tuvo Áncash en 2024." (estimación propia, sección 4.3)

---

## 6. Límites y lo que no se pudo verificar

- **Heladas:** no existe una cifra nacional consolidada de pérdidas; el ranking se apoya en la frecuencia, la
  población expuesta, el gasto público y los efectos del CIES.
- **Incendios en Áncash:** no hay monto en soles, y las cifras de cultivos del COER cambian entre notas. Se usó la más
  baja.
- **Los US$ 57.9 M** la Defensoría los toma de la prensa; no es su cálculo propio.
- **El valor estadístico de la vida** del MEF está en soles de 2017 y no se encontró una actualización.
- **El ~10 % de Climandes** es una estimación previa para Puno (quinua y papa), no un resultado medido tras aplicar el
  aviso. Además, el mismo estudio advierte que los agricultores **desconfían** del pronóstico científico y lo entienden
  poco.
- **No verificados** (la página de la OMM devolvió 404):
  - US$ 2.7 M al año por +10 % de cosecha de quinua en Puno.
  - US$ 30–50 por hogar y por año como valor del aviso de heladas.
  - **No usarlos.**
- **Precios de WhatsApp y SMS:** vienen de terceros; confirmar con Meta y Twilio.
- **Errores del modelo:** se miden contra el WRF, no contra estaciones. El salto de 3.67 K (GFS interpolado) a ~0.8–0.95
  K (nuestro modelo) en T es lo que hace usable un umbral de helada, pero **falta validarlo contra observaciones**.
- **Las cuentas de la sección 4 suponen que el usuario actúa** con el aviso y no incluyen el costo de esa acción (en
  el modelo costo-pérdida, conviene actuar si la probabilidad de helada supera el costo de proteger dividido entre la
  pérdida evitada).

---

## Fuentes

**Documentos leídos en el texto completo**
- Defensoría del Pueblo, Informe Defensorial 225, incendios forestales 2024: https://www.defensoria.gob.pe/wp-content/uploads/2024/09/Informe-Defensorial-n.%C2%B0-225-Incendios-forestales.pdf
- CIES y MEF, *Los costos de la inacción: efectos de los friajes y las heladas* (Orihuela, Pérez y López, 2023): https://mef.gob.pe/contenidos/archivos-descarga/Efectos_Heladas_Friajes_Informe_final.pdf
- MEF, *Estimación del costo social por fallecimiento prematuro* (valor estadístico de la vida, 2017): https://www.mef.gob.pe/contenidos/inv_publica/docs/parametros_evaluacion_social/Valor_Estadistico_Vida.pdf
- SENAMHI, nota técnica sobre sistemas integrados de vigilancia y pronóstico con fines de alerta temprana: https://www.senamhi.gob.pe/load/file/01402SENA-13.pdf
- Climandes, EMS 2018 (presentación): https://presentations.copernicus.org/EMS2018/EMS2018-858_presentation.pdf
- Climandes, EMS 2018 (resumen): https://meetingorganizer.copernicus.org/EMS2018/EMS2018-858.pdf
- Climandes, boletín n.° 3 (2017): https://www.meteoschweiz.admin.ch/dam/jcr:72582a12-db1d-437c-a7cd-1c79aff40cc4/Climandes_Newsletter_No_3_July_2017.pdf

**Incendios**
- Gestión, pérdidas 2024: https://gestion.pe/economia/incendios-forestales-en-22-regiones-del-peru-en-cuanto-se-estiman-las-perdidas-indeci-midagri-agricultura-forestal-noticia/
- Andina, balance de Áncash 2024 frente a 2025: https://andina.pe/agencia/noticia-incendios-forestales-aumentan-ancash-las-ultimas-semanas-pero-cifra-es-menor-a-2024-1040632.aspx
- Andina, 224 incendios en 2026: https://andina.pe/agencia/noticia-ancash-supera-cifra-incendios-forestales-2025-y-alcanza-los-224-siniestros-este-ano-1096667.aspx
- La República, 224 incendios y el turismo: https://larepublica.pe/sociedad/2026/10/20/supero-todo-el-2025-y-van-224-siniestros-la-ola-de-incendios-forestales-que-amenaza-la-cordillera-blanca-el-huascaran-el-turismo-y-cultivos-en-ancash-873980
- Áncash Noticias, 165 incendios y tubería de riego: https://ancashnoticias.com/2026/09/30/ancash-registra-165-incendios-forestales-en-lo-que-va-del-2026
- UC Davis, prevención frente a supresión (US$ 3.75 por dólar): https://www.ucdavis.edu/climate/news/forest-fuel-treatments-reduce-wildfire-spread-prevent-28-billion-damage

**Heladas**
- ComexPerú, hectáreas en riesgo y S/ 94 M: https://www.comexperu.org.pe/articulo/mas-de-un-millon-de-hectareas-agricolas-en-riesgo-por-heladas
- ProActivo, ejecución del plan 2025: https://proactivo.com.pe/gobierno-ejecuto-plan-multisectorial-ante-heladas-y-friaje-2025-2027/
- El Peruano, S/ 326 M en cobertizos: https://www.elperuano.pe/noticia/295365-ejecutan-s-326-mllns-para-proteger-alpacas
- El Peruano, fitotoldos: https://elperuano.pe/noticia/298491-gobierno-invierte-s-138-millones-en-fitotoldos-para-proteger-cultivos-de-heladas-en-14-regiones
- Congreso, SAC 2024–2025: https://www.congreso.gob.pe/Docs/comisiones2024/Agraria/files/ca_sesion_07.03.2025_(1).pdf
- Agronline, indemnizaciones del SAC: https://www.agronline.pe/midagri-a-la-fecha-viene-indemnizando-por-mas-de-s-8-487-000-a-pequenos-productores-que-sufrieron-perdidas-debido-a-fenomenos-climaticos/
- Expreso, SAC hasta S/ 1 000/ha: https://www.expreso.com.pe/economia/seguro-agricola-catastrofico-cubre-hasta-s-1000-por-hectarea-ante-lluvias-y-heladas-informa-midagri-noticia/1331640/
- Jornada, Ayacucho 2025: https://jornada.com.pe/heladas-provocaron-la-perdida-de-mas-de-mil-hectareas-de-los-principales-cultivos/
- Diario Sin Fronteras, Puno (abril de 2025): https://diariosinfronteras.com.pe/2025/04/28/puno-15-de-perdidas-en-las-areas-agricolas/
- Diario Sin Fronteras, alpacas y cultivos en Puno: https://diariosinfronteras.com.pe/2025/04/25/puno-mortandad-de-alpacas-y-cultivos-perdidos/
- Gestión, mortalidad de crías de alpaca: https://gestion.pe/peru/crias-de-alpaca-no-resistirian-fuertes-heladas-y-tasa-de-mortalidad-aumentaria-las-razones-clima-bajas-temperaturas-en-la-sierra-ascalpe-midagri-noticia/
- Áncash Noticias, Tarica y Cátac: https://ancashnoticias.com/2025/12/11/ancash-heladas-continuan-y-afectan-cultivos-en-tarica-y-catac/
- Áncash Noticias, Macashica: https://ancashnoticias.com/2025/12/10/ancash-alcalde-de-macashica-pide-atencion-urgente-tras-perdida-de-100-hectareas-de-cultivos-por-heladas/
- Tesis de La Molina, pronóstico de heladas en Áncash (modelo costo-pérdida): https://repositorio.lamolina.edu.pe/items/23ad567d-e72d-4ece-8729-4b7ccbc13496
- Agraria, producción de papa 2025 (20.6 t/ha): https://agraria.pe/noticias/produccion-nacional-de-papa-alcanzo-las-6-9-millones-de-tone-41740
- Agraria, precio de la papa en chacra: https://agraria.pe/noticias/midagri-precio-de-la-papa-blanca-se-empieza-a-recuperar-38254
- Panamericana, papa nativa en Áncash (pilotos): https://panamericana.pe/nacionales/314138-ancash-comunidades-campesinas-logran-record-productividad-papa-nativa

**Salud, vida y turismo**
- Estudio de costo de la neumonía en adultos mayores (Redalyc): https://www.redalyc.org/pdf/379/37922126005.pdf
- PromPerú, perfil del turista extranjero que visita Áncash 2018: https://promperu.gob.pe/TurismoIn/archivos/CifrasPdf/PTE%202018%20-%20Visita%20Ancash_18082022132056.pdf
- Andina, Semana Santa en el Parque Nacional Huascarán: https://andina.pe/agencia/noticia-semana-santa-fue-un-exito-ancash-parque-nacional-huascaran-recibio-17000-turistas-980385.aspx
- RPP, el ministro y las 231 000 visitas: https://rpp.pe/peru/ancash/ministro-del-ambiente-resalta-que-el-parque-nacional-huascaran-impulsa-el-turismo-y-la-economia-local-de-ancash-noticia-1644369
- Wikipedia, Parque Nacional Huascarán (273 568 visitas en 2024): https://en.wikipedia.org/wiki/Huascar%C3%A1n_National_Park
- Infobae, muertes en 2025: https://www.infobae.com/peru/2025/06/28/muerte-en-el-huascaran-y-artesonraju-cuatro-montanistas-perdieron-la-vida-y-otra-quedo-grave-en-una-aventura-que-termino-en-tragedia/

**Palcacocha**
- SIGRID (CENEPRED), evaluación del riesgo por aluvión en Huaraz: https://sigrid.cenepred.gob.pe/sigridv3/storage/biblioteca/12502_informe-de-evaluacion-del-riesgo-por-aluvion-en-la-ciudad-de-huaraz-distritos-de-huaraz-e-independencia-provincia-de-huaraz-departamento-de-ancash.pdf
- Mongabay (2019), ~50 000 personas y ~1 hora para evacuar: https://es.mongabay.com/2019/03/peru-demoras-en-obras-de-prevencion-en-laguna-palcacocha-amenazan-huaraz/
- Mesa de Concertación, reporte de riesgo de desastres 2025: https://intranet.mesadeconcertacion.org.pe/storage/documentos/2026-01-21/2025-reporte-grd.pdf

**Alerta temprana y canales**
- Scientific American, Global Commission on Adaptation: https://www.scientificamerican.com/article/benefits-of-adaptation-measures-outweigh-the-costs-report-says/
- OMM, *Triple dividends of early warning systems*: https://wmo.int/media/magazine-article/triple-dividends-of-early-warning-systems-and-climate-services
- MeteoSwiss, beneficios socioeconómicos en Cusco (2016): https://www.meteoswiss.admin.ch/dam/jcr:2fc8af36-43b8-430e-b5ec-fdd93d612be0/SEB-Cusco-ingles-2016.pdf
- Meta, precios de WhatsApp Business: https://developers.facebook.com/docs/whatsapp/pricing
- SleekFlow, tabla de precios de WhatsApp por país: https://help.sleekflow.io/en_US/whatsapp/pricing
- Twilio, precios de SMS en Perú: https://www.twilio.com/en-us/sms/pricing/pe
- Close, reproducción de la tarifa de Twilio para Perú: https://close.com/telephony-pricing/peru
