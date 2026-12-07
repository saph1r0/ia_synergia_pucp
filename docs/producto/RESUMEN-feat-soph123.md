# Resumen de la rama `feat/soph123`

**Fecha:** 5-dic-2026 · **Base:** `feat/product-mau` (commit `929ffca`) · **Tipo de cambios:** solo documentación (Markdown) más un log de análisis. **No se modificó código, ni `app/`, ni el modelo.**

---

## 1. Archivos agregados

| Archivo | Qué contiene | Cuándo leerlo |
|---|---|---|
| `CLAUDE.md` | Contexto mínimo para cada sesión de IA: reglas del reto, estado real del modelo y del producto, foco en incendios (demo en Áncash y Arequipa como expansión), restricciones técnicas y un índice de archivos para consultar bajo demanda | Al iniciar cualquier sesión |
| `docs/producto/analisis-detallado.md` | Lo logrado (modelo #24, LB 0.52100), qué está simulado (`predecir()` de relleno), por qué el modelo solo no basta, arquitectura y cuellos de botella, cobertura del ciclo del incendio, hechos frente a supuestos | Para entender el estado técnico |
| `docs/producto/propuestas-incendios-arequipa.md` | El marco del ganador de hackatones aplicado al equipo, síntesis de `docs/reglamento/` y `docs/`, investigación web sobre los incendios en Perú y Arequipa (cifras, provincias, actores, ordenanza regional), 10 opciones disruptivas con su ficha y una matriz comparativa | Para la narrativa y el contexto de Arequipa |
| `docs/producto/investigacion-usuarios-productos.md` | Catálogo amplio, no solo de incendios: 22 problemas, 11 segmentos de usuario, 10 formatos de producto, 16 soluciones, 5 paquetes, modelos de negocio y validaciones de 24 h | Para elegir el problema y el usuario |
| `docs/producto/usuarios-incendios-beneficio.md` | Cómo se beneficia cada usuario de incendios, **con evidencia medida**: el GFS detecta 0 % de las horas rojas del WRF y nuestro modelo, 42.6 % | Para el argumento central del pitch |
| `experiments/logs/p1_decision_quema_f_t3c.txt` | La salida del análisis `p1_decision_quema.py` con las OOF de t3c (junio de 2024, 568 400 casos) | Evidencia reproducible de la tabla anterior |
| `docs/producto/propuestas-producto-interfaz-incendios.md` | Pain points por usuario, producto «Nina Willay» por usuario, automatizaciones, IA con barandas, usos del QR, top de usuarios y de funciones, números del negocio, guion del video y riesgos | Para diseñar el producto |
| `docs/producto/enfoques-interfaz-herramientas.md` | 16 enfoques distintos (low-tech, conversacional, visual, institucional, comunidad) y la caja de herramientas. **Nota:** los enfoques físicos quedaron descartados | Como banco de ideas |
| `docs/producto/interfaz-virtual-telefono-laptop.md` | **Propuesta vigente de interfaz (solo virtual):** 5 conceptos con boceto para teléfono y laptop (C1 Mi zona, C2 Parte del día, C3 Mapa vivo, C4 Asistente Nina, C5 Patrulla), reglas de diseño, herramientas y prioridades | Para empezar el `docs/producto/plan.md` |
| `docs/producto/RESUMEN-feat-soph123.md` | Este archivo | — |

---

## 2. Resumen de la conversación

1. **Pedido inicial:** actualizar `CLAUDE.md` y crear un análisis detallado y las propuestas de producto con foco en **incendios en Perú / Arequipa**, sin programar.
2. **Exploración:** se revisaron la rama, `docs/reglamento/` (bases v1.3 y «El reto»), `docs/` (análisis de producto e ideas de usuarios), `experiments/producto_*.md`, `HISTORIAL_LB.md` y `app/`. Se encontró el producto Qasa en `feat/downscaling-pipeline`.
3. **Hallazgo crítico:** el modelo **solo cubre Áncash** (Cordillera Blanca). **Arequipa queda fuera del dominio.** Decisión del equipo: **demo y producto en Áncash; Arequipa como mercado de expansión** (necesita un WRF propio para reentrenar).
4. **Investigación web:** incendios en Arequipa 2024–2026 (Caylloma, La Unión, Castilla, Chachani), cifras nacionales (INDECI), boletines del SENAMHI, SISMATE y la **ordenanza regional de Arequipa sobre la prohibición de quemar rastrojos** [por verificar su vigencia]. Por eso se propone hablar de un **«pronóstico de escape del fuego»** en vez de un «permiso de quema».
5. **Se amplió el alcance** a un catálogo general de problemas, usuarios, productos y soluciones.
6. **Evidencia medida:** se corrió `p1_decision_quema.py` (sin modificarlo). En las horas de quema (10–16 h), el semáforo del modelo coincide con el WRF en el 85 % de los casos, frente al 73 % del GFS. El modelo detecta el 42.6 % de las horas rojas (el GFS, 0 %) y el 64 % de las horas muy secas (el GFS, 27 %). Tiene un 39 % de rojos falsos. Límites: es contra el WRF, con un solo miembro, en junio y con umbrales ilustrativos.
7. **Diseño de producto:** pain points y propuestas por usuario, automatizaciones, WhatsApp, QR e IA. Luego, 16 enfoques distintos.
8. **Restricción final del equipo:** la interfaz es **solo virtual (teléfono y laptop)**. La propuesta vigente es `docs/producto/interfaz-virtual-telefono-laptop.md`.

---

## 3. Decisiones tomadas y pendientes

**Tomadas:**
- Foco en incendios por quema agrícola.
- Demo en Áncash; Arequipa como escala.
- Interfaz solo virtual.
- Lenguaje de riesgo, nunca de permiso.

**Pendientes (para el `docs/producto/plan.md`):**
1. Usuario ancla: recomendado **municipalidad (paga) + agricultor (historia)**.
2. Herramienta: **Streamlit** (rápido) o **PWA reciclando Qasa**.
3. Conceptos del MVP: recomendado **C1 + C2 + C3** (cortina antes/después). Si sobra tiempo, C4 y C5.
4. Chat de la demo: **Telegram**, con WhatsApp como siguiente paso.
5. Quién valida el quechua.
6. **Bloqueante:** conectar el `predecir()` real del modelo de Kaggle en `app/` y medir la latencia en CPU.

**Fecha límite:** 8-dic-2026, 23:59 (Lima).
