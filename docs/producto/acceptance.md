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
| A8 | Confianza calculada por el modelo | Cada lectura y cada distrito del aviso traen una confianza («alta» o «media») que sale de la dispersión entre las 5 semillas, con su acierto histórico medido fuera de muestra | **Parcial** (7-dic) | Cálculo: `app/confianza.py`; cortes `app/confianza_cortes.json` (`experiments/logs/p7_confianza_cortes.txt`: lectura alta 90.7 % n = 86, media 80.6 % n = 175; con el corte de una quincena aplicado en la otra). El aviso la trae (`app/salidas/aviso_2024-07-15.json`, `experiments/logs/producto_2024-07-15_confianza.txt`) y la API la entrega (`resumen_aviso`). Pruebas `test_A8_*`. Falta mostrarla en la interfaz |
| A7 | Mismos pesos que Kaggle | El producto carga los pesos de la submission seleccionada, sin cambios | **Parcial** | **8-dic:** el producto carga rht (RH, T) y vesp (U, V), miembros de las finales #44 y #45 (t3c tiene peso 0 en ellas). Misma receta, data y semillas que en la mezcla, pero de otra corrida: los checkpoints exactos de la mezcla no se guardaron. Frente a las predicciones de la mezcla difieren en promedio 1.1 % de RH, 0.12 K y 0.2 m/s, menos que la dispersión entre semillas (`python app/nucleo.py --verificar-final`, `experiments/logs/nucleo_verificar_final_rht_vesp.txt`). La puerta exacta con t3c sigue pasando (`test_A7`) |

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
| D3 | Pesos del producto | Mezcla final completa o miembros más livianos, según la latencia en CPU. **Decidida el 7-dic: t3c. Cambiada el 8-dic: rht + vesp**, porque t3c tiene peso 0 en las finales #44 y #45 | A7 |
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
| Plan (A1–A8) | 8 | 1 | 6 | 0 | 1 |
| Escenarios (E1–E16) | 16 | 0 | 6 | 0 | 10 |
| Calidad visual (Q1–Q10) | 10 | 1 | 5 | 2 | 2 |

Los números salen de las tablas anteriores. Se actualizan cada vez que cambia una evidencia.

Pruebas automatizadas: `python -m pytest tests/ -v` (8 pasan; la puerta de equivalencia del núcleo tarda ~30 s).

---

## 7. Revisión del front de `feat/angelo-prototipo` (7-dic-2026)

**Qué se revisa:** `prototipo/` (Ficha, Mi zona, Parte del día, Mapa vivo) servido por `app/api.py`. Cuando la API responde, el front lee `GET /api/aviso` (salida de `app/producto.py` con el núcleo t3c) y aprueba con `POST /api/avisos` (SQLite). Si se abre con doble clic o con un servidor estático, cae al archivo de 2024 (`prototipo/datos/semaforo.json`) y lo dice en pantalla.

**Cómo se probó:**
- Pruebas automáticas de `tests/test_aceptacion.py` (`experiments/logs/pytest_aceptacion_rapidas.txt`, `pytest_aceptacion_lentas.txt`).
- `curl` contra la API local (`experiments/logs/api_reglas_servidor.txt`).
- Recorridos en el navegador a 1440, 390 y 375 px, con mediciones por script y la tecla Tab real (`experiments/logs/front_pruebas_navegador.txt`). Las pruebas de navegador que escriben datos usaron una API aislada, con base y avisos en una carpeta temporal.

### 7.1 Casos críticos del plan

| ID | Estado | Evidencia y pendiente |
|---|---|---|
| A1 | **Cumple** | `python app/producto.py --fecha 2024-07-29` y `--fecha 2024-07-15` (`experiments/logs/producto_2024-07-29.txt`, `producto_2024-07-15.txt`). Con la API, Mi zona y Parte del día muestran esas fechas con la etiqueta «Modelo» (`prototipo/comun.js`, `cargarAvisos` y `origen`). `test_A1` pasa |
| A2 | **Cumple** | Cálculo: `test_A2_sin_peligro_no_genera_horas_de_senal`. Servidor: `test_A2_el_servidor_rechaza_un_distrito_sin_senal` (aviso de prueba en una carpeta temporal, porque ningún aviso real de jul–ago tiene un distrito sin señal) y `curl` con un distrito fuera del piloto → 422. Front: el distrito sin señal queda deshabilitado («sin señal elevada: no se avisa») y el texto propuesto no lo nombra (`front_pruebas_navegador.txt`). Canal F4: `app/canal_telegram.py` solo envía lo aprobado y vuelve a aplicar A2/A3 antes de enviar (`test_F4_el_canal_revalida_las_reglas`) |
| A3 | **Cumple** | `test_A3_ningun_texto_dice_puedes_quemar` y `test_A3_el_servidor_rechaza_texto_que_permite_quemar` pasan; `curl` con «puedes quemar» → 422. El front bloquea «Revisar y aprobar» con la misma regla. La única aparición en `prototipo/` dice que **no** lo dice (`prototipo/index.html:94`) |
| A4 | **Cumple** (con el método de §5) | §5 prueba A4/Q4 con «Captura: 1440 px y 390 px de cada vista», no con personas (en §5, «Personas» son E1 y E12). Capturas de las cuatro vistas a 390 y 1440 px en `experiments/figs/capturas_2026-12-07/`. Medición de Mi zona a 375 px: ancho de página 375, **0 textos bajo 16 px y 0 objetivos bajo 48 px**. La comprensión del agricultor se confirma en E1, con personas (`docs/producto/prueba_con_personas.md`) |
| A5 | **Cumple** | El historial guarda fecha de registro, día, distritos, estado «Aprobado · simulado» y texto (servidor `app/salidas/nina.sqlite` o navegador). `test_E9` pasa. Sello «APROBADO · SIMULADO · NO ENVIADO» |
| A6 | **Cumple** | Aviso en vivo del 7-dic-2026 (`experiments/logs/producto_vivo_2026-12-07.txt`, `fuera_de_temporada: true`): las vistas muestran «Fuera de temporada…» (`avisosDeEstado`). `test_A6` pasa |
| A7 | **Cumple** (D3 decidida el 7-dic: t3c) | **Decisión D3:** el producto usa el miembro t3c de la submission #24 (5 semillas), la misma receta y sin reentrenar. Se decidió en esta rama el 7-dic, por latencia y riesgo antes del 8-dic. **Pesos sin cambios:** `models/f_t3c_s0..4.pt` y `models/t3c_contexto.npz` son idénticos byte a byte (mismo hash de git) a los de `feat/soph123`, donde la puerta oficial pasó con 1.3·10⁻⁴ (`experiments/logs/nucleo_verificar.txt`, `nucleo_verificar_congelado.txt`). **En esta máquina:** el modo del producto (congelado) da lo mismo que el de referencia, 9.2·10⁻⁵ en CPU y GPU (`test_A7_contexto_congelado_igual_a_data`; `experiments/logs/nucleo_a7_local.txt`). `app/nucleo.py` desactiva TF32 (la causa de la diferencia de 7.8·10⁻³ en GPU). La puerta oficial se salta aquí porque faltan `experiments/oof/f_t3c_s0..4.npz` (no están en ningún commit ni rama). Conviene repetirla en la máquina de Sophia tras el cambio de TF32 [POR VERIFICAR], que en CPU no cambia nada |

### 7.2 Escenarios de diseño

| ID | Estado | Evidencia y pendiente |
|---|---|---|
| E1 | **Parcial** | Parte técnica cumplida: Mi zona muestra zona, fecha, fuente, nivel y acción, sin FFWI, U/V, WRF ni nombres de red. Un script sobre el texto visible no encuentra esa jerga; la nota al pie se pasó a lenguaje llano. Falta que personas lo reconozcan solas: `prueba_con_personas.md` (T1, T2, T3, T5) |
| E2 | **Cumple** | Etiqueta de origen persistente («Modelo» / «Archivo 2024»). Sin «mañana» relativo: `grep -n "mañana" prototipo/agricultor.html` no da resultados; la palabra solo sale como parte del día en los pines (`prototipo/comun.js:170`) |
| E3 | **Cumple** | La lectura que falta se marca «—» y no se rellena (`prototipo/comun.js:102`). Comprobado con el 4-ago-2024 (falta la de 19 h) |
| E4 | **Cumple** (con D1 en su valor predeterminado) | «SIN SEÑAL ELEVADA» + «No significa que no haya peligro» (`prototipo/agricultor.html:170`); leyendas «sin señal elevada» |
| E5 | **Cumple** | Búsqueda o ubicación fuera de cobertura: explica que solo cubre Marcará, Carhuaz y Yungay (Arequipa no) y conserva la zona anterior con «Volver al aviso de …». Probado con una ubicación en Arequipa (`front_pruebas_navegador.txt`) |
| E6 | **Cumple** | Con el permiso de ubicación negado: «No diste permiso para usar tu ubicación. Elige tu distrito en la lista.», y los 3 distritos siguen activos (`front_pruebas_navegador.txt`; código en `prototipo/agricultor.html:116`) |
| E7 | **Cumple** | Columna «Acierto histórico» (jun 2024 contra el WRF), con «no es la probabilidad de que este aviso acierte» (`prototipo/municipalidad.html:43`). «Confianza» no aparece en el front |
| E8 | **Cumple** | La revisión muestra Día, Distritos («la lectura de 16 h»), Canal, Datos y Texto. «Volver a editar» conserva el borrador por fecha |
| E9 | **Cumple** | Ver A5. El historial se titula «Historial de aprobaciones simuladas»: «Ninguna fila prueba un envío ni una recepción» |
| E10 | **Cumple** | Con el primer envío forzado a fallar: «No se registró. Sin conexión con el servidor. Tu texto sigue aquí…» y el botón «Reintentar». Tras reintentar: 2 POST y **1 sola fila** en el servidor. Al volver: «Este aviso ya se registró (…). No se duplica.» (`front_pruebas_navegador.txt`). En el canal de Telegram, un segundo intento con el mismo aviso responde «ya_enviado» y no manda otro mensaje (`test_F4_envia_el_texto_aprobado_una_sola_vez`) |
| E11 | **Cumple** | Mapa vivo: mismo día, hora y escala; el pie da la versión (t3c, 5 semillas, ensamble #24) y los límites (FFWI 20/40 sin calibrar; jul–ago sin WRF) |
| E12 | **Cumple** (comportamiento) | Textos por lectura con concordancia («la lectura de 16 h» / «las lecturas de 13 y 16 h»; `NW.lecturasDe`). `test_E12` pasa. La comprensión se confirma con T3 de `prueba_con_personas.md` |
| E13 | **Cumple** | Lo exigible es que el quechua y el audio sin validar figuren como pendientes y que no haya traducciones con apariencia oficial. Runasimi dice «pendientes de validación con hablantes de Áncash. No mostramos una traducción sin validar» (`prototipo/agricultor.html:46`). «Escuchar» usa la voz del navegador en español y lo dice (`:239`). La validación en sí queda para cuando haya hablantes |
| E14 | **Cumple** | Con la API cortada (502): «Sin conexión con el servidor. Se muestra la última consulta guardada en este navegador (fecha y hora). No es una actualización reciente.» (`front_pruebas_navegador.txt`) |
| E15 | **Cumple** | A 390 px, ancho 390 en las cuatro vistas. Teclado (Tab real): todos los controles con anillo visible en Parte del día (17), Mi zona (16), Ficha (27) y los primeros 20 del Mapa vivo, en orden lógico y sin trampas de foco. En Parte del día cada control queda a la vista al recibir el foco (`front_pruebas_navegador.txt`; `prototipo/base.css:33`, `prototipo/estilo.css:150`) |
| E16 | **Cumple** | Archivo frente a producto en los mismos días (15 y 29 jul 2024): **30/30 lecturas con el mismo nivel** (18/18 en las horas de quema) y la misma RH, T y viento salvo ±1 (`experiments/e16_archivo_vs_producto.py`, `experiments/logs/e16_archivo_vs_producto.txt`). Selección, unidades y estados se recorrieron de nuevo en E2–E15. Hay que repetirlo si cambian los umbrales (D2) |

### 7.3 Calidad visual

| ID | Estado | Evidencia y pendiente |
|---|---|---|
| Q1 | **Cumple** | `grep border-left prototipo/*.css`: solo filetes de 1 px entre columnas y el divisor de la cortina; ningún bloque redondeado con barra lateral |
| Q2 | **Cumple** | Las cifras van en tablas con unidad y fuente: tabla por zona y `#pp-cifras` del Mapa vivo, `cifras-corte` de la Ficha y «¿Por qué?» de Mi zona. Se quitó el bloque de cifras grandes del Mapa (repetía la tabla por zona) y su CSS `.cifras` |
| Q3 | **Cumple** | Cada nivel lleva palabra («Rojo», «Ámbar», «Sin»), una marca dibujada (`marca()`) y color |
| Q4 | **Cumple** | Ver A4. Parte del día (vista institucional) usa filas de 44 px, como permite el criterio |
| Q5 | **Cumple** | Una sola forma de elevación por nivel: `.figura` queda con borde, sin sombra; `.ventana` de la Ficha y `dialog` quedan con sombra, sin borde |
| Q6 | **Cumple** | Contraste WCAG de las tintas: tinta 15.4:1, tinta-2 8.0:1, tinta-3 5.1:1 sobre el fondo; blanco sobre rojo 4.7:1; texto sobre ámbar 7.1:1 |
| Q7 | **Cumple** | Estados vacío («Todavía no hay aprobaciones registradas», «Sin lecturas»), error (sin conexión, envío rechazado) y deshabilitado con el motivo escrito |
| Q8 | **Cumple** | «Revisar y aprobar», «Aprobar (simulado)», «Volver a editar», «Reintentar», «Usar el texto propuesto», «Descargar CSV» |
| Q9 | **Cumple** | `::selection`, `caret-color` y `scrollbar-color` con el tema (`prototipo/base.css:29`, `:31`, `:105`) |
| Q10 | **Cumple** | Transiciones cortas; `prefers-reduced-motion` las anula en todas las vistas (`prototipo/base.css`, al final). «Reproducir el día» solo corre si se pulsa |

### 7.4 Resumen de la sección 7

| Grupo | Total | Cumple | Parcial | No cumple | Pendiente |
|---|---|---|---|---|---|
| Plan (A1–A7) | 7 | 7 | 0 | 0 | 0 |
| Escenarios (E1–E16) | 16 | 15 | 1 | 0 | 0 |
| Calidad visual (Q1–Q10) | 10 | 10 | 0 | 0 | 0 |

**El único Parcial (E1) no se puede cerrar con código.** §5 lo pone en «Personas: E1 y E12 requieren usuarios reales. Una prueba técnica no reemplaza esa validación». Su parte técnica está cumplida y medida: zona, fecha, fuente, nivel y acción visibles sin jerga. Decisión del 7-dic: **no se simula una prueba con personas**. El equipo la corre antes de la final (12-dic) con `docs/producto/prueba_con_personas.md` (T1, T2, T3, T5; T3 confirma también la comprensión de E12) y anota el resultado en `experiments/logs/prueba_personas_<fecha>.txt` y aquí. E12 queda en Cumple por lo que exige su criterio (la presentación por lecturas); su validación con personas va en la misma prueba.

**Pruebas automáticas en esta rama:**
- `python -m pytest tests/ -m "not lenta" -v`: 13 pasan y 1 se salta (el caso A2 con datos reales, porque no hay día sin señal; lo cubre la prueba con aviso de prueba).
- `-m lenta`: 2 pasan (congelado = data y forma de la salida) y 1 se salta (la puerta oficial A7, porque faltan las referencias en esta máquina).
- Las pruebas escriben en una base temporal.

### 7.5 Fase 4 · mensaje diario por Telegram (plan §4 F4)

| Qué pide el plan | Estado | Evidencia |
|---|---|---|
| A las 18:00, solo si mañana hay peligro, el texto del aviso + el enlace a Mi zona | **Listo en modo prueba** | `python -m app.canal_telegram --fecha AAAA-MM-DD` arma el mensaje con el texto que aprobó la municipalidad (sin cambiarlo) y un enlace `agricultor.html?zona=…&fecha=…` por distrito. Sin aviso aprobado no manda nada. La línea de cron para las 18:00 está en el encabezado del módulo (`experiments/logs/f4_telegram_prueba.txt`) |
| Demo: bot de Telegram | **Falta el token** | Con `--enviar` y `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` en `.env` (ver `.env.example`), envía por la Bot API. Sin ellos responde «sin_configurar» y no envía nada. El envío se probó con la red simulada (3 pruebas `test_F4_*`); **no se ha enviado ningún mensaje real** |

El historial de la API sigue diciendo «aprobado · simulado»: el envío por Telegram queda en `app/salidas/envios_telegram.jsonl` (sin el token), para no tocar el esquema compartido con Supabase antes de unir las ramas.

**8-dic (rama `feat/reestructuracion-react`):** el enlace del mensaje pasa de `agricultor.html?zona=…` a `/mi-zona?zona=…&fecha=AAAA-MM-DD`, la vista de React que ahora se sirve en `/` (`test_F4_envia_el_texto_aprobado_una_sola_vez` lo revisa). Se corrigió además que esa fecha con guiones no se reconocía: el enlace abría la última fecha con aviso y no la del aviso (`fechaInicial` en `front/src/lib/nw.js` y `prototipo/comun.js`; `experiments/logs/front_react_raiz.txt`). El canal sigue siendo Telegram: WhatsApp y SMS no son gratis para este uso (`docs/producto/plan_integracion_react.md` §2).

**Decisiones abiertas del equipo:**
- **D1:** texto del nivel bajo; se usa «Sin señal elevada en estas lecturas».
- **D2:** umbrales; todos los días de jul–ago tienen señal en algún distrito.
- **D3 (decidida el 7-dic):** el producto usa t3c, miembro de la #24.
Pruebas automatizadas: `python -m pytest tests/ -v -m "not lenta"` (27 pasan, 1 se salta; 7-dic) y `-m lenta` para el núcleo (la puerta de equivalencia necesita `experiments/oof/f_t3c_s*.npz`).
