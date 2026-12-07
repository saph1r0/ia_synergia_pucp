# Usuarios de incendios · ¿cómo se benefician de nuestro modelo?

**Fecha:** 5-dic-2026 · **Rama:** `feat/soph123` · Investigación, sin código nuevo.
**Pregunta:** si alguien recibe nuestro pronóstico, ¿qué gana en la práctica, frente a lo que ya tiene hoy?
**Convención:** las personas tienen **nombres ficticios** (son arquetipos, no entrevistas). [SUPUESTO] = hipótesis por validar.

---

## 1. La idea en una frase
Hoy, el pronóstico gratuito (GFS) da **una sola cifra para un cuadro de 27 km**: mezcla el valle, la ladera y la puna. Nuestro modelo baja eso a **cuadros de 3 km, hora por hora**, y así **aparecen las tardes secas y ventosas de cada quebrada**, que es cuando un fuego de quema se escapa. El usuario no ve «un mapa del clima»: ve **«mañana, en tu zona, entre las 12 y las 17 h, el fuego se descontrola fácil»**.

```
GFS 27 km (Open-Meteo)  →  NUESTRO MODELO (3 km, cada hora)  →  índice de peligro de fuego (FFWI)  →  semáforo por zona y hora  →  mensaje / parte / tablero
   "una cifra para todo el valle"      RH, T, viento por quebrada            humedad + temperatura + viento        verde / ámbar / rojo              lo que decide la persona
```

---

## 2. La evidencia: ¿cambia la decisión? (medido hoy, no supuesto)

Corrí el análisis que ya existía en el repo (`experiments/p1_decision_quema.py`) con las predicciones fuera de fold del miembro **t3c** del modelo, en **junio de 2024** (232 horas × 2 450 celdas = 568 400 casos). La referencia es el **WRF** (el modelo físico de 3 km). El semáforo usa el índice de Fosberg (FFWI): verde < 20, ámbar 20–40, rojo ≥ 40 (**umbrales ilustrativos, por calibrar**). Log: `experiments/logs/p1_decision_quema_f_t3c.txt`.

| Qué medimos | GFS crudo (lo que usa cualquier app) | GFS + corrección simple | **Nuestro modelo** |
|---|---|---|---|
| Horas **rojas** del WRF que detecta | **0.0 %** | 1.3 % | **42.6 %** |
| Rojos falsos (falsas alarmas) | 0 % (nunca marca rojo) | 70.8 % | 39.4 % |
| Horas de peligro (no verdes) del WRF que detecta | 3.5 % | 27.8 % | **68.1 %** |
| Horas críticas con **RH < 30 %** detectadas | 27.2 % | 20.6 % | **64.2 %** |
| Semáforo igual al WRF en las **horas de quema (10–16 h de Lima)** | 73.0 % | 77.9 % | **85.0 %** |
| Error del índice (RMSE del FFWI) | 10.6 | 8.4 | **5.8** |
| El semáforo del modelo **corrige** al GFS / lo **empeora** | — | — | 8.7 % / 2.9 % de los casos |

**Lectura simple:** con el pronóstico gratuito, **nadie recibiría nunca una alerta roja**: el GFS «aplana» las tardes secas de las quebradas. Nuestro modelo encuentra **casi la mitad** de esas horas rojas y **dos de cada tres** horas muy secas. **Ese es el beneficio central para todos los usuarios de abajo.**

**Límites honestos de esta prueba:**
- Compara contra el WRF (una simulación), **no** contra incendios reales ni estaciones.
- Usa un solo miembro (t3c), no la mezcla completa #24 (que es mejor en score).
- Es junio, no el pico de incendios (jul–sep).
- Los umbrales son de EE. UU.
- Todavía hay **39 % de rojos falsos**: el mensaje debe decir «riesgo alto», no «habrá incendio».

**Siguiente prueba:** cruzar el semáforo de julio de 2024 con las fechas y los lugares de incendios reportados en Áncash.

---

## 3. Los usuarios, uno por uno

Formato: **situación hoy → qué recibe → qué decide distinto → beneficio → cómo se mide → límite → quién paga**.

### 3.1 El agricultor o ganadero que quema · «Don Teodoro», papa y pastos en Marcará (Carhuaz) · *usuario final*
- **Hoy:** quema rastrojo o pasto para preparar la tierra en jul–sep, «cuando hay tiempo», a menudo al mediodía. Si recibe algo, es un aviso regional («sierra norte: incremento de viento») que no dice nada de su chacra.
- **Qué recibe:** un mensaje corto la tarde anterior (WhatsApp, voz o radio), por ejemplo: *«Mañana en las quebradas de Marcará: el aire está muy seco y el viento sube desde las 12. Si vas a trabajar tu terreno, termina antes de las 10. Hoy es día ROJO por la tarde: un fuego se escapa fácil.»*
- **Qué decide distinto:** no quema esa tarde, adelanta la tarea a la mañana o usa una alternativa (incorporar el rastrojo o hacer cortafuego).
- **Beneficio:** evita perder pastos, cultivos, animales o la casa, y evita multas (la quema que se escapa es una infracción; ver `docs/producto/propuestas-incendios-arequipa.md` §2). **Por qué el modelo y no otra app:** el GFS nunca le habría marcado rojo (tabla del §2).
- **Cómo se mide:** % de días rojos en que no quemó (encuesta en un piloto) e incendios por quema en los distritos piloto frente al año anterior.
- **Límite:** es un cambio de conducta (el mensaje solo no basta: necesita a la autoridad o a la comunidad detrás). No hay que presentarlo como «permiso para quemar».
- **Paga:** no. Lo financia el municipio o el Estado.

### 3.2 El responsable de gestión de riesgo de la municipalidad · «Ing. Rosa», Municipalidad Provincial de Carhuaz · *usuario institucional que paga*
- **Hoy:** recibe avisos del SENAMHI por región y reacciona cuando el incendio ya empezó. No sabe **qué distrito ni qué día** reforzar.
- **Qué recibe:** un parte diario: «Mañana: 3 distritos en rojo de 12 a 17 h (lista)», con un mapa y un texto listo para perifoneo y WhatsApp.
- **Qué decide distinto:** emite el aviso o la restricción solo donde y cuando toca, manda el perifoneo a esos centros poblados y avisa a las brigadas.
- **Beneficio:** **focaliza** recursos escasos (personal, combustible, perifoneo) en lugar de campañas genéricas, y documenta que alertó (respaldo ante la ciudadanía y la contraloría) [SUPUESTO].
- **Cómo se mide:** horas de anticipación de las alertas e incendios en los distritos alertados frente a los no alertados.
- **Límite:** depende de que lea el parte a diario. El ciclo de compra público es lento.
- **Paga:** **sí** (convenio o suscripción, con el presupuesto de gestión de riesgo) [POR VERIFICAR la partida].

### 3.3 El analista del COER Áncash · *coordinador regional*
- **Hoy:** consolida reportes y focos de calor satelitales (el fuego **ya existe**).
- **Qué recibe:** un tablero regional con un ranking de provincias y distritos por horas rojas de 0 a 72 h, más la capa de confianza (dónde el modelo se equivoca más).
- **Qué decide distinto:** pre-alerta a las municipalidades, pide apoyo antes del pico y prioriza dónde mirar los focos de calor.
- **Beneficio:** pasa de **reactivo a anticipado**, con un costo casi nulo (el mismo mapa sirve para toda la región).
- **Límite:** solo cubre el dominio del modelo (Callejón de Huaylas, Cordillera Negra y parte oriental), no todo Áncash.
- **Paga:** sí (Gobierno Regional), vía convenio.

### 3.4 El brigadista comunal o guardaparque · «Wilmer», brigada comunal capacitada por SERFOR / guardaparque del Parque Nacional Huascarán
- **Hoy:** espera la llamada para ir a apagar, sin equipo y lejos.
- **Qué recibe:** «Mañana: 5 quebradas de mayor riesgo y la hora pico, más la **dirección del viento**» (hacia dónde iría el fuego).
- **Qué decide distinto:** patrulla esas quebradas esa tarde y deja herramientas o agua cerca. En el Parque, vigila los bosques de queñual (*Polylepis*) expuestos.
- **Beneficio:** llega en minutos y no en horas: un fuego pequeño se apaga con poco.
- **Límite:** el **viento es la variable más débil** del modelo; hay que mostrar el margen de error.
- **Paga:** indirecto (SERFOR, SERNANP).

### 3.5 El locutor de la radio local · *canal, no usuario final*
- **Hoy:** lee avisos generales cuando le llegan.
- **Qué recibe:** un guion de 30 s (y audio) en español y quechua, cada tarde, por zona.
- **Beneficio:** contenido útil y local para su audiencia, y llega a quien no tiene datos móviles.
- **Límite:** el quechua hay que validarlo con hablantes. El LLM solo redacta, **no cambia los números**.

### 3.6 El fiscalizador o perito · SERFOR/ATFFS, OEFA, aseguradora · *después del incendio*
- **Hoy:** no tiene datos meteorológicos del lugar exacto (no hay estación).
- **Qué recibe:** la «caja negra» del día: humedad, temperatura y viento hora por hora en las celdas del incendio, reconstruidos con el GFS histórico y **el mismo modelo**.
- **Beneficio:** evidencia de si se quemó en condiciones extremas, para sancionar, evaluar un siniestro o aprender.
- **Límite:** emula al WRF; no es una medición oficial.
- **Paga:** sí, por informe (B2B o B2G).

### 3.7 Usuarios donde el beneficio es **débil** (no usar como ancla)
- **Bomberos en pleno incendio (dirección del frente en tiempo real):** el viento de la tarde es lo peor del modelo y la decisión es de vida o muerte.
- **Diresa (humo sobre Huaraz):** no tenemos PM2.5 y la evidencia del problema es poca.

---

## 4. Comparación rápida: ¿quién gana más?

| Usuario | Beneficio directo | ¿Usa lo fuerte del modelo? | Facilidad de demo | ¿Paga? | Recomendación |
|---|---|---|---|---|---|
| Agricultor que quema | Alto (evita el incendio) | Sí: RH, T y viento de la mañana | Alta (mensaje) | No | **Ancla humana del pitch** |
| Municipalidad (riesgo) | Alto (focaliza) | Sí | Alta (parte por distrito) | **Sí** | **Cliente que paga** |
| COER Áncash | Medio–alto | Sí | Media (tablero) | Sí | Escala regional |
| Brigadista / guardaparque | Alto (llega antes) | Parcial (viento) | Alta | Indirecto | Buen segundo usuario |
| Radio local | Canal | — | Alta | No | Canal del agricultor |
| Fiscalizador / seguro | Medio | Sí (T, RH) | Alta (modo histórico) | Sí | Módulo extra |
| Bomberos en el incendio | Bajo / riesgoso | No (viento de la tarde) | Baja | — | Evitar |

**Propuesta para discutir:** la historia del pitch es **Don Teodoro** (agricultor), quien paga es **la Ing. Rosa** (municipalidad), y el canal es la **radio o WhatsApp**. La prueba central es la tabla del §2: *«con el pronóstico gratuito, cero alertas rojas; con el nuestro, casi la mitad»*.

---

## 5. ¿Y en Arequipa?
Son los mismos arquetipos: el agricultor de Caylloma o La Unión, el COER Arequipa, la brigada voluntaria de Caylloma y los guardaparques de Salinas y Aguada Blanca (ver `docs/producto/propuestas-incendios-arequipa.md` §3). **Pero hoy el modelo no cubre Arequipa**: para darles este beneficio hace falta un WRF de esa región para reentrenar. En Arequipa el mensaje debe ser de **riesgo y alternativas** (la ordenanza regional apunta a la prohibición de quemar rastrojos) [POR VERIFICAR la vigencia].
