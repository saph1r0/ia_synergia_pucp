# Propuestas de producto e interfaz · incendios · SynergIA

**Fecha:** 5-dic-2026 · **Rama:** `feat/soph123` · Diseño conceptual (sin código).
**Se basa en:** `docs/producto/analisis/producto_analisis_economico.md` (cifras económicas con fuente) y `docs/producto/usuarios-incendios-beneficio.md` (usuarios y la medición del semáforo).
**Convención:** las personas tienen **nombres ficticios** (arquetipos). [SUPUESTO] = por validar · [POR VERIFICAR] = dato no confirmado. Los nombres en quechua deben validarse con hablantes.

---

## 0. En una página

- **Nombre provisional:** **«Nina Willay»** («aviso del fuego», en quechua [POR VERIFICAR con hablantes]). Alternativas: «Q'oñi», «Ventana de Quema».
- **Idea:** el mismo modelo de Kaggle convierte el GFS en **humedad, temperatura y viento a 3 km por hora**. Con eso se arma un **semáforo de peligro de fuego**, que llega **a cada usuario por el canal que ya usa**: WhatsApp, voz, radio, un parte en PDF o un tablero.
- **Prueba de que el modelo importa** (medida, `docs/producto/usuarios-incendios-beneficio.md` §2): el GFS crudo detecta **0 %** de las horas rojas del WRF; nuestro modelo, **42.6 %**. Horas muy secas (RH < 30 %): 27 % frente a **64 %**.
- **Por qué vale la plata** (`producto_analisis_economico.md` §1.2 y §4.3):
  - Los incendios de 2024 costaron **US$ 57.9 M** en el Perú.
  - La prevención del SERFOR quedó en **S/ 2.7 M**: **~80 veces menos** que la pérdida.
  - El **95 %** de los incendios los causa el ser humano.
  - Avisar a **1 000 personas por WhatsApp toda la temporada cuesta ~S/ 16 000** y se paga evitando **2–3 de los 396** incendios de Áncash en 2024.
- **Regla de oro de la interfaz:** **cero apps que instalar** para el usuario rural. Todo entra por WhatsApp, un QR o la radio.

---

## 1. Pain points por usuario (qué le duele y por qué)

| Usuario | Pain points (dolores) | Causa de fondo | Dato que lo respalda |
|---|---|---|---|
| **Agricultor o ganadero que quema** («Don Teodoro», Marcará) | 1) No sabe **qué tarde** el fuego se le escapa. 2) Los avisos son regionales y en lenguaje técnico. 3) No tiene app ni datos de sobra; a veces lee poco o prefiere el quechua. 4) Teme multas, pero necesita limpiar su terreno. 5) Si se le escapa el fuego, pierde pastos, animales o su casa | El pronóstico gratuito aplana las quebradas; no hay un «calendario de quemas» en Perú | El GFS marca 0 % de las horas rojas; multas de 10 a 5 000 UIT; el 95 % de las causas son humanas |
| **Responsable de riesgo municipal** («Ing. Rosa», Carhuaz) | 1) Se entera del incendio cuando ya hay humo. 2) Pocas brigadas, poco combustible, poco perifoneo: **no sabe dónde ponerlos**. 3) Redactar el aviso le toma tiempo. 4) Debe **demostrar** que alertó (contraloría, prensa). 5) Presupuesto de prevención mínimo | Las alertas llegan por provincia; no hay herramienta para focalizar | La prevención del SERFOR se recortó a S/ 2.7 M; en 2026 hubo 224 incendios en Áncash (+24 %) |
| **Analista del COER Áncash** | 1) Ve focos satelitales: el fuego **ya existe**. 2) Junta los reportes a mano desde WhatsApp. 3) No puede pre-alertar con 1–3 días por distrito. 4) Las cifras de distintas fuentes no cuadran | El sistema está diseñado para responder, no para anticipar | 396 incendios en 2024 y cifras de cultivos que cambian entre notas |
| **Brigadista comunal o guardaparque** («Wilmer») | 1) Espera la llamada y llega tarde y lejos. 2) No sabe qué quebrada patrullar ni hacia dónde irá el fuego. 3) Señal de celular intermitente en la puna. 4) Nadie registra lo que hizo | Hay brigadas reactivas, sin información previa | SERFOR capacitó a 95 brigadistas en Áncash; el Parque Nacional Huascarán tiene queñuales expuestos |
| **Locutor de radio local** | 1) Recibe avisos genéricos y tarde. 2) No tiene tiempo de traducir ni adaptarlos | No hay contenido local listo para emitir | [SUPUESTO] |
| **Fiscalizador o aseguradora** (SERFOR/ATFFS, OEFA, SAC) | 1) No hay estación en el lugar del incendio o la helada. 2) La verificación en campo es cara y lenta | Pocas estaciones en la altura | El SAC verifica en campo; paga S/ 800–1 000 por ha |
| **SERNANP y operadores de turismo** | 1) El cierre de quebradas por incendio llega de improviso. 2) El turista no sabe si su ruta está en riesgo | Temporada alta = temporada de fuego (jul–ago) | 231 000–273 568 visitas al año; un turista gasta US$ 1 696 en Áncash |

---

## 2. Propuestas de producto por usuario (con interfaz)

### 2.1 Agricultor · «Nina Willay por WhatsApp», sin app
**Dolores que ataca:** 1, 2, 3 y 4.

**Cómo entra:** escanea un **QR** en un afiche (agencia agraria, municipalidad, feria, colegio o posta). El QR abre WhatsApp con el texto ya escrito: `HOLA MARCARÁ`. Queda suscrito a su zona sin escribir nada más. También puede **mandar su ubicación** (el pin de WhatsApp) para tener el pronóstico de su celda exacta de 3 km.

**Qué recibe cada tarde (18:00), solo en temporada seca:**
```
🔥 NINA WILLAY · Mañana jueves 17/07 · Quebrada Marcará
🟢 6–10 h   Aire húmedo, poco viento → momento más seguro
🟠 10–12 h  Se va secando
🔴 12–17 h  MUY SECO + VIENTO: un fuego se escapa fácil
👉 Si vas a trabajar tu terreno: termina antes de las 10.
   Mejor: incorpora el rastrojo o haz cortafuego.
Responde: 1 = audio en quechua · 2 = mapa · 3 = ¿por qué? · 4 = avisar fuego
```
- **Audio en quechua** (TTS) para quien prefiere escuchar.
- **«¿Por qué?»:** una explicación en lenguaje simple («la humedad baja al 20 % y el viento sube a 25 km/h»).
- **«Avisar fuego»:** manda una foto y la ubicación, y llega a la municipalidad. Así **el usuario también detecta** (cierra el ciclo).
- **Nunca dice «puedes quemar»:** habla de riesgo y de alternativas (por el marco legal; ver `docs/producto/propuestas-incendios-arequipa.md` §2).

**Por qué funciona:** usa la mañana, que es cuando el viento del modelo tiene menos error. Llega a quien no instala apps. El costo es ~S/ 16 por persona por temporada.

### 2.2 Municipalidad · «Parte del día» en un clic
**Dolores que ataca:** 2, 3 y 4.

**Interfaz web (escritorio y celular):**
```
┌─ NINA WILLAY · Municipalidad Provincial de Carhuaz ───────── Jue 17/07 ─┐
│ MAPA 3 km (celdas en rojo)   │  DISTRITOS EN RIESGO MAÑANA               │
│  ░░▓▓██  ← quebradas rojas   │  🔴 Marcará     12–17 h  (confianza media) │
│  ░▓▓██▓                      │  🔴 Anta        13–16 h  (confianza alta)  │
│  ░░▓▓░░  ➚ viento SO→NE      │  🟠 Shilla      14–16 h                    │
│                              │  🟢 Carhuaz     —                          │
├──────────────────────────────┴───────────────────────────────────────────┤
│ [✔ Aprobar y enviar]  → WhatsApp a 312 vecinos · guion de perifoneo ·    │
│                         PDF firmado con QR · grupo de brigadas            │
│ Historial: 14 alertas emitidas esta temporada (descargar)                 │
└───────────────────────────────────────────────────────────────────────────┘
```
- **Un botón «Aprobar y enviar»:** el humano decide y el sistema distribuye. Evita alertas automáticas sin control.
- **PDF del parte con QR de verificación:** quien escanea el QR ve el parte original. Es la **prueba** de que se alertó (dolor 4).
- **Guion de perifoneo** listo, en español y quechua.

### 2.3 COER Áncash · «Sala de anticipación»
**Dolores que ataca:** 1, 2 y 3.
- Un **ranking regional** de 0 a 72 h: distritos × horas rojas, con tendencia (sube o baja respecto a ayer).
- **Capa de confianza:** dónde y a qué hora el modelo se equivoca más (informe D10). Se muestra como un sombreado.
- **Capa externa** de focos satelitales (FIRMS) **sobre** nuestro semáforo, para responder «¿había alerta donde apareció el foco?».
- Los **reportes ciudadanos** de 2.1 llegan aquí ordenados (foto, hora, celda), en lugar de chats sueltos.
- **Resumen automático (IA)** a las 7:00: «3 provincias en rojo mañana; 2 reportes de humo anoche en Anta».

### 2.4 Brigadista o guardaparque · «Patrulla preventiva»
**Dolores que ataca:** 1, 2, 3 y 4.
- Un **mensaje con una imagen ligera** (se ve sin internet después de bajarla): las 5 quebradas más rojas con **flechas de viento** y el horario pico.
- **Botones:** `✔ Patrullaré` · `📍 Llegué` · `🔥 Hay fuego` · `✅ Sin novedad` → queda un registro de lo hecho (dolor 4) que el coordinador ve.
- **QR en el equipo** (mochila o batefuego): escanearlo registra «equipo desplegado en X».
- Aviso honesto: «el viento por la tarde tiene un margen de ±1.5 m/s».

### 2.5 Radio local · «Boletín listo para emitir»
- Cada tarde llega un **MP3 de 30 s** (español y quechua) y el texto, por WhatsApp o correo.
- Sin trabajo extra para el locutor; contenido local y útil.

### 2.6 Fiscalizador o aseguradora · «Caja negra del evento»
- Formulario: fecha, hora y punto (o un polígono). El sistema genera un **informe PDF** con humedad, temperatura y viento hora a hora, reconstruidos con el GFS histórico y **el mismo modelo**. Lleva un QR de verificación.
- Se usa para pre-verificar siniestros del SAC (heladas) o para el análisis de un incendio.
- Límite: emula al WRF; no es una medición oficial.

### 2.7 SERNANP y turismo · «Semáforo en la portada del Parque» (extra)
- Un **QR en la garita** o en las agencias de Huaraz muestra el semáforo de las quebradas (Llanganuco, Ishinca, Quilcayhuanca) para hoy y mañana.
- Valor: avisar antes al turista y a la agencia, y proteger el ingreso por turismo. Llega a otro público con el mismo motor.

---

## 3. Automatizaciones (el sistema trabaja solo; el humano aprueba lo sensible)

| # | Automatización | Disparador | Resultado |
|---|---|---|---|
| A1 | **Refrescar el pronóstico** | Cada 6 h (cuando sale el GFS) | Descarga con caché → modelo → semáforo de 0 a 72 h |
| A2 | **Mensaje diario** al agricultor | 18:00, **solo si** hay naranja o rojo mañana en su zona | Evita el cansancio de recibir alertas todos los días |
| A3 | **Pre-parte municipal** | 17:00 | Borrador listo; espera «Aprobar y enviar» |
| A4 | **Escalamiento** | Rojo en ≥ N distritos o 3 días rojos seguidos | Aviso al COER + resumen IA |
| A5 | **Cambio brusco** | El nuevo GFS sube una zona de verde a rojo | Mensaje de corrección («actualización: mañana ahora es ROJO») |
| A6 | **Cierre del ciclo** | Llega un reporte «🔥 Hay fuego» | Se ubica en su celda → alerta al municipio y a la brigada más cercana → queda en el registro del COER |
| A7 | **Aprendizaje** | Fin de semana | Cruza las alertas con los focos FIRMS y los reportes → tabla «¿acertamos?» para calibrar los umbrales |
| A8 | **Fuera de temporada** | Diciembre a abril (lluvias) | Silencio, o modo heladas; aviso «fuera del periodo validado del modelo» |
| A9 | **Salud del sistema** | Si falla la descarga | Avisa al equipo y usa el último pronóstico válido, marcado como «desactualizado» |

---

## 4. IA alrededor del modelo (con barandas)

La regla es: **el modelo pone los números; la IA solo los explica, los traduce o los ordena. Nunca los inventa ni los cambia.**

| Idea | Qué hace | Para quién | Baranda |
|---|---|---|---|
| **Redactor de avisos** (LLM) | Convierte el semáforo en un mensaje corto y amable, en español | Todos | Plantilla con campos fijos; el LLM no puede tocar horas ni niveles |
| **Traducción y voz en quechua** | Texto → quechua (variedad de Áncash) → audio TTS | Agricultor, radio | Validar con hablantes; glosario fijo de términos (fuego, viento, seco) |
| **Pregunta por nota de voz** | El agricultor manda un audio: «¿puedo trabajar mi chacra mañana en Vicos?» → STT → respuesta del semáforo | Agricultor | Si no entiende el lugar, pide la ubicación; no adivina |
| **«¿Por qué está rojo?»** | Explica con las variables del modelo en lenguaje simple | Agricultor, municipio | Usa solo los valores del modelo |
| **Clasificador de fotos de reporte** | Detecta humo o fuego en la foto para priorizarla en el COER | COER | Un humano confirma; no descarta reportes automáticamente |
| **Resumen diario del COER** | Junta el semáforo, los reportes y los focos en 5 líneas | COER | Con el enlace a los datos crudos |
| **Asistente de informe** | Redacta la «caja negra» del evento | Fiscalizador o seguro | Disclaimer fijo: «emulación, no medición» |

---

## 5. Usos del QR (barato, físico, sin fricción)

1. **Afiche de suscripción** (agencias agrarias, municipios, ferias, postas, colegios): abre WhatsApp con `HOLA <distrito>`.
2. **QR de verificación en el parte municipal y en la caja negra:** prueba de autenticidad y de que se alertó.
3. **QR en el equipo de la brigada:** registra el despliegue.
4. **QR en la garita del Parque Nacional Huascarán:** semáforo para turistas y agencias.
5. **QR en la boleta de la junta de riego o en el carnet comunal** [SUPUESTO]: llega a cada productor que paga su tarifa de agua.
6. **QR en la radio** (para publicar en sus redes): «suscríbete al aviso».

---

## 6. Top de usuarios (ranking)

Criterios (1–5): **Dolor** (qué tan fuerte) · **Beneficio** del modelo (usa lo que el modelo hace bien) · **Paga** · **Demo** (qué tan fácil es mostrarlo en el video) · **Escala** (a cuántos llega).

| # | Usuario | Dolor | Beneficio | Paga | Demo | Escala | Total | Rol en el pitch |
|---|---|---|---|---|---|---|---|---|
| 1 | **Responsable de riesgo municipal** | 5 | 5 | 5 | 5 | 4 | **24** | **Cliente que paga** |
| 2 | **Agricultor o ganadero que quema** | 5 | 5 | 1 | 5 | 5 | **21** | **La historia humana (ancla)** |
| 3 | Brigadista comunal o guardaparque | 4 | 4 | 2 | 5 | 3 | 18 | Usuario operativo |
| 4 | COER Áncash | 4 | 4 | 4 | 3 | 3 | 18 | Escala regional |
| 5 | Radio local (canal) | 3 | 3 | 1 | 5 | 5 | 17 | Canal sin internet |
| 6 | Fiscalizador o aseguradora | 3 | 4 | 4 | 4 | 2 | 17 | Ingreso B2B, módulo extra |
| 7 | SERNANP y turismo | 3 | 3 | 3 | 4 | 3 | 16 | Extensión |
| — | Bomberos en pleno incendio | 5 | 1 | 3 | 2 | 2 | 13 | **Evitar** (viento débil de tarde) |

**Lectura:** la dupla ganadora es **Ing. Rosa paga + Don Teodoro recibe**, con la brigada como tercer actor que cierra el ciclo.

---

## 7. Top de funciones (impacto frente a esfuerzo, para el 8-dic)

| Prioridad | Función | Impacto | Esfuerzo | ¿Cabe en 3 días? |
|---|---|---|---|---|
| **P0** | `predecir()` real con el modelo de Kaggle + semáforo FFWI por celda y hora | Filtro previo y 15 pts | Medio | **Obligatorio** |
| **P0** | Mensaje diario del agricultor (texto, formato del §2.1) | Valor al usuario | Bajo | ✅ |
| **P0** | Parte municipal con mapa + lista de distritos + «Aprobar y enviar» (aunque el envío sea simulado) | Cliente que paga | Medio | ✅ |
| **P0** | Modo fecha histórica (julio de 2024) para la demo | Diciembre no tiene fuego | Bajo | ✅ |
| P1 | QR de suscripción → WhatsApp (`wa.me/<número>?text=HOLA%20MARCARÁ`) | Cero fricción, muy visual | **Muy bajo** | ✅ |
| P1 | Audio en quechua (TTS) de un mensaje | Originalidad | Bajo–medio | ✅ (validar 1 frase con un hablante) |
| P1 | Capa de confianza (error por zona y hora) | Honestidad en Q&A | Bajo | ✅ |
| P1 | Redactor LLM con barandas | Pulido | Bajo | ✅ |
| P2 | Bot de WhatsApp real (Cloud API) | Real de punta a punta | Medio–alto | ⚠️ (las plantillas de Meta requieren aprobación; usar un número de prueba) |
| P2 | «Avisar fuego» con foto → COER | Cierra el ciclo | Medio | ⚠️ |
| P3 | Caja negra PDF con QR, tablero COER, nota de voz STT, clasificador de fotos | Escala | Medio–alto | ❌ (roadmap) |

---

## 8. Números del negocio (de `producto_analisis_economico.md` §4)

| Concepto | Cifra | Nota |
|---|---|---|
| WhatsApp de utilidad, Perú | US$ 0.0345 por mensaje | Confirmar con Meta |
| 1 persona × 120 días | ≈ S/ 16 por temporada | SMS ≈ S/ 113 |
| 1 000 destinatarios × 120 días | ≈ **S/ 15 700 al año** | Brigadistas, tenientes gobernadores, juntas y agencias |
| Pérdida medible en Áncash 2024 (cota inferior) | S/ 2.1–3.0 M | 4 vidas (VEV del MEF) + 57 ha de cultivos |
| **Punto de equilibrio** | Evitar **2–3 incendios de 396** | Estimación propia, con supuestos |
| Brecha pérdida/prevención | ~80× | US$ 57.9 M frente a S/ 2.7 M |

**Modelo de cobro propuesto [SUPUESTO]:**
- Gratis para el agricultor.
- **Suscripción municipal** por distrito y temporada, más un **convenio con el GORE/COER** para toda la región.
- **Informes por evento** para seguros o fiscalización.
- **Licencia de método** a otras regiones (Arequipa: requiere un WRF propio).

---

## 9. Guion de demo para el video (≤ 5 min)

1. **Gancho (15 s):** «En 2024, el pronóstico gratuito no le habría dado ni una sola alerta roja a un agricultor de Carhuaz».
2. **Problema (30 s):** 396 incendios en Áncash, el 95 % por quema, y la prevención recortada 80 veces por debajo de la pérdida.
3. **Antes y después (30 s):** la celda de 27 km «gris» frente al mapa de 3 km con las quebradas rojas a las 14 h.
4. **Demo (2 min):** fecha de julio de 2024 → la Ing. Rosa ve los distritos en rojo → «Aprobar y enviar» → el celular de Don Teodoro recibe el mensaje y el audio en quechua → el brigadista recibe el mapa con flechas de viento.
5. **Hoy en vivo (30 s):** la misma corrida con el GFS de hoy (diciembre: «fuera de temporada», con honestidad).
6. **Escala (30 s):** el QR en la agencia agraria, el costo de S/ 16 por persona, y Arequipa como siguiente región (con un WRF propio).
7. **Cierre (15 s):** límites y el siguiente paso (piloto con un distrito).

---

## 10. Riesgos de esta propuesta y mitigación
| Riesgo | Mitigación |
|---|---|
| WhatsApp Business API: verificación y plantillas aprobadas por Meta (toma días) | Para el demo, número de prueba de Cloud API o envío simulado y grabado. El QR `wa.me` funciona sin API |
| Leerse como «permiso para quemar» | Lenguaje de riesgo + alternativas; validar con SERFOR |
| Falsas alarmas (39 % de rojos falsos en la prueba) → la gente deja de creer | A2 (solo avisar si hay riesgo); mostrar la confianza; calibrar los umbrales (A7) |
| Quechua mal traducido | Glosario fijo + validación con un hablante antes del video |
| Datos personales (teléfono, ubicación) | Pedir solo el distrito; la ubicación es opcional; no compartir con terceros |
| Licencia no comercial de Open-Meteo | Para la venta: plan comercial o el GFS de NOAA |
| Viento débil por la tarde | Recomendar la mañana; nunca usarlo para decisiones de combate en vivo |

---

## 11. Preguntas para decidir el `docs/producto/plan.md`
1. ¿Confirmamos la dupla **municipalidad (paga) + agricultor (historia)**?
2. ¿Nombre: «Nina Willay», «Q'oñi» u otro? ¿Quién valida el quechua?
3. ¿WhatsApp real (Cloud API, número de prueba) o simulado en la demo?
4. ¿Reciclamos la interfaz web de Qasa (`feat/downscaling-pipeline`) para el parte municipal?
5. ¿Quién hace el P0 «`predecir()` real», que hoy bloquea todo?
