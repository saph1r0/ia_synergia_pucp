# Interfaz virtual · teléfono y laptop · propuestas · SynergIA (incendios)

**Fecha:** 5-dic-2026 · **Rama:** `feat/soph123` · Diseño conceptual, sin código.
**Restricción del equipo:** la interfaz es **solo virtual**, en **teléfono** y **laptop**. Se descartan las piezas físicas (banderas, papel impreso, kioscos, radio) de `docs/producto/enfoques-interfaz-herramientas.md`.
**Núcleo de todo:** el mismo modelo de Kaggle → RH, T y viento a 3 km por hora → semáforo de peligro de fuego (FFWI; umbrales por calibrar).
**Convención:** los nombres de personas son ficticios. [SUPUESTO] = por validar · [POR VERIFICAR] = herramienta o límite que hay que confirmar.

---

## 0. Decisión de forma: una sola web *responsive* + un chat

| Pieza | Teléfono | Laptop | Para quién |
|---|---|---|---|
| **Web app responsive (PWA)** | Vista «Mi zona» (una columna, botones grandes) | Vista «Panel» (mapa grande + paneles) | Todos |
| **Chat (Telegram para la demo; WhatsApp a futuro)** | Mensaje diario + botones | (WhatsApp Web) | Agricultor, brigadista |

- **PWA** = una página web que se puede «instalar» en el celular como si fuera una app, funciona con poca señal (guarda el último pronóstico) y **no pasa por Play Store**.
- **Una sola base de código** para teléfono y laptop: la pantalla se reorganiza según el ancho.
- **Reuso:** Qasa (`feat/downscaling-pipeline`) ya tiene `app/servidor.py` + `app/web/` (HTML, JS y CSS). Se puede reciclar su esqueleto [verificar con quien lo hizo].

---

## 1. Cinco conceptos de interfaz (distintos entre sí)

### Concepto 1 · «Mi zona hoy», el semáforo personal (teléfono primero)
**Para:** el agricultor (Don Teodoro) y cualquier vecino. **Idea:** **una sola pantalla y una sola respuesta**: ¿cuándo es peligroso hacer fuego mañana en mi zona?

```
┌─────────────────────────┐
│ 🔥 Nina · Marcará    ⚙  │
│ Mañana jueves 17/07     │
│                         │
│   ┌───────────────┐     │
│   │   🔴  ROJO    │     │  ← color + palabra + ícono
│   │  12:00–17:00  │     │     (sirve también a daltónicos)
│   └───────────────┘     │
│ Un fuego se escapa fácil│
│ en la tarde.            │
│                         │
│ 06 08 10 12 14 16 18    │
│ 🟢🟢🟢🟠🔴🔴🔴🟠          │  ← barra horaria (se puede tocar)
│                         │
│ ✅ Si trabajas tu chacra │
│    termina antes de 10h │
│                         │
│ [🔊 Escuchar] [Quechua] │
│ [❓ ¿Por qué?] [📤 Enviar]│ ← compartir a WhatsApp
│ [🔥 Reportar fuego]     │
└─────────────────────────┘
```
- **«¿Por qué?»** abre: «Humedad 18 % (muy seco) · Viento 22 km/h · Temperatura 21 °C · Confianza: media». Todo con las palabras más simples posibles.
- **«Enviar»** comparte una **imagen-tarjeta** al grupo de WhatsApp de la familia o la comunidad: el boca a boca digital.
- **Ubicación:** «usar mi ubicación» (GPS) o elegir el distrito en una lista. No hace falta registrarse.
- **En la laptop:** la misma tarjeta, centrada, con un mapa pequeño al lado.

### Concepto 2 · «Parte del día», la municipalidad (laptop para preparar, teléfono para aprobar)
**Para:** la Ing. Rosa (gestión de riesgo). **Idea:** el sistema **le prepara el trabajo**; ella solo revisa y aprueba.

**Laptop:**
```
┌ Nina · Municipalidad Provincial de Carhuaz ─────────────────── Jue 17/07 ─┐
│ ┌──────────── MAPA 3 km ─────────────┐ ┌──── Distritos mañana ─────────┐ │
│ │  ░░▓▓██        ➚ viento            │ │ 🔴 Marcará   12–17 h  conf. ●●○│ │
│ │  ░▓▓██▓                            │ │ 🔴 Anta      13–16 h  conf. ●●●│ │
│ │  ░░▓▓░░                            │ │ 🟠 Shilla    14–16 h  conf. ●●○│ │
│ │ [hora ◀──●────────▶ 14:00]         │ │ 🟢 Carhuaz   —                 │ │
│ └────────────────────────────────────┘ └────────────────────────────────┘ │
│ ┌ Mensaje propuesto (editable) ──────────────────────────────────────────┐ │
│ │ «Vecinos de Marcará y Anta: mañana de 12 a 17 h el fuego se escapa…»  │ │
│ │ [ES] [Quechua]                                                         │ │
│ └────────────────────────────────────────────────────────────────────────┘ │
│ [✔ Aprobar y enviar]  → suscriptores · grupo de brigadas · PDF del parte   │
│ Historial de alertas emitidas (descargar CSV)                              │
└────────────────────────────────────────────────────────────────────────────┘
```
**Teléfono** (cuando ella está en el campo):
```
┌─────────────────────────┐
│ Parte de mañana (17/07) │
│ 🔴 Marcará  12–17 h     │
│ 🔴 Anta     13–16 h     │
│ 🟠 Shilla   14–16 h     │
│ Mensaje: «Vecinos de…»  │
│ [✏ Editar] [✔ Aprobar]  │
└─────────────────────────┘
```
- **Notificación** en el teléfono a las 17:00: «Tu parte de mañana está listo».
- **Historial descargable:** la prueba de que alertó.
- **El PDF del parte** se genera con un QR de verificación (es virtual: se envía por WhatsApp o correo).

### Concepto 3 · «Mapa vivo», la exploración (laptop primero)
**Para:** el COER, técnicos, prensa y **el jurado**. **Idea:** **ver** el valor de los 3 km.

```
┌ Nina · Mapa vivo ──────────────────────────────────────────────────────────┐
│ [Vista: 2D | 3D]  [Capa: Semáforo | Humedad | Viento | Confianza]          │
│ ┌──────────── GFS 27 km ─────┃──── Nuestro modelo 3 km ─────────────────┐ │
│ │ ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ ┃ ░░▓▓██▓░  ← quebradas rojas a las 14 h    │ │
│ │ ▒▒▒▒ (un solo gris) ▒▒▒▒▒▒ ┃ ░▓▓██▓▓░   ➚➚ flechas de viento          │ │
│ │                    ◀━━ cortina deslizable ━━▶                          │ │
│ └────────────────────────────────────────────────────────────────────────┘ │
│ Hora: 00 ─────────────●──────── 72 h  [▶ animar]                           │
│ Evidencia medida: horas rojas detectadas · GFS 0 % · Nuestro modelo 42.6 % │
└────────────────────────────────────────────────────────────────────────────┘
```
- **Cortina antes/después** (el GFS frente al modelo), **animación por hora**, **3D del relieve** y una **capa de confianza** (dónde se equivoca más el modelo).
- **En el teléfono:** el mapa a pantalla completa, con la hora abajo y las capas en un menú; el 3D se desactiva para ahorrar batería y datos.

### Concepto 4 · «Nina, el asistente», conversación (teléfono y laptop)
**Para:** cualquiera que prefiere preguntar. **Idea:** el chat **dentro de la web** (y el mismo bot en Telegram).

```
┌─────────────────────────┐
│ 💬 Pregúntale a Nina     │
│ 👤 ¿Puedo limpiar mi    │
│    chacra mañana en     │
│    Vicos? 🎤            │
│ 🔥 Mañana en Vicos:     │
│    🟢 hasta las 10 h,   │
│    🔴 de 12 a 17 h.     │
│    Termina antes de las │
│    10. ¿Quieres ideas   │
│    para no quemar el    │
│    rastrojo?            │
│ [Sí] [Ver mapa] [🔊]    │
│ ┌─────────────────────┐ │
│ │ Escribe o habla… 🎤 │ │
│ └─────────────────────┘ │
└─────────────────────────┘
```
- **Barandas:** el LLM **llama a una función** que entrega los números del modelo; no puede inventar horas ni niveles. Las ideas para no quemar salen de un texto fijo validado.
- **Voz:** botón de micrófono → transcripción (Whisper) → respuesta en texto y audio.
- **En la laptop:** un panel lateral de chat junto al mapa del Concepto 3 («muéstrame Marcará a las 14 h» mueve el mapa).

### Concepto 5 · «Patrulla», el brigadista y guardaparque (teléfono primero)
**Para:** Wilmer. **Idea:** una **lista de tareas** para la tarde roja, no un mapa complejo.

```
┌─────────────────────────┐
│ 🚒 Patrulla · Jue 17/07  │
│ Tarde roja: 12–17 h     │
│ 1 🔴 Qda. Ulta    viento ➚│
│   [✔ Iré] [📍 Llegué]    │
│ 2 🔴 Qda. Honda   ➚      │
│ 3 🟠 Qda. Ishinca ➚      │
│ [🗺 Ver en mapa]          │
│ [🔥 Hay fuego · foto]    │
│ Margen viento ±1.5 m/s  │
│ ⬇ Guardado sin señal ✔  │
└─────────────────────────┘
```
- **Funciona sin señal:** el plan se descarga en la mañana (la PWA lo guarda).
- Los registros («llegué», «sin novedad», foto) se **envían cuando vuelve la señal**.
- **En la laptop (el coordinador):** una tabla de brigadas con su estado y un mapa de cobertura.

---

## 2. Cómo se conectan (mapa de navegación)

```
                      ┌──────────────── WEB APP (una sola) ────────────────┐
 Telegram/WhatsApp ──▶│ Inicio: «¿Quién eres?»                              │
 (mensaje diario,     │  ├─ Vecino / agricultor → C1 Mi zona → C4 Nina      │
  link a la web)      │  ├─ Municipalidad (login) → C2 Parte del día        │
                      │  ├─ Brigada (login simple) → C5 Patrulla            │
                      │  └─ Explorar / COER / jurado → C3 Mapa vivo         │
                      └────────────────────────────────────────────────────┘
 Reportes «🔥 Hay fuego» (C1, C5) ──▶ aparecen en C2 y en C3
```

---

## 3. Reglas de diseño (sirven para teléfono y laptop)

| Regla | Por qué |
|---|---|
| **Color + palabra + ícono** (🔴 ROJO, nunca solo color) | Daltonismo y sol fuerte en el campo |
| **Una decisión por pantalla** en el teléfono | El usuario rural no explora: quiere la respuesta |
| **Botones grandes** (≥ 48 px) y texto ≥ 16 px | Manos ocupadas o con guantes; pantallas pequeñas |
| **Modo «pocos datos»:** primero texto, mapa a pedido; imágenes livianas | La señal en la puna es irregular [SUPUESTO] |
| **Funciona sin conexión** con el último pronóstico + «actualizado hace 3 h» | Honestidad y continuidad |
| **Español / quechua** con un interruptor visible, y audio | Inclusión; validar con hablantes |
| **Confianza visible** (●●○) en las vistas institucionales | Diferenciador; responde a las preguntas difíciles del jurado |
| **Lenguaje de riesgo, nunca de permiso** («el fuego se escapa fácil», no «puedes quemar») | Marco legal (ver `docs/producto/propuestas-incendios-arequipa.md` §2) |
| **Aviso de temporada** («fuera del periodo validado del modelo» en dic–abr) | El modelo se entrenó con feb–jun |
| **Modo oscuro** automático | Batería y uso nocturno |

---

## 4. Herramientas (solo virtuales)

| Opción | Qué es | A favor | En contra | ¿3 días? |
|---|---|---|---|---|
| **A · Streamlit** (Python) | Una web hecha solo en Python | Lo más rápido; ya tenemos todo en Python | En el teléfono se ve aceptable pero no «app»; sin modo offline | ✅ muy rápido |
| **B · FastAPI + HTML/JS + MapLibre/Leaflet (PWA)** | Backend en Python que sirve JSON; frontend web liviano | Se ve como app en el teléfono; offline; reusa el esqueleto de Qasa | Más trabajo de frontend | ✅ si se reusa Qasa |
| **C · Gradio** | Similar a Streamlit, orientado a demos de IA | Chat incluido (Concepto 4) | Poco control del diseño | ✅ |
| **D · Bot de Telegram** (`python-telegram-bot`) | El chat del Concepto 1/4 | Gratis y en vivo, sin aprobación | En Perú se usa más WhatsApp [SUPUESTO] | ✅ |
| **E · WhatsApp Cloud API** | El canal real | Es donde está la gente | Verificación y plantillas de Meta [POR VERIFICAR el plazo] | ⚠️ |

**Piezas comunes:** MapLibre o Leaflet (mapas 2D) · deck.gl (3D, solo en laptop) · Plotly o D3 (barra horaria y reloj) · `qrcode` (QR dentro del PDF y para compartir el enlace) · WeasyPrint (PDF del parte) · Whisper (voz → texto) · API de un LLM con *tool use* (Concepto 4) · APScheduler/cron (refresco cada 6 h) · Service Worker (modo sin conexión de la PWA).

**Arquitectura mínima:**
```
cron cada 6 h → gfs_forecast.py → modelo #24 → semáforo → pronostico.json (por celda y hora)
                                                              │
FastAPI:  /api/zona?lat&lon · /api/distritos · /api/parte · /api/reporte
                                                              │
Web PWA (teléfono/laptop)  ·  Bot de Telegram  ·  LLM (solo lee /api/zona)
```
Precalcular cada 6 h evita correr el modelo en cada visita, y la latencia en CPU del modelo completo **todavía no está medida**.

---

## 5. Qué construir primero (si se elige esta dirección)

| Prioridad | Pantalla | Por qué |
|---|---|---|
| P0 | **C1 «Mi zona hoy»** (teléfono) | Es el usuario y la decisión de la rúbrica (20 pts) |
| P0 | **C2 «Parte del día»** (laptop) con «Aprobar» (envío simulado) | El cliente que paga |
| P0 | **C3 con la cortina antes/después** (laptop) | La prueba visual del modelo para el jurado |
| P1 | Bot de Telegram con el mensaje diario + el enlace a C1 | Demo en vivo de punta a punta |
| P1 | Botón 🔊 con audio en quechua (frases grabadas) | Originalidad |
| P2 | C4 asistente con IA | El *wow*, si sobra tiempo |
| P2 | C5 patrulla + modo sin conexión | El tercer actor |

**Antes de todo:** el `predecir()` real con el modelo de Kaggle (hoy la app usa un relleno). Sin eso, ninguna pantalla cumple las bases.

---

## 6. Preguntas para decidir
1. ¿Herramienta: **Streamlit** (rápido) o **PWA reciclando Qasa** (se ve como app)?
2. ¿Qué conceptos entran: solo **C1 + C2 + C3**, o también C4 (IA) y C5 (patrulla)?
3. ¿Chat de demo en **Telegram**? ¿WhatsApp queda como «siguiente paso»?
4. ¿Quién valida el texto y el audio en quechua?
