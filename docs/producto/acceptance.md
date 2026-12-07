# docs/producto/acceptance.md · Nina Willay · casos de aceptación

**Equipo SynergIA · Hackathon IA PUCP 2026 · Fase 2 del flujo (plan → prototipo → acceptance → backend → construcción → despliegue)**
Creado: 6-dic-2026 · Fuente funcional: `docs/producto/plan.md` §4 y §8 · Escenarios de diseño: `.agents/skills/synergia-diseno-interfaces/references/criterios-aceptacion.md`

> Un caso se marca **Cumple** solo con evidencia citada (archivo, línea o comando). Si no se comprobó, queda **Pendiente**. Nada se marca como cumplido por intuición ni por revisión visual sola.

## Cómo leer las columnas

| Estado | Significado |
|---|---|
| **Cumple** | Comprobado con la evidencia indicada |
| **Parcial** | Una parte está en la maqueta; falta la parte que el caso exige |
| **Pendiente** | No se puede comprobar todavía: falta la función, la vista o la decisión |
| **No cumple** | Comprobado y falla; se indica el arreglo |

Alcance de la revisión: la maqueta elegida `output/diseno/v2/exploracion-ihc.html` (vista institucional) y el prototipo histórico `prototipo/`. La vista del usuario final («Mi zona») **no está diseñada**; sus casos quedan pendientes.

> **Rama `feat/angelo-prototipo` (7-dic):** las secciones 1 a 6 son la revisión de Sophia sobre su maqueta (6-dic) y se conservan como antecedente. La revisión del front de esta rama (`prototipo/` servido por `app/api.py`, con «Mi zona» ya construida) está en la **sección 7**.

---

## 1. Casos críticos del plan (`docs/producto/plan.md` §8)

| ID | Caso | Criterio observable | Estado | Evidencia y pendiente |
|---|---|---|---|---|
| A1 | Nivel calculado por el modelo | Con el GFS de una fecha de julio de 2024, el nivel de Marcará sale del modelo y no de un texto fijo | **Parcial** | El producto ya lo cumple: `python app/producto.py --fecha 2024-07-15` descarga el GFS, corre `app/nucleo.py` y escribe `app/salidas/aviso_2024-07-15.json`; prueba `test_A1` y `experiments/logs/producto_2024-07-15.txt`. Falta que la interfaz lea esa salida (hoy lee `prototipo/datos/semaforo.json`) |
| A2 | Sin aviso a distritos sin peligro | Si mañana un distrito no tiene peligro, el sistema no prepara ni envía mensaje a ese distrito | **Parcial** | El cálculo cumple: `test_A2` (sin horas de señal → texto de bajo nivel). Falta el envío: no hay canal aún (fase 4) |
| A3 | Nunca «puedes quemar» | Ningún texto de la interfaz ni del mensaje permite quemar | **Cumple** (6-dic; `test_A3` lo revisa en `app/`, `output/diseno/v2` y `prototipo/`) | `grep -rn -i "puedes quemar"` sobre `output/diseno/v2`, `prototipo` y `docs/producto/plan.md`: solo aparece en `prototipo/index.html:27` como nota de que el texto **no** lo dice. Repetir en cada build |
| A4 | «Mi zona» legible en 375 px sin zoom | Un agricultor entiende la consulta en un teléfono de 375 px, con botones de 48 px y texto de 16 px | **Pendiente** | En `exploracion-ihc.html` el acceso «Mi zona» está `disabled`. Ver caso Q4 para la medida actual |
| A5 | Aprobar y enviar deja registro | Tras «Aprobar», el historial guarda fecha, distritos y texto, y se marca como simulado | **Parcial** | `exploracion-ihc.html`: el diálogo dice «Esta operación solo registra una simulación local» y hay «Guardadas». Falta verificar en `assets/interfaz.js` que el historial guarde fecha, distritos y texto y que diga «no enviado» |
| A6 | Aviso de fuera de temporada | En diciembre aparece «fuera de temporada» (el modelo se entrenó con feb–jun) | **Parcial** | El producto lo marca (`fuera_de_temporada` en el JSON; `test_A6`). Falta mostrarlo en la interfaz: no aparece en `exploracion-ihc.html` |
| A7 | Mismos pesos que Kaggle | El producto carga los pesos de la submission seleccionada, sin cambios | **Parcial** | Puerta de equivalencia **pasa**: `python app/nucleo.py --verificar` reproduce `test_P` de `f_t3c_s0..4.npz` con diferencia máxima 1.3·10⁻⁴ (`experiments/logs/nucleo_verificar.txt`; `test_A7`). Falta: el producto usa el miembro t3c, no el ensamble #24 completo (decisión D3 en `docs/producto/plan.md` §9); `models/README.md` sigue describiendo la #3 |

## 2. Casos del escenario de diseño (`criterios-aceptacion.md`)

| ID | Escenario | Resultado exigible | Estado | Evidencia y pendiente |
|---|---|---|---|---|
| E1 | Primera consulta rural | Reconoce zona, fecha válida, fuente, nivel y siguiente acción sin entender FFWI ni U/V | **Pendiente** | Vista rural no diseñada |
| E2 | Datos históricos | Etiqueta persistente de 2024; sin «mañana», «en vivo» ni hora de actualización ficticia | **Parcial** | `exploracion-ihc.html`: «Archivo 2024» en las migas y «Archivo histórico de 2024» en el pie. Revisar que la vista rural también lo muestre |
| E3 | Falta una lectura | Muestra la ausencia; no rellena con cero, interpolación ni hora inventada | **Pendiente** | Verificar con datos con huecos (los datos de 2024 tienen lecturas cada 3 h) |
| E4 | Señal baja | No promete ausencia de peligro ni autoriza quemar | **Pendiente** | Depende del texto del nivel bajo (ver decisión D1) |
| E5 | Fuera del dominio | Explica la cobertura (Arequipa no está), conserva la selección anterior y ofrece alternativa | **Pendiente** | No probado |
| E6 | Ubicación denegada | La consulta manual sigue disponible. Una maqueta no pide permisos reales | **Pendiente** | La maqueta no usa geolocalización |
| E7 | Consulta municipal | Zonas comparables y estado de datos legible; el acierto histórico no se rotula como confianza predictiva | **Parcial** | `exploracion-ihc.html` separa «Evidencia» y las leyendas; falta revisar la etiqueta de confianza en la tabla de distritos |
| E8 | Revisar y aprobar | Se ven zonas, fecha, texto y canal; se puede volver a editar sin perder datos | **Parcial** | Existe «Volver a editar» en el diálogo. Falta probar que el borrador se conserva |
| E9 | Envío simulado | Se indica que no se envió; el historial simulado se separa de la evidencia real | **Parcial** | Ver A5 |
| E10 | Canal fallido o duplicado | Estado reconocible y reintento sin dos mensajes | **Pendiente** | Canal no implementado (plan §4 F4) |
| E11 | Evidencia del modelo | GFS y modelo comparten muestra, hora y escala; WRF aparece como referencia, con versión y límites | **Parcial** | `exploracion-ihc.html`: cortina GFS/modelo y atribución del relieve. Falta la nota de versión y límites junto a la comparación |
| E12 | Lectura de intervalos | Una serie de 3 h se presenta como lecturas disponibles, no como certeza hora a hora | **Parcial** | El texto del aviso nombra la lectura («Señal elevada en la lectura de 16 h»; `test_E12`). Falta revisar los textos de la vista rural |
| E13 | Idioma y audio | Texto, quechua y audio sin validar figuran como pendientes; no hay traducciones con apariencia oficial | **Pendiente** | Quechua sin validar (`docs/producto/plan.md` §9.2). La vista rural no tiene audio todavía |
| E14 | Sin conexión o datos vencidos | La última consulta se identifica como tal; la caché no se confunde con una actualización reciente | **Pendiente** | No hay caché en la maqueta |
| E15 | Dispositivo estrecho | Sin solapamientos; controles táctiles y foco utilizables a 390 px | **Pendiente** | Medir con captura a 390 px (ver Q4) |
| E16 | Refactorización posterior | Se conservan cálculo, unidades, selección, accesibilidad y estados acordados | **Pendiente** | Aplica cuando se pase de maqueta a código |

## 3. Calidad visual (contra el «AI slop»)

Criterios del catálogo de Impeccable (`~/.claude/skills/impeccable/reference/craft-floor.md`) aplicados a las piezas de la maqueta. Solo se marca lo verificado.

| ID | Criterio | Estado | Evidencia y arreglo |
|---|---|---|---|
| Q1 | Ninguna barra lateral de color en un bloque redondeado | **No cumple** | `output/diseno/v2/assets/interfaz.css`: `.notice { border-left: 3px solid #d79b36 }`. Arreglo: borde completo o fondo tintado con icono o palabra |
| Q2 | Métricas sin plantilla «número grande + etiqueta» | **Parcial** | `.facts` / `.fact strong` (21 px) y `.evidence-row strong` (25 px, color de marca). Arreglo: la cifra va en una tabla con su unidad y su fuente, no como tarjeta de héroe |
| Q3 | Niveles con palabra, icono y color | **Parcial** | `interfaz.js:11` usa `○ ■ ◆` como marcas de nivel. Cumple el requisito de no depender del color, pero son caracteres de texto y no un sistema de iconos. Arreglo: SVG con un solo trazo |
| Q4 | Objetivos táctiles ≥ 48 px y texto ≥ 16 px en la vista rural | **No cumple** (maqueta actual) | `interfaz.css`: `button{min-height:44px}` y textos de 11–14 px en la mayoría de los componentes. Aplica a la vista rural, que aún no existe; la vista institucional puede quedar a 44 px |
| Q5 | Sombras con una sola forma de elevación | **Parcial** | Se usan borde y sombra a la vez en `.map-tools`, `.legend`, `dialog`. Arreglo: elegir borde o sombra para cada nivel |
| Q6 | Contraste ≥ 4.5:1 en texto | **Pendiente** | No medido. Medir `.subtle` (#626a79 sobre blanco) y `.map-attribution` (11 px) |
| Q7 | Estados completos (hover, deshabilitado, error, vacío) | **Parcial** | Hover y deshabilitado presentes. Falta estado vacío (sin zona, sin lecturas) y error de carga |
| Q8 | Copy que nombra la acción | **Parcial** | «Guardar consulta», «Aprobar simulación», «Volver a editar» cumplen. Revisar «Explorar el territorio antes de preparar un aviso» con los usuarios |
| Q9 | Elementos del navegador con el tema | **Pendiente** | No hay `::selection` ni `caret-color` ni barra de desplazamiento propia |
| Q10 | Movimiento con una sola intención | **Cumple** | `interfaz.css` no tiene animaciones y anula las transiciones con `prefers-reduced-motion` |

---

## 4. Decisiones abiertas (no las decide Claude)

| ID | Decisión | Opciones | Dónde se bloquea |
|---|---|---|---|
| D1 | Texto del nivel bajo | Mantener «SIN PELIGRO» (`docs/producto/plan.md` §4 F1) o usar «Sin señal elevada en estas lecturas» (`contexto-proyecto.md`) | E4, A4, vista rural |
| D2 | Umbral del aviso | Subir el umbral, avisar solo con rojo o con ámbar en ≥ 2 lecturas, o calibrar con incendios reportados (`docs/producto/plan.md` §7b) | A2, A6 |
| D3 | Pesos del producto | Mezcla #24 completa o un miembro más liviano, según la latencia en CPU | A7 |
| D4 | Vista del usuario final | Diseñarla antes de la fase 3 o después de la validación de la fase 2 | A4, E1–E3 |
| D5 | Nombre de la oficina municipal | Confirmar el cargo y la oficina en Carhuaz [POR VERIFICAR] | Texto de la municipalidad |

## 5. Cómo se prueba

- **Automático:** `grep` de frases prohibidas (A3), búsqueda de `border-left` en bloques redondeados (Q1), y comprobación de que el JSON de `prototipo/datos/` se lee sin error.
- **Captura:** 1440 px y 390 px de cada vista, para E15 y Q4. Guardar en `experiments/figs/` o en `output/diseno/v2/`, con la fecha.
- **Recorrido manual:** E1, E5, E6 y A5 en la vista que corresponda, sin explicar la respuesta al evaluador.
- **Personas:** E1 y E12 requieren usuarios reales. Una prueba técnica no reemplaza esa validación (`criterios-aceptacion.md`).
- **Fase 3:** A1 y A7 se prueban con una corrida de punta a punta que reproduzca `experiments/logs/p2_zonas_piloto.txt`.

## 6. Resumen

| Grupo | Total | Cumple | Parcial | No cumple | Pendiente |
|---|---|---|---|---|---|
| Plan (A1–A7) | 7 | 1 | 5 | 0 | 1 |
| Escenarios (E1–E16) | 16 | 0 | 6 | 0 | 10 |
| Calidad visual (Q1–Q10) | 10 | 1 | 5 | 2 | 2 |

Los números salen de las tablas anteriores. Se actualizan cada vez que cambia una evidencia.

Pruebas automatizadas: `python -m pytest tests/ -v` (8 pasan; la puerta de equivalencia del núcleo tarda ~30 s).

---

## 7. Revisión del front de `feat/angelo-prototipo` (7-dic-2026)

**Qué se revisa:** `prototipo/` (Ficha, Mi zona, Parte del día, Mapa vivo) servido por `app/api.py`. Cuando la API responde, el front lee `GET /api/aviso` (salida de `app/producto.py` con el núcleo t3c) y aprueba con `POST /api/avisos` (SQLite). Si se abre con doble clic o con un servidor estático, cae al archivo de 2024 (`prototipo/datos/semaforo.json`) y lo dice en pantalla.

**Cómo se probó:** pruebas automáticas de Sophia (`tests/test_aceptacion.py`), `curl` contra la API local, y recorridos en el navegador a 1440, 390 y 375 px con mediciones por script (desborde, tamaño de letra, alto de los botones). Las capturas no se guardaron; las mediciones se describen en cada fila.

### 7.1 Casos críticos del plan

| ID | Estado | Evidencia y pendiente |
|---|---|---|
| A1 | **Cumple** | `python app/producto.py --fecha 2024-07-29` y `--fecha 2024-07-15` (`experiments/logs/producto_2024-07-29.txt`, `producto_2024-07-15.txt`). Con la API, Mi zona y Parte del día muestran esas fechas con la etiqueta «Modelo» y la fuente «Salida del modelo (app/producto.py)» (`prototipo/comun.js`, `cargarAvisos` y `origen`). Para el 29-jul, el modelo da las mismas lecturas con señal que el archivo (Marcará y Carhuaz 13 y 16 h; Yungay 16 h). `test_A1` pasa (`experiments/logs/pytest_aceptacion_rapidas.txt`) |
| A2 | **Parcial** | Front: solo se pueden marcar los distritos con señal (`prototipo/municipalidad.html:181`). Servidor: rechaza un distrito fuera del aviso con 422 (`experiments/logs/api_reglas_servidor.txt`). **No se pudo probar un distrito sin señal:** en los tres avisos generados (15-jul, 29-jul, 7-dic) los tres distritos tienen señal, y `test_A2_el_servidor_no_avisa_distritos_sin_senal` se salta por eso. Es el riesgo D2 (umbrales) |
| A3 | **Cumple** | `test_A3_ningun_texto_dice_puedes_quemar` y `test_A3_el_servidor_rechaza_texto_que_permite_quemar` pasan; `curl` con «puedes quemar» → 422 (`api_reglas_servidor.txt`). El front bloquea «Revisar y aprobar» con la misma regla. La única aparición en `prototipo/` es la frase que dice que **no** lo dice (`prototipo/index.html:94`) |
| A4 | **Parcial** | Medición a 375 px en Mi zona (29-jul, Marcará): ancho de página 375 (sin desborde), **0 textos bajo 16 px** y **0 objetivos táctiles bajo 48 px**. Falta la parte humana: que un agricultor lo entienda sin ayuda |
| A5 | **Cumple** | Tras aprobar, el historial «Historial de aprobaciones simuladas» guarda fecha de registro, día del aviso, distritos, estado «Aprobado · simulado» y texto, en el servidor (`app/salidas/nina.sqlite`, vía `GET /api/historial`) o en el navegador si no hay API. `test_E9` pasa. El sello dice «APROBADO · SIMULADO · NO ENVIADO» |
| A6 | **Cumple** | Con el aviso en vivo del 7-dic-2026 (`experiments/logs/producto_vivo_2026-12-07.txt`, `fuera_de_temporada: true`), Mi zona, Parte del día y la Ficha muestran «Fuera de temporada…» (`prototipo/comun.js`, `avisosDeEstado`). `test_A6` pasa |
| A7 | **Parcial** | En la máquina de Sophia la puerta pasa: diferencia máxima 1.3·10⁻⁴ en las 5 semillas, normal y congelado (`experiments/logs/nucleo_verificar.txt`, `nucleo_verificar_congelado.txt`). En esta máquina **no se puede correr**: faltan las referencias `experiments/oof/f_t3c_s0..4.npz` (no están en git ni en `experiments.zip`; `experiments/logs/pytest_aceptacion_lentas.txt`, `FileNotFoundError`). Comparación local congelado frente a data, en GPU: diferencia máxima 7.8·10⁻³ en RH, sobre la tolerancia de 10⁻³ (`experiments/logs/nucleo_congelado_vs_data.txt`) [POR VERIFICAR en CPU]. Sigue abierta D3 (t3c frente al ensamble #24) |

### 7.2 Escenarios de diseño

| ID | Estado | Evidencia y pendiente |
|---|---|---|
| E1 | **Parcial** | Mi zona muestra zona, fecha («Aviso para el lunes 29 de julio de 2024»), fuente («Modelo» o «Archivo 2024»), nivel («TARDE PELIGROSA» / «SIN SEÑAL ELEVADA») y acción («Evita hacer fuego en las horas marcadas» + alternativa) sin FFWI ni U/V. Falta la prueba con personas |
| E2 | **Cumple** | Etiqueta persistente de origen en cada vista (`origen-dato`, `procedencia`). Sin «mañana» relativo: `grep -n "mañana" prototipo/agricultor.html` no da resultados; la palabra solo sale como parte del día (7 y 10 h) en los pines (`prototipo/comun.js:170`) |
| E3 | **Cumple** | La lectura que falta se marca «—» y no se rellena (`prototipo/comun.js:102`, `falta: true`). Comprobado con el 4-ago-2024 (falta la lectura de 19 h) |
| E4 | **Cumple** (con D1 en su valor predeterminado) | Nivel bajo: «SIN SEÑAL ELEVADA» + «No significa que no haya peligro» (`prototipo/agricultor.html:170`). Leyendas del mapa: «sin señal elevada» |
| E5 | **Cumple** | Búsqueda sin resultado: explica la cobertura (Marcará, Carhuaz y Yungay; Arequipa no) y conserva la zona anterior con «Volver al aviso de …» (`prototipo/agricultor.html:83`, `:96`, `:105`) |
| E6 | **Parcial** | La ubicación es opcional y la lista manual siempre está; si el navegador no tiene geolocalización, lo dice (`prototipo/agricultor.html:116`). No se probó un permiso denegado real |
| E7 | **Cumple** | Columna «Acierto histórico» (jun 2024 contra el WRF) con la nota «no es la probabilidad de que este aviso acierte» (`prototipo/municipalidad.html:43`). La palabra «confianza» ya no se usa en el front |
| E8 | **Cumple** | Diálogo de revisión con Día, Distritos, Canal, Datos y Texto; «Volver a editar» conserva el borrador por fecha y ofrece «Usar el texto propuesto» |
| E9 | **Cumple** | Ver A5: «Aprobado · simulado», «Ninguna fila prueba un envío ni una recepción» |
| E10 | **Parcial** | Duplicado: «Este aviso ya se registró (…). No se duplica.» (`prototipo/municipalidad.html:203`). Fallo: con un servidor que rechaza el `POST`, aparece «No se registró…», el texto se conserva, el botón pasa a «Reintentar» y no se guarda ninguna fila (probado el 7-dic en el puerto 8766). Falta el canal real (SMS, WhatsApp) |
| E11 | **Cumple** | Mapa vivo: mismo día, hora y escala; el pie da la versión (miembro t3c, 5 semillas, del ensamble #24) y los límites (FFWI 20/40 sin calibrar; julio y agosto sin WRF) |
| E12 | **Cumple** | El front habla de lecturas: «Señal elevada en la lectura de 16 h» / «en las lecturas de 13 y 16 h», con concordancia (`NW.lecturasDe`). `test_E12` pasa |
| E13 | **Parcial** | Quechua y audio en quechua figuran como pendientes de validación (`prototipo/agricultor.html:46`, `:239`). «Escuchar» usa la voz del navegador en español. Falta validar con hablantes de Áncash |
| E14 | **Cumple** | La última respuesta de la API se guarda en el navegador (`nina-willay-api-cache`). Con la API cortada, la vista dice «Sin conexión con el servidor. Se muestra la última consulta guardada en este navegador (fecha y hora). No es una actualización reciente.» (probado el 7-dic con un servidor de prueba que devolvía 502) |
| E15 | **Parcial** | A 390 px, las cuatro vistas sin desborde horizontal (antes desbordaban el historial de Parte del día y la tabla del paper en Mapa vivo; arreglado). Foco visible global (`prototipo/base.css:33`). No se recorrió todo con teclado |
| E16 | **Parcial** | Al pasar del archivo a la API se conservaron cálculo, unidades y estados (mismas lecturas con señal el 29-jul). Falta repetir la revisión cuando cambien los umbrales (D2) |

### 7.3 Calidad visual

| ID | Estado | Evidencia y pendiente |
|---|---|---|
| Q1 | **Cumple** | `grep border-left prototipo/*.css`: solo filetes de 1 px entre columnas y el divisor de la cortina; ningún bloque redondeado con barra lateral. `.nota-paper` usa borde completo |
| Q2 | **Parcial** | Las cifras del paper van en tablas con unidad y fuente (`prototipo/perfil.js`, `#pp-cifras` en `mapa.html`). En Mi zona, «¿Por qué?» mantiene cifras grandes (humedad, viento) por legibilidad rural |
| Q3 | **Cumple** | Cada nivel lleva palabra («Rojo», «Ámbar», «Sin»), una marca dibujada (`marca()`, medidor de dos segmentos) y color |
| Q4 | **Cumple** | Ver A4: Mi zona a 375 px sin textos bajo 16 px ni objetivos bajo 48 px. Parte del día (vista institucional) usa filas de 44 px, como permite el criterio |
| Q5 | **Parcial** | `.figura` combina borde y sombra (`prototipo/estilo.css:27`) |
| Q6 | **Cumple** | Contraste WCAG calculado de las tintas: tinta 15.4:1, tinta-2 8.0:1, tinta-3 5.1:1 sobre el fondo; blanco sobre rojo 4.7:1; texto sobre ámbar 7.1:1 |
| Q7 | **Cumple** | Estados vacío («Todavía no hay aprobaciones registradas», «Sin lecturas»), error (sin conexión, envío rechazado), deshabilitado con motivo escrito |
| Q8 | **Cumple** | «Revisar y aprobar», «Aprobar (simulado)», «Volver a editar», «Reintentar», «Usar el texto propuesto», «Descargar CSV» |
| Q9 | **Cumple** | `::selection`, `caret-color` y `scrollbar-color` con el tema (`prototipo/base.css:29`, `:31`, `:105`) |
| Q10 | **Cumple** | Transiciones cortas; `prefers-reduced-motion` las anula en todas las vistas (`prototipo/base.css`, al final). «Reproducir el día» solo corre si se pulsa |

### 7.4 Resumen de la sección 7

| Grupo | Total | Cumple | Parcial | No cumple | Pendiente |
|---|---|---|---|---|---|
| Plan (A1–A7) | 7 | 4 | 3 | 0 | 0 |
| Escenarios (E1–E16) | 16 | 9 | 7 | 0 | 0 |
| Calidad visual (Q1–Q10) | 10 | 8 | 2 | 0 | 0 |

Pruebas automáticas en esta rama (7-dic): `python -m pytest tests/ -m "not lenta" -v` → 9 pasan, 1 se salta (A2 en el servidor, porque no hay día sin señal). `-m lenta` → la forma del núcleo pasa; A7 falla en esta máquina porque faltan las referencias OOF (ver A7). Las pruebas escriben en una base temporal y no tocan `app/salidas/nina.sqlite`.

Lo que no cierra el front y depende del equipo: **D1** (texto del nivel bajo; se usa «Sin señal elevada en estas lecturas»), **D2** (umbrales: todos los días de julio y agosto tienen señal en al menos un distrito), **D3** (t3c o el ensamble #24) y la validación con personas (E1, A4, E13).
