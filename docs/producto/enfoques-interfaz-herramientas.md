# Enfoques distintos de producto, interfaz y herramientas · incendios · SynergIA

> **Actualización (5-dic):** el equipo definió que la interfaz es **solo virtual (teléfono y laptop)**. Los enfoques físicos (1 banderas, 2 línea de voz telefónica, 3 SMS, 4 almanaque impreso, 5 escuela mensajera y 13 kiosko) quedan fuera del MVP. La propuesta vigente está en **`docs/producto/interfaz-virtual-telefono-laptop.md`**.

**Fecha:** 5-dic-2026 · **Rama:** `feat/soph123` · Diseño conceptual, sin código.
**Complementa a:** `docs/producto/propuestas-producto-interfaz-incendios.md` (el enfoque WhatsApp + parte municipal). Aquí van **16 enfoques diferentes**, desde los muy *low-tech* hasta los muy *high-tech*, con la interfaz y las herramientas de cada uno.
**Regla común a todos:** el núcleo es **el mismo modelo de Kaggle** (GFS → RH, T, viento a 3 km por hora → semáforo FFWI). Cambia solo **cómo se ve y cómo se entrega**.
**Convención:** [SUPUESTO] = por validar · [POR VERIFICAR] = herramienta, costo o límite que hay que confirmar antes de elegirla.

---

## Mapa de enfoques

| Familia | Enfoques |
|---|---|
| **A. Sin pantalla / low-tech** (llega a quien no tiene smartphone) | 1 Banderas de riesgo en la plaza · 2 Línea de voz (IVR) en quechua · 3 SMS para celular básico · 4 Almanaque del fuego imprimible · 5 La escuela como mensajera |
| **B. Conversacional** | 6 Bot de Telegram/WhatsApp · 7 «Pregúntale a Nina» (asistente IA con barandas) |
| **C. Visual / mapas** | 8 Reloj del fuego · 9 Maqueta 3D de la quebrada · 10 Comparador antes/después · 11 Simulador «¿y si quemo aquí?» |
| **D. Institucional** | 12 Torre de control del COER · 13 Pantalla en la municipalidad (kiosko) · 14 API/plugin para otras apps (Qasa, SERFOR) |
| **E. Comunidad e incentivos** | 15 «Comunidad sin fuego» (compromisos + reconocimiento) · 16 Ruta de patrulla optimizada para brigadas |

---

## A. Sin pantalla / low-tech

### 1 · Banderas de riesgo en la plaza (como las banderas de playa)
- **Idea:** cada comunidad tiene 3 banderas (verde, ámbar, roja). El encargado (teniente gobernador, presidente comunal o sereno) recibe un **solo mensaje a las 6:00: «Hoy: iza la ROJA de 12 a 17 h»**. Todos la ven sin celular. **Disruptivo:** convierte el modelo en **una señal pública y visible**, como los carteles de peligro de incendio de Australia y EE. UU. a la entrada de los pueblos.
- **Interfaz:**
```
   📱 Mensaje al encargado (6:00)          🏳 En la plaza de Marcará
   ┌──────────────────────────┐            │▓▓▓▓│  ROJA
   │ HOY Marcará:             │            │▓▓▓▓│  12:00–17:00
   │ 🔴 IZAR BANDERA ROJA     │            │
   │    12:00 → 17:00         │            │  "Hoy NO se hace fuego
   │ Responde ✔ cuando la izes│            │   en la tarde"
   └──────────────────────────┘            ┴
```
- **Herramientas:** el mensaje (WhatsApp, SMS o Telegram) + las banderas físicas (unos S/ por comunidad [POR VERIFICAR]) + un tablero web simple para ver quién confirmó.
- **A favor:** cero fricción para el agricultor, muy fácil de entender y **muy fuerte para el video**. **En contra:** depende de un encargado comprometido y necesita un acuerdo comunal.
- **Prueba rápida:** una foto o un *mock-up* de la bandera en una plaza para el pitch, y preguntarle a una municipalidad si lo adoptaría.

### 2 · Línea de voz (IVR) en quechua: «llama y escucha»
- **Idea:** un número al que el agricultor llama (o que lo llama a él). Escucha: «Para Marcará, marque 1… Mañana en la tarde el fuego se escapa fácil…». Funciona con **cualquier celular, sin datos** y para quien no lee.
- **Interfaz:** un árbol de voz: `Bienvenido → elige tu distrito (1–9) → pronóstico de mañana → 0 repetir / 9 quechua`.
- **Herramientas:** Twilio Voice o Vonage (IVR en la nube) [POR VERIFICAR la tarifa en Perú y la disponibilidad de números locales]; Asterisk (*open source*) si hay servidor propio; audios pregrabados o TTS. **TTS en quechua:** disponibilidad incierta [POR VERIFICAR: Meta MMS-TTS dice cubrir quechua; evaluar la calidad]; alternativa: grabar con un hablante un **banco de frases fijas** (el pronóstico solo combina «hora + nivel»).
- **A favor:** inclusión total. **En contra:** costo por minuto y configuración telefónica. Para la demo basta una grabación.

### 3 · SMS para celular básico
- **Idea:** un SMS de 160 caracteres: `NINA Marcara jue: 6-10 VERDE, 12-17 ROJO fuego se escapa. Termina antes 10am`. Suscripción con un SMS «ALTA MARCARA».
- **Herramientas:** Twilio SMS (≈ US$ 0.25 por SMS en Perú según `producto_analisis_economico.md` §4.1 [POR VERIFICAR]) o un agregador local más barato [POR VERIFICAR].
- **A favor:** llega a todos los celulares. **En contra:** es caro por mensaje y no lleva imagen.

### 4 · Almanaque del fuego imprimible (PDF semanal)
- **Idea:** cada lunes se genera **una hoja A4 por distrito**: una tabla de 7 días × franjas horarias pintada en verde, ámbar y rojo, con dibujos simples. Se pega en la posta, la agencia agraria, la parroquia o la bodega. **Disruptivo:** el pronóstico de 3 km convertido en **papel**.
- **Interfaz:**
```
 ALMANAQUE DEL FUEGO · Marcará · semana 14–20 julio        [QR → WhatsApp]
            Lun  Mar  Mié  Jue  Vie  Sáb  Dom
 6–10 h     🟢   🟢   🟢   🟢   🟢   🟢   🟢
 10–12 h    🟢   🟠   🟠   🟠   🟢   🟠   🟢
 12–17 h    🟠   🔴   🔴   🔴   🟠   🔴   🟠
 Si vas a trabajar tu chacra: hazlo en VERDE. En ROJO un fuego se escapa.
```
- **Herramientas:** Python + ReportLab o WeasyPrint (HTML → PDF); `qrcode` para el QR; envío por correo o WhatsApp al municipio, que imprime.
- **Ojo técnico:** a 7 días, el GFS pierde precisión (más allá de 3 días es menos confiable) [SUPUESTO]: marcar los días 4–7 como «tendencia».
- **A favor:** baratísimo, se ve muy bien en el video, sirve sin señal. **En contra:** se desactualiza; hay que reimprimir.

### 5 · La escuela como mensajera
- **Idea:** el profesor recibe el semáforo y los niños **llevan el aviso a casa** (una ficha para colorear, un dibujo o la tarea «¿qué color es mañana?»). Se conecta con Qasa (el producto de escuelas que ya existe en otra rama). **Disruptivo:** los niños como canal; está documentado que la educación ambiental llega a los padres [POR VERIFICAR la evidencia].
- **Herramientas:** el mismo PDF del enfoque 4, adaptado para colorear, + el tablero de Qasa.
- **A favor:** reusa trabajo del equipo y es muy emotivo. **En contra:** solo en días escolares; es indirecto.

---

## B. Conversacional

### 6 · Bot de Telegram (o WhatsApp)
- **Idea:** el mismo flujo de `docs/producto/propuestas-producto-interfaz-incendios.md` §2.1, pero **en Telegram para la demo**: su API es gratuita y funciona en minutos, sin aprobación de plantillas. WhatsApp queda como el canal real de producción.
- **Interfaz:** `/start` → botones de distrito → mensaje diario + botones `🔊 Audio` `🗺 Mapa` `❓ Por qué` `🔥 Reportar`.
- **Herramientas:** `python-telegram-bot` o `aiogram`; para WhatsApp, Meta Cloud API (requiere una cuenta *business*; plantillas aprobadas para mensajes iniciados por la empresa) [POR VERIFICAR los plazos], o Twilio WhatsApp. Programación: APScheduler o cron.
- **A favor:** de punta a punta real y en vivo en la final. **En contra:** en Perú la gente usa más WhatsApp que Telegram [SUPUESTO]; Telegram es para la demo.

### 7 · «Pregúntale a Nina» (asistente IA con barandas)
- **Idea:** un chat (web o WhatsApp) que responde en lenguaje natural, por texto o por voz: «¿puedo trabajar mi chacra mañana en Vicos?», «¿por qué está rojo?», «¿qué hago con el rastrojo en vez de quemarlo?».
- **Cómo funciona:** el LLM **no inventa clima**: llama a una función `semaforo(lugar, fecha)` que devuelve los números del modelo y solo redacta la respuesta. Para las alternativas a la quema, responde desde un documento fijo (validado con la agencia agraria).
- **Herramientas:** la API de un LLM con *tool use* (p. ej. Claude) [revisar el costo]; Whisper (*open source*) para el audio → texto; geocodificación de nombres de pueblos con una lista propia de centros poblados (INEI) en vez de una API externa.
- **A favor:** muy original y responde la pregunta exacta del usuario. **En contra:** riesgo de que la respuesta se salga del guion → barandas + pruebas. Costo por consulta.

---

## C. Visual / mapas

### 8 · Reloj del fuego (24 h en un círculo)
- **Idea:** en vez de un mapa, **un reloj** por quebrada: un anillo de 24 h pintado por nivel de riesgo. Se entiende en un segundo: «el rojo va de la 1 a las 5 de la tarde». Ideal para el celular y para la pantalla del municipio.
- **Interfaz:**
```
            12
        🔴🔴🔴🔴
     🟠          🔴      ← tarde roja (12–17 h)
  9 🟢    MARCARÁ   🔴 3
     🟢   jueves    🟠
        🟢🟢🟢🟠
             6
```
- **Herramientas:** D3.js o Plotly (gráfico polar); se puede exportar como imagen PNG para enviarlo por WhatsApp (matplotlib en polar).
- **A favor:** original, rápido y muy compartible. **En contra:** muestra una zona a la vez.

### 9 · Maqueta 3D de la quebrada
- **Idea:** el relieve real (DEM 70×35) en 3D, con el color del riesgo encima y **flechas de viento animadas por hora**. Un deslizador de horas: se ve cómo el rojo «sube» por las laderas en la tarde. **Es el momento «wow» del video.**
- **Herramientas:** deck.gl o kepler.gl (capa de terreno + `HeatmapLayer`); Three.js; o `pydeck` desde Python/Streamlit; Plotly `surface` como versión rápida.
- **A favor:** muestra el valor de 3 km y del relieve mejor que cualquier explicación. **En contra:** de poca utilidad para el agricultor; es una herramienta de pitch y para el COER.

### 10 · Comparador antes/después (GFS 27 km frente a modelo de 3 km)
- **Idea:** un deslizador que **corre una cortina** entre el GFS (un cuadro gris para todo el valle) y nuestro mapa (las quebradas rojas). Abajo, la cifra medida: «GFS: 0 % de las horas rojas detectadas · Nuestro modelo: 42.6 %» (`docs/producto/usuarios-incendios-beneficio.md` §2).
- **Herramientas:** Leaflet o MapLibre con el plugin *side-by-side*; o `streamlit-image-comparison`.
- **A favor:** responde «¿por qué su modelo y no Google o Windy?» en 5 segundos. Es el antes y después del marco del ganador.
- **En contra:** ninguno serio; es barato.

### 11 · Simulador «¿y si quemo aquí?»
- **Idea:** el usuario toca una celda del mapa y elige la hora. Un **autómata celular simple** muestra cómo se extendería el fuego en 2–3 horas según el viento y la sequedad del modelo, y lo compara con hacerlo a las 8 de la mañana. Es **educativo**: «mira lo que pasa si quemas a las 2 de la tarde».
- **Herramientas:** NumPy (reglas de propagación: probabilidad por celda vecina, ponderada por el FFWI y la dirección del viento) + una animación en Streamlit o en JS (canvas).
- **A favor:** muy intuitivo y emotivo para capacitaciones y para el video. **En contra:** **no es un modelo de propagación validado**: hay que presentarlo como ilustración educativa, nunca como predicción del frente real.

---

## D. Institucional

### 12 · Torre de control del COER
- **Idea:** un tablero completo a pantalla grande: el ranking de distritos a 72 h, el reloj del fuego por provincia, la capa de confianza, los focos FIRMS, los reportes ciudadanos y el **resumen IA** de 5 líneas.
- **Interfaz:**
```
┌ NINA · COER ÁNCASH ─────────────────────────────── 72 h ┐
│ MAPA (semáforo + focos 🔥 + reportes 📷)  │ TOP DISTRITOS │
│                                           │ 1 Marcará 🔴  │
│                                           │ 2 Anta    🔴  │
│                                           │ 3 Shilla  🟠  │
├───────────────────────────────────────────┴───────────────┤
│ Línea de tiempo 0–72 h ▁▂▅▇▇▅▂▁▁▂▅▇█▆▃  │ Resumen IA      │
│ Confianza: alta ███ media ▓▓ baja ░     │ «3 provincias…» │
└───────────────────────────────────────────────────────────┘
```
- **Herramientas:** Streamlit o Dash (lo más rápido en Python); FastAPI + MapLibre/React si se quiere algo más pulido; FIRMS (API de NASA con clave gratuita [POR VERIFICAR]).
- **A favor:** cliente institucional claro. **En contra:** más superficie que construir.

### 13 · Pantalla en la municipalidad (kiosko)
- **Idea:** un televisor en la entrada del municipio o del mercado que rota: el reloj del fuego del distrito, el mensaje del día y el QR para suscribirse. La gente que va a hacer trámites lo ve.
- **Herramientas:** una página web a pantalla completa (modo kiosko) en un mini-PC o un TV con navegador; se actualiza sola cada hora.
- **A favor:** barato y visible. **En contra:** alcance local.

### 14 · API o plugin para otras apps (Qasa, SERFOR, apps agro)
- **Idea:** no construir la app final, sino **ser el motor**: `GET /semaforo?lat=..&lon=..&fecha=..` → niveles por hora. Qasa (escuelas), los visores de SERFOR o las apps agrarias lo integran.
- **Herramientas:** FastAPI + caché (archivos `.npz` o Redis) + documentación OpenAPI automática.
- **A favor:** escalable; es el modelo de negocio B2B. **En contra:** no muestra a un usuario humano en el video (la rúbrica lo pide). Va como «escala».

---

## E. Comunidad e incentivos

### 15 · «Comunidad sin fuego»: compromisos y reconocimiento
- **Idea:** la comunidad firma un **compromiso de no quemar en días rojos**. El sistema cuenta los días rojos sin reportes de incendio y la municipalidad o SERFOR **reconoce** a las comunidades (certificado, prioridad en apoyos de la agencia agraria, herramientas para incorporar el rastrojo) [SUPUESTO: requiere un aliado que dé el incentivo]. **Disruptivo:** ataca la causa conductual (el 95 % es humano) con un incentivo positivo, no solo con multas.
- **Interfaz:** un tablero público «racha de días rojos sin incendio: 23 🔥✖» + un mensaje semanal a la comunidad.
- **Herramientas:** el mismo tablero + el registro de reportes (enfoque 6/12).
- **En contra:** es difícil verificar quién quemó; arranca como reconocimiento, no como pago.

### 16 · Ruta de patrulla optimizada para brigadas
- **Idea:** para la brigada comunal o los guardaparques, el sistema propone **qué quebradas recorrer y en qué orden** la tarde roja: maximiza el riesgo cubierto con el tiempo disponible.
- **Herramientas:** NetworkX u OR-Tools (un problema de ruta simple sobre los caminos de OpenStreetMap [POR VERIFICAR la cobertura de senderos en la zona]); el mapa en Leaflet.
- **A favor:** convierte el pronóstico en una acción concreta para el usuario operativo. **En contra:** faltan datos de caminos; a 3 km la ruta es aproximada.

---

## Comparación de enfoques

Escala 1–5. **Usuario** = valor para un usuario concreto (20 pts de la rúbrica) · **Wow** = impacto en el video · **Original** · **Esfuerzo** (5 = muy fácil) · **3 días** = ¿cabe antes del 8-dic?

| # | Enfoque | Usuario | Wow | Original | Esfuerzo | 3 días |
|---|---|---|---|---|---|---|
| 1 | Banderas de riesgo en la plaza | 5 | 5 | 5 | 5 | ✅ (concepto + mensaje) |
| 2 | Línea de voz en quechua | 5 | 4 | 4 | 2 | ⚠️ (grabación de demo) |
| 3 | SMS básico | 4 | 2 | 2 | 4 | ✅ |
| 4 | Almanaque imprimible | 4 | 4 | 4 | 5 | ✅ |
| 5 | Escuela mensajera | 3 | 4 | 4 | 4 | ✅ (reusa Qasa) |
| 6 | Bot de Telegram/WhatsApp | 5 | 4 | 3 | 3 | ✅ (Telegram) |
| 7 | Pregúntale a Nina (IA) | 4 | 5 | 4 | 2 | ⚠️ |
| 8 | Reloj del fuego | 4 | 4 | 5 | 4 | ✅ |
| 9 | Maqueta 3D | 2 | 5 | 4 | 3 | ✅ |
| 10 | Comparador antes/después | 3 | 5 | 3 | 5 | ✅ |
| 11 | Simulador «¿y si quemo aquí?» | 3 | 5 | 5 | 3 | ⚠️ |
| 12 | Torre de control del COER | 4 | 4 | 3 | 2 | ⚠️ |
| 13 | Kiosko municipal | 3 | 3 | 3 | 4 | ✅ |
| 14 | API / plugin | 2 | 2 | 3 | 4 | ✅ |
| 15 | Comunidad sin fuego | 4 | 4 | 5 | 3 | ⚠️ (como concepto) |
| 16 | Ruta de patrulla | 3 | 3 | 4 | 2 | ❌ |

---

## Tres paquetes alternativos (elegir uno como dirección)

| Paquete | Enfoques | Historia del pitch | Herramientas base | Por qué elegirlo |
|---|---|---|---|---|
| **«Señal pública» (low-tech radical)** | 1 Banderas + 4 Almanaque + 8 Reloj + 10 Comparador | «La IA más avanzada termina en **una bandera roja en la plaza**» | Python (modelo + PDF + imágenes) + Telegram/WhatsApp para el encargado | El más **original y barato**; perfecto para zonas sin señal; se entiende en 5 segundos |
| **«Conversa con el fuego» (IA conversacional)** | 6 Bot + 7 Pregúntale a Nina + 2 Voz en quechua + 8 Reloj | Don Teodoro manda un audio y Nina le responde en quechua | Telegram + LLM con *tool use* + Whisper + TTS | El más **moderno**; muestra IA más allá del modelo |
| **«Sala de mando» (institucional)** | 12 Torre COER + 9 Maqueta 3D + 10 Comparador + 14 API | La Ing. Rosa y el COER ven las quebradas rojas mañana y actúan | Streamlit/Dash + pydeck + FastAPI | El más **vendible** (B2G); el más fácil de demostrar «de punta a punta» |

**Recomendación [SUPUESTO, para discutir]:** **«Señal pública»** como identidad (es lo que nadie más hará), con el **10 · Comparador** y el **8 · Reloj** como pantallas del demo, y **un bot de Telegram** como prueba en vivo de que funciona. Es barato, cabe en 3 días y conecta la IA con algo tan simple como una bandera.

---

## Caja de herramientas (resumen)

| Necesidad | Opción rápida (demo) | Opción de producción | Notas |
|---|---|---|---|
| Interfaz web | **Streamlit** o Gradio | FastAPI + React/MapLibre | Streamlit: horas, no días |
| Mapas | Folium / Leaflet | MapLibre, deck.gl (3D), kepler.gl | El DEM y el semáforo ya son grillas 70×35 |
| Gráficos | matplotlib (PNG para mensajes) | Plotly / D3 | El reloj del fuego en polar |
| Mensajería | **Bot de Telegram** (gratis, inmediato) | WhatsApp Cloud API / Twilio | WhatsApp: plantillas aprobadas por Meta [POR VERIFICAR el plazo] |
| QR | `qrcode` (Python) + enlace `wa.me/<num>?text=...` | Igual | Funciona sin API |
| PDF | WeasyPrint / ReportLab | Igual | Almanaque, parte municipal, caja negra |
| Voz | Audios grabados por un hablante | TTS (p. ej. MMS-TTS para quechua [POR VERIFICAR la calidad]) + Twilio Voice (IVR) | Banco de frases fijas = barato y confiable |
| Voz → texto | Whisper (local) | Whisper / API | Para «Pregúntale a Nina» |
| LLM | API con *tool use* | Igual + registro de respuestas | Barandas: los números solo vienen del modelo |
| Programación de tareas | cron / APScheduler | GitHub Actions cron o un servidor | Refrescar cada 6 h |
| Despliegue | Local + README | Hugging Face Spaces / Streamlit Cloud / VPS | Pesos > 100 MB: descarga desde un *release* |
| Datos externos (capas) | FIRMS (focos), polígonos del INEI, OpenStreetMap | Igual | Solo como capa; **nunca** para entrenar |

---

## Preguntas para decidir
1. ¿Qué paquete marca la identidad: **Señal pública**, **Conversa con el fuego** o **Sala de mando**?
2. ¿Aceptamos **Telegram para la demo** y WhatsApp como «siguiente paso»?
3. ¿Hay alguien que pueda **grabar 10–15 frases en quechua** (audio de demo)?
4. ¿Queremos el **simulador de propagación** (muy *wow*), aunque haya que aclarar que es ilustrativo?
