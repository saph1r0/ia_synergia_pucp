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
| Plan (A1–A8) | 8 | 1 | 6 | 0 | 1 |
| Escenarios (E1–E16) | 16 | 0 | 6 | 0 | 10 |
| Calidad visual (Q1–Q10) | 10 | 1 | 5 | 2 | 2 |

Los números salen de las tablas anteriores. Se actualizan cada vez que cambia una evidencia.

Pruebas automatizadas: `python -m pytest tests/ -v -m "not lenta"` (27 pasan, 1 se salta; 7-dic) y `-m lenta` para el núcleo (la puerta de equivalencia necesita `experiments/oof/f_t3c_s*.npz`).
