# docs/producto/reglas-diseno/ · reglas de diseño de interfaces

Nueve fichas, una por capítulo, con reglas de diseño basadas en cómo percibimos, leemos y recordamos. Sus títulos coinciden con los capítulos 1 a 9 de Jeff Johnson, *Designing with the Mind in Mind* [POR VERIFICAR la edición y si las fichas resumen el libro o la guía del curso]. Los grupos de reglas son los mismos de la «Guía de Reglas de Diseño de Interfaces» (PDF) que usa la skill de diseño de Sophia: `.agents/skills/synergia-diseno-interfaces/references/principios-y-fuentes.md`. Ese PDF está fuera del repo, en la máquina de Sophia; estas fichas son su versión en el repositorio.

Se movieron aquí desde la raíz (`reglasDisenio/`) el 8-dic-2026.

## Dónde las aplica ya Nina Willay

| Ficha | Regla central | Casos de aceptación que la cubren (`docs/producto/acceptance.md` §7) |
|---|---|---|
| [01](01_Nuestra_percepcion_es_sesgada.md) Percepción sesgada | Consistencia; no abusar de «¿Está seguro?» | E8 (revisar y aprobar), Q8 (botones que nombran la acción) |
| [02](02_Vision_optimizada_para_ver_estructura.md) Gestalt | Agrupar con espacio; no crear grupos accidentales | Q5 (una sola forma de elevación) |
| [03](03_Buscamos_y_usamos_estructura_visual.md) Estructura visual | Tablas y etiquetas antes que prosa; encabezados reales | Q2 (cifras en tablas con unidad y fuente), E12 |
| [04](04_Nuestra_vision_del_color_es_limitada.md) Color | Nunca solo el color | Q3 (palabra + marca + color), Q6 (contraste); plan §4 «Color + palabra + ícono» |
| [05](05_Nuestra_vision_periferica_es_pobre.md) Visión periférica | El error junto a lo que lo causa; reservar el rojo para errores | E10 (reintento sin duplicar), Q7 (estados), Q10 (movimiento) |
| [06](06_Leer_no_es_natural.md) Leer no es natural | Vocabulario familiar, texto mínimo, contraste 4.5:1 | E1 (sin jerga), A4/Q4 (16 px y 48 px), Q6 |
| [07](07_Atencion_limitada_memoria_imperfecta.md) Atención y memoria | Mostrar el estado; una acción dominante por pantalla | E8 (el borrador se conserva por fecha), E14 (caché rotulada) |
| [08](08_Limites_de_atencion_moldean_pensamiento_y_accion.md) Atención y acción | Verbos concretos; retroalimentación del resultado | E9 (simulado y no enviado), E10 |
| [09](09_Reconocer_es_facil_recordar_es_dificil.md) Reconocer y recordar | Ver y elegir, no recordar y escribir | E5 y E6 (lista de distritos y ubicación) |

## Revisión del front en React (`front/`, 8-dic-2026)

Revisión **por lectura del código**, sin navegador ni personas. Lo que diga «decidir» cambia la paleta Brasa y lo resuelve el equipo.

| # | Ficha | Hallazgo | Evidencia | Propuesta |
|---|---|---|---|---|
| R1 | 02, 04, 05 | **La acción y el peligro comparten color.** El botón de acción es naranja quemado y los niveles de peligro, ámbar y rojo. En la Ficha y en el Mapa, la acción es `#FF6A2A` y el texto rojo `#FF8A5C`, casi el mismo tono. El botón que confirma la firma es `boton rojo`, el mismo rojo del nivel. Por similitud (ficha 02), un botón naranja o rojo puede leerse como «peligro» | `front/src/estilos/base.css:15-18`, `ficha.css:10-11`, `mapa.css:192-193`, `paginas/Parte.jsx:353` | Decidir: acción en un color que ningún nivel use (por ejemplo, la tinta o el carbón) y naranja y rojo solo para niveles y errores. Probarlo con personas |
| R2 | 05 | **Los errores usan el mismo tinte que el nivel rojo**, y el aviso «No se pudieron cargar los datos» no lleva ícono | `base.css:109`, `estilo.css:382`, `componentes/EstadoDatos.jsx:7` | Agregar un ícono de error y diferenciar el error del nivel |
| R3 | 05, 09 | **Movimiento continuo en la Ficha:** tres brasas que se desplazan sin parar (46 a 58 s) y una marquesina de texto. La periferia detecta el movimiento y distrae de la lectura. Con `prefers-reduced-motion` se anulan | `ficha.css:581-583`, `paginas/Ficha.jsx:263` | Prioridad baja: es la página del pitch, no la del agricultor. Detener la marquesina fuera de pantalla o dejarla quieta |
| R4 | 06 | **Texto sobre foto** en la portada (collage sobre el Huascarán con degradado). El contraste medido en Q6 es el de `prototipo/`, no el del texto sobre la foto | `front_react_pruebas.txt` (rediseño «Brasa») | Medir 4.5:1 sobre la foto [POR VERIFICAR] |
| R5 | 06 | 6 usos de `text-transform: uppercase` y 15 de `text-align: center` (10 en `ficha.css`). Valen en etiquetas cortas; no en párrafos de varias líneas | `grep` sobre `front/src/estilos/` | Revisar que ninguno caiga en texto corrido |

**Ya cumple (por código):**
- Verbos concretos en la firma: «Firmar y enviar (simulado)» y «Volver a editar» (ficha 08; `Parte.jsx:352-353`).
- El carácter simulado se dice en cuatro lugares (fichas 01 y 08, caso E9; `Parte.jsx:294`, `:296`, `:349`, `:353`).
- Secciones con encabezados `h2` reales (ficha 03).
- Cada nivel con palabra y marca, no solo color (ficha 04).

**Falta, con personas:** las fichas 01 y 06 piden verificar que todos interpretan la pantalla igual y que el texto esencial se entiende. Es la prueba E1 de `docs/producto/prueba_con_personas.md`.
