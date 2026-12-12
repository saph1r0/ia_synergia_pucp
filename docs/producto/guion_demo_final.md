# Guion de la demo en vivo · Final del 12-dic (3 minutos)

> **Quién:** Angelo, con la pantalla compartida. **Duración:** 3:00. **Orden:** primero la municipalidad (Ing. Rosa), luego el agricultor (Don Teodoro), y al final la propuesta de valor.
> **Tono:** frases cortas, pausas largas, una idea por frase. Las limitaciones no se esconden: se **muestran en pantalla** y se convierten en la razón para trabajar con la municipalidad.
> **Regla:** los números del modelo se **leen de la pantalla**, nunca de memoria. Las demás cifras tienen su fuente al final.
> Leyenda: 🖥️ en pantalla · 👆 lo que haces · 🎤 lo que dices.

---

## 0. Diez minutos antes

- [ ] **Reinicia el servidor del puerto 8000.** Al arrancar calcula solo el pronóstico de mañana con el GFS real.
- [ ] **Abre una ventana de incógnito** en `localhost:8000/parte`. Si ensayaste firmando en tu navegador normal, el Parte dirá «ya firmado».
- [ ] En el Parte, elige **Teléfono** arriba a la derecha. En incógnito abre en Laptop.
- [ ] Tu celular: en el **grupo de Telegram «Nina Willay»**, con el **sonido activado** y el brillo al máximo.
- [ ] La laptop conectada a **los datos de tu celular**, no al Wi-Fi del auditorio.
- [ ] Zoom del navegador al 110–125 % para que se lea desde el fondo de la sala.

---

## 1. El guion

### Acto 1 · La municipalidad (0:00 – 2:20)

**0:00 · La apertura**
🖥️ El Parte en el teléfono: pantalla bloqueada, con la notificación «Tu parte del domingo… está listo».
🎤 «Son las cinco de la tarde en Carhuaz.
La ingeniera Rosa, de Gestión del Riesgo, no abre un modelo del clima.
No abre un mapa de cuarenta capas.
*(pausa)* Le llega esto.»
👆 Tocas la notificación.

**0:12 · La oficina, y la primera honestidad**
👆 Enciendes **Pantalla completa** (abajo a la derecha).
🖥️ La franja «Fuera de temporada».
🎤 «En la oficina, la misma herramienta, en grande.
Y lo primero que ven es una advertencia: es diciembre, temporada de lluvias, y el modelo aprendió con datos de febrero a junio.
La app lo dice antes que yo.»

**0:25 · El pronóstico en vivo**
👆 Pulsas **«Pedir el pronóstico en vivo»** (el botón naranja).
🎤 «Esto es en vivo.
Ahora mismo descargamos el pronóstico global de Open-Meteo: más de doscientas consultas.
Y nuestro modelo lo baja a cuadros de tres kilómetros sobre el Callejón de Huaylas.
Para el pronóstico global, Marcará y Yungay son el mismo borrón.
Para nosotros, cada quebrada tiene su número.»
*Si todavía carga:* «Este cálculo corre solo, todos los días a las cinco de la tarde. La ingeniera no tiene que pulsar nada; hoy lo pulso yo para que lo vean.»

> Tarda unos 25 a 40 s (log del repo, ver fuentes). Si hubo un cálculo hace menos de una hora, sale al instante; en ese caso solo di «ya estaba calculado de hace unos minutos» y sigue.

**0:55 · El veredicto**
🖥️ «Toca avisar a Marcará, Carhuaz y Yungay.»
🎤 «Una sola frase: a quién avisar, a qué hora y por qué.»
👆 Señalas «Lo más fuerte: …» y **lees en voz alta la humedad y el viento que muestre**.

**1:05 · La limitación más importante**
🖥️ La franja «Esta semana el parte pide avisar **N de N** días».
🎤 «Y aquí está nuestra limitación más importante.
Esta semana, la app pide avisar *(lees la cifra)* días.
Usamos umbrales de peligro de Estados Unidos, todavía sin calibrar para Áncash.
Y un aviso diario deja de creerse.
Calibrarlo exige el registro de incendios por distrito. Y ese registro lo tiene la municipalidad.»

**1:20 · El mensaje: editable, pero con una regla**
👆 En el mensaje escribes **«puedes quemar»**.
🖥️ El botón se bloquea: «El texto no puede pedir ni permitir quemar».
🎤 «La oficina puede cambiar todo el texto, menos una cosa: Nina Willay nunca da permiso para quemar. Ni siquiera si lo escribe la oficina.»
👆 Lo borras. Pulsas **«Pasar también a quechua»** y luego **«Pasar a quechua»**.
🎤 «Y con un toque, el mismo mensaje en quechua.
Es Google Traductor. Y Google traduce un quechua del sur, no el de Huaylas.
Por eso la pantalla dice "por validar". Esa validación la tiene que hacer un hablante de la zona.»

> ⚠️ Escribe **«puedes quemar»**, en singular. «Pueden quemar», en plural, **no** se bloquea; es un hueco conocido de la regla.

**1:40 · Firmar: el momento fuerte**
👆 Pulsas **«Firmar y enviar»**; en la ventana de revisión, otra vez **«Firmar y enviar»**. Si ahí dice «(simulado)», el bot no está configurado: revisa el `.env` antes de empezar.
🖥️ El teléfono de Don Teodoro con tres notificaciones: Telegram «envío real», WhatsApp y SMS «simulado».
👆 Cuando suene tu celular, **lo levantas hacia el jurado**.
🎤 «Firmo.
*(suena)* Esto no es una animación.
*(pausa)* Acaba de llegar.»

**1:55 · Por qué WhatsApp y SMS dicen «simulado»**
🎤 «¿Por qué WhatsApp y SMS dicen "simulado"? Porque no son gratis.
Para escribirle primero a alguien, WhatsApp exige una plantilla aprobada por Meta y cobra cada mensaje: unos tres centavos de dólar. Un SMS cuesta unos veinticinco.
Avisar a mil agricultores por WhatsApp, toda la temporada, son unos quince mil soles.
Para cinco estudiantes es imposible.
Para una municipalidad, se paga evitando dos o tres incendios.
Telegram es gratis, y por eso hoy es nuestro canal real.»

### Acto 2 · El agricultor (2:20 – 2:52)

**2:20 · Don Teodoro**
👆 En el teléfono dibujado, tocas la notificación de Telegram. Se abre **Mi zona** en el teléfono.
🖥️ «TARDE PELIGROSA · 1 y 4 p. m.», o las horas que salgan ese día.
🎤 «Ahora, del otro lado.
Don Teodoro quema su rastrojo en Marcará, de julio a octubre.
Necesita tres cosas: si mañana es peligroso, a qué hora, y qué hacer en su lugar.
Fíjense en el idioma: no le decimos "no quemes"; le decimos "a esas horas, el fuego se escapa fácil".
Y siempre le damos una salida: incorporar el rastrojo a la tierra, limpiar un cortafuego.»
👆 Mientras hablas, bajas despacio hasta «Qué hacer».

**2:40 · Y una cosa más…**
👆 Bajas hasta la tarjeta azul con el QR de Telegram.
🎤 «Y una cosa más.
*(pausa)* Saquen su celular. Escaneen esto.
*(dos segundos)* Acaban de entrar al grupo donde llega el aviso. Como Don Teodoro: sin registrarse y sin contraseña.»

### Cierre · La propuesta de valor (2:52 – 3:00)

🎤 «La tarde anterior, la municipalidad firma con un clic. Y el agricultor sabe a qué hora el fuego se le escapa, en su idioma.
Lo que todavía nos falta, que es calibrar, validar el quechua y pagar los canales, lo hacemos con la municipalidad.
No sin ella.»

---

## 2. Si algo falla

| Pasa esto | Haz esto |
|---|---|
| «Pedir el pronóstico en vivo» da error | No te detengas. El servidor ya calculó el de mañana al arrancar. Di: «Lo calculó solo al arrancar; también lo hace cada día a las cinco de la tarde». Sigue con el parte que está en pantalla. |
| Telegram no suena | Señala el teléfono dibujado: «El envío queda registrado en el historial firmado». Sigue; no esperes en silencio. |
| Algo se congela | Recarga con Ctrl+Shift+R. Lo firmado queda guardado. |
| Te quedas sin tiempo | Corta en este orden: (1) «Qué hacer», que basta con decirlo; (2) la explicación del quechua, en una frase; (3) la limitación de 1:05. **No cortes el bloque de 1:55**: es el argumento de venta. |

> No toques el enlace dentro del mensaje de Telegram en tu celular real: apunta a `localhost` y no abre en el teléfono. La pantalla del agricultor se muestra desde la laptop.

## 3. Preguntas probables del jurado (respuestas de 15 s)

- **«¿Cuánto acierta?»**
  «En junio de 2024, en Marcará, el pronóstico global solo detectaba **0 %** de las tardes peligrosas; con nuestro modelo, el **65.4 %**. El aviso de dos niveles acierta en el **86.2 %** de las lecturas de quema.»
  Y siempre lo honesto: «Es junio, no el pico de la temporada, y lo comparamos contra una simulación de alta resolución, no contra incendios reales.»
  ⚠️ Esas cifras se midieron con el miembro **t3c**. Desde el 8-dic, `main` corre **rht + vesp**, los miembros de las finales, y su evaluación por zona **no se rehízo** (`experiments/logs/p2_zonas_piloto.txt` dice «OOF t3c»). Si preguntan, di: «medido con la versión anterior del núcleo, con la misma receta».
- **«¿Por qué avisa todos los días?»**
  «Por los umbrales de Estados Unidos sin calibrar. Es el primer trabajo con la municipalidad: su registro de incendios.»
- **«¿Sirve para Arequipa?»**
  «Hoy no. El modelo solo existe para este pedazo de Áncash. Para llevarlo a Arequipa hace falta entrenarlo con una simulación de esa región. Arequipa es el mercado de expansión.»
- **«¿Por qué no usan la alerta del celular del Estado?»**
  «SISMATE la opera el Ministerio de Transportes y Comunicaciones (MTC) y solo se usa con un convenio con el Estado. Es la cuarta puerta que se abre con la municipalidad.»
- **«¿Y si el agricultor no tiene internet?»**
  «Por eso el Parte trae una versión SMS y un guion de perifoneo para la radio o el altavoz de la comunidad.»

## 4. Fuentes de las cifras

| Cifra | Fuente |
|---|---|
| 0 % → 65.4 % de tardes peligrosas detectadas y 86.2 % de aviso correcto (Marcará, junio de 2024, contra el WRF) | `experiments/logs/p2_zonas_piloto.txt` |
| El modelo aprendió con datos de febrero a junio | `CLAUDE.md` §4 |
| Unas 221 consultas a Open-Meteo por cálculo | `CLAUDE.md` §4 |
| Pronóstico en vivo: 26 a 39 s, casi todo en la descarga del GFS; se reutiliza si tiene menos de 1 h | `docs/producto/plan_integracion_react.md` (P0-2 y H11) |
| Cálculo automático al arrancar y cada día a las 17:00 | `docs/producto/plan_integracion_react.md` (H14) |
| WhatsApp exige plantilla aprobada para escribir primero | `docs/producto/plan_integracion_react.md` §2 (página de precios de Meta) |
| WhatsApp a US$ 0.0345 por mensaje en Perú | `docs/producto/analisis/producto_analisis_economico.md` §4.1, que cita a SleekFlow **[POR VERIFICAR en la tabla de Meta]**; otra fuente daba US$ 0.023 |
| SMS a unos US$ 0.25 por mensaje | Mismo §4.1 (tarifa de Twilio citada por Close; varía según el operador) |
| Unos S/ 15 700 por temporada para 1 000 personas | Mismo documento, §4.3 (120 días a S/ 3.8 por dólar) |
| Se paga evitando 2 o 3 de los 396 incendios de Áncash en 2024 | Mismo documento (estimación del equipo) |
| SISMATE requiere convenio con el Estado | Mismo §4.1 |
| Google traduce un quechua del sur, no el de Huaylas | `app/plantillas/runasimi.json` (campo `estado`) |
