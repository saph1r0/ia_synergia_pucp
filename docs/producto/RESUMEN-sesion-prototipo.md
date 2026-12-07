# Resumen de la sesión · del plan al prototipo de Nina Willay
**Rama:** `feat/soph123` · **Fechas:** 5 y 6 de diciembre de 2026 · **Fase alcanzada:** prototipo (sin backend ni el modelo conectado en vivo)

> Este documento explica, en lenguaje claro, qué se hizo en esta conversación, por qué y dónde quedó cada cosa.
> Todavía **no se hizo commit** de nada.

---

## 1. Qué pidió el equipo
- Al equipo le gustó la dupla **municipalidad (quien paga) + agricultor (la historia del pitch)**, pero el planteamiento era demasiado general.
- Había que ser específicos en el problema, los usuarios, lo que nos diferencia y cómo abordarlo.
- El flujo de trabajo es plan → prototipo → `docs/producto/acceptance.md` → backend → construcción → despliegue. **En esta sesión se llegaba solo hasta el prototipo.**

## 2. Decisiones que tomó el equipo
| Tema | Decisión | Por qué |
|---|---|---|
| Producto | **Nina Willay**: avisa la tarde anterior qué distritos tendrán una tarde en la que un fuego de quema se escapa fácil | Foco en incendios por quema agrícola |
| Zona piloto | **Carhuaz (distrito de Marcará) + Yungay** | Ahí el modelo sí aporta; Huaraz queda solo como dato del problema porque ahí acierta menos |
| Niveles para el agricultor | **2 niveles**: «tarde peligrosa» o «sin peligro» | El nivel «rojo» solo no es confiable en una provincia |
| Niveles para la municipalidad | **3 colores + confianza** | Necesita más detalle para decidir y dejar constancia |
| Prototipo | **HTML clicable** (teléfono y laptop) | Se abre con doble clic y se muestra en el video |
| Estilo visual | **«Hoja técnica» NW-1** (versión 2 de la referencia Stratum) | Seriedad y prueba para la municipalidad y el jurado |
| Marca | **Logo de medidor de peligro** | Se entiende sin leer y repite los 2 niveles |

## 3. ¿El modelo realmente aporta? (evidencia medida)
Se midió en **junio de 2024** comparando con el WRF (la simulación física de 3 km que el modelo aprende a imitar). Fuente: `experiments/logs/p2_zonas_piloto.txt`.

| Zona | Horas de peligro detectadas: GFS gratis → nuestro modelo | Aviso de 2 niveles correcto (10–16 h) |
|---|---|---|
| Marcará | 0 % → 65.4 % | 64 % → 86 % |
| Carhuaz | 0 % → 68.7 % | 64 % → 86 % |
| Yungay | 0 % → 86.0 % | 63 % → 87 % |
| Huaraz (referencia) | 2.9 % → 50.6 % | 48 % → 76 % |

**En palabras simples:** el pronóstico gratuito (GFS, de 27 km) casi nunca ve el peligro en estas quebradas. El modelo lo ve en 2 de cada 3 horas peligrosas.

**Límites:** son datos de junio (no del pico de la temporada), de un solo miembro del modelo (t3c) y con umbrales de EE. UU. Se comparan contra una simulación, no contra incendios reales.

**Riesgo encontrado:** con los umbrales actuales, el modelo marca peligro casi todas las tardes de julio y agosto en Marcará. Si no se calibra, el aviso se vuelve diario y la gente deja de creerle (ver `docs/producto/plan.md` §7b).

## 4. Qué se creó o cambió
### Documentos
| Archivo | Qué es |
|---|---|
| `docs/producto/abordaje-problema-friccion-venta.md` | El problema con cifras y fuentes, las fichas de los usuarios, qué nos diferencia, cómo bajar la fricción para cada usuario, cómo se vende (económica y socialmente) y los riesgos |
| `docs/producto/plan.md` | La fuente de verdad del producto: funciones F1–F4, navegación, qué queda fuera, las fases, cómo abrir el prototipo y el borrador de aceptación |
| `CLAUDE.md` | Actualizado: fase actual, zona piloto, usuarios, niveles, evidencia e índice de archivos |
| `docs/producto/PRODUCT.md` · `docs/producto/DESIGN.md` | El resumen del producto para el diseño y el sistema visual «Hoja técnica» (colores, letras, componentes, marca) |
| `docs/producto/RESUMEN-sesion-prototipo.md` | Este documento |

### Análisis
- `experiments/p2_zonas_piloto.py`: un script que **solo lee** los resultados del modelo y mide cuánto aporta por zona. Genera:
  - el log `experiments/logs/p2_zonas_piloto.txt`;
  - los datos del prototipo `prototipo/datos/semaforo.json` y `semaforo.js`.
- Se corrigió la ruta del archivo de resultados: el bueno es `oof/f_t3c.npz`. El script viejo `p1` apuntaba a `oof/c_t3c.npz`, que no existe; ese script no se tocó.

### Prototipo (`prototipo/`, se abre con doble clic en `index.html`)
| Vista | Para quién | Qué hace |
|---|---|---|
| `index.html` · Ficha NW-1 | Jurado y municipalidad | Titular, esquema «Figura 1» (lo que entra al modelo y lo que sale) y tabla de la evidencia |
| `agricultor.html` · Mi zona | Agricultor, en el teléfono | El aviso del día («TARDE PELIGROSA 13–16 h»), las 5 horas, qué hacer, Escuchar (voz), ¿Por qué?, Compartir y la semana |
| `municipalidad.html` · Parte del día | Oficina de riesgo, en la laptop | Mapa, tabla de distritos con nivel y confianza, mensaje editable, «Aprobar y enviar» (simulado) e historial descargable en CSV |
| `mapa.html` · Mapa vivo | Jurado | Una cortina que compara el GFS con el modelo el mismo día, más las cifras medidas |

- **Datos:** todos son salidas reales del modelo para julio y agosto de 2024. Cada pantalla dice que es un prototipo con datos de validación, no un pronóstico en vivo, y que no está afiliado a ninguna institución.
- **Marca:** el logo del medidor está en `prototipo/marca/` (versión a color, blanca, negra e ícono de app). También es el ícono de la pestaña del navegador.
- **Calidad:** se revisó con capturas en laptop (1440 px) y teléfono (390 px), y con el detector de diseño, que quedó sin hallazgos.

## 5. Cómo evolucionó el diseño
1. **«Almanaque»:** papel crema y tinta roja, como el almanaque rural. Fue la primera versión.
2. **«Hoja técnica» NW-1:** reemplazó al almanaque a pedido del equipo, a partir de la referencia «Stratum» de la galería de Impeccable (versión 2).
   - Franja roja arriba, fondo blanco y figuras y tablas numeradas.
   - El producto se presenta como una pieza con código, la NW-1.
   - La imagen de referencia está en `.impeccable/reference/hoja-tecnica.png`.
3. **Identidad de marca:** se definió como un «instrumento de servicio público».
   - Jerarquía de nombres: SynergIA (el equipo) → Nina Willay (la marca pública) → NW-1 (el modelo).
   - Se dibujó el logo del medidor.
4. Se probó un estilo alternativo que **se descartó y se borró** a pedido de la usuaria. No forma parte del proyecto.

## 6. Qué falta (lo siguiente)
1. **Calibrar los umbrales** para que el aviso no salga todos los días. Es lo más urgente para que el producto sea creíble.
2. **`docs/producto/acceptance.md`**: la lista de casos que el producto debe cumplir (fase 2).
3. **Conectar el modelo real**: `predecir()` con los mismos pesos de Kaggle, el GFS de Open-Meteo, un caché y la medición del tiempo de respuesta en CPU (fase 3).
4. Validar el **quechua** (texto, audio y el propio nombre «Nina Willay») [POR VERIFICAR].
5. Confirmar el **nombre exacto de la oficina** de riesgo de la Municipalidad Provincial de Carhuaz [POR VERIFICAR].
6. Opcional: el afiche A4 para el local comunal y la tarjeta de WhatsApp, en el estilo «Hoja técnica».
7. **Commit** en `feat/soph123`, sin los pesos `.pt` de `models/` ni los archivos que no son del prototipo. Está pendiente de que lo autorice la usuaria.
