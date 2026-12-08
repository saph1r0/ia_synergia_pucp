# docs/producto/plan_integracion_react.md · Nina Willay · el backend de `app/` en el front en React

**Rama:** `feat/reestructuracion-react` · **Creado:** 8-dic-2026 · **Cierre de entregables:** 8-dic-2026, 23:59 (Lima)
**Parte de:** `docs/producto/plan.md` §7, fases 4 (construcción) y 5 (despliegue), y `docs/producto/acceptance.md`.

> El front en React (`front/`) es una copia de `prototipo/` hecha con React y Vite (Vite es la herramienta que compila el código a archivos estáticos). Lee la misma API que `prototipo/` (`front/src/lib/nw.js` copia a `prototipo/comun.js`). Este plan dice qué falta para que use **todo** el backend y cómo se despliega.

## 1. Decisiones del 8-dic

| Decisión | Qué se hizo | Evidencia |
|---|---|---|
| **React es el front del pitch, en `/`** | `prototipo/` pasa a `/v1/`. Las direcciones viejas siguen funcionando: `/agricultor.html` abre `/mi-zona`, `/municipalidad.html` abre `/parte`, `/mapa.html` abre `/mapa`, y `/v2/…` redirige a `/…`. Si `front/dist` no está compilado, `/` sirve `prototipo/` | `app/api.py`, `front/vite.config.js` (`base: "/"`), `experiments/logs/front_react_raiz.txt` |
| **Sin Supabase para el 8-dic** | El despliegue usa SQLite (`app/salidas/nina.sqlite`). No hace falta pantalla de inicio de sesión | `app/almacen.py` (sin `SUPABASE_URL`, usa SQLite) |
| **Los dos avisos de base van en el repo** | `aviso_2024-07-15.json` y `aviso_2024-07-29.json` se regeneraron con GFS real y el núcleo t3c, y se guardaron con `git add -f`, porque `app/salidas/` está en `.gitignore`. Dan **la misma señal** que las corridas anteriores | `experiments/logs/producto_2024-07-15_semilla.txt`, `producto_2024-07-29_semilla.txt`, `front_react_raiz.txt` |
| **El canal real sigue siendo Telegram** | WhatsApp y SMS no son gratis para este uso (ver §2). En el front siguen como canales simulados | `docs/producto/plan.md` §4 F4 |

## 2. Por qué el canal sigue en Telegram

Regla del equipo: pasar a SMS o WhatsApp **solo si es gratis**; si no, quedarse en Telegram.

- **WhatsApp (Cloud API de Meta).** El aviso de las 18:00 le llega al agricultor sin que él haya escrito antes. Para eso, Meta exige una **plantilla** aprobada (un texto modelo revisado por Meta): *«If it is not open, businesses can only send template messages to reach out to users»*. Los mensajes libres solo caben en la «ventana de atención» de 24 h que se abre cuando el usuario escribe ([precios de Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)). Las plantillas se cobran por mensaje. Para Perú, una fuente externa daba USD 0.0230 por plantilla de utilidad desde el 1-ene-2026 ([ManyChat](https://help.manychat.com/hc/en-us/articles/14281380243740)), y otra reporta una subida desde el 1-oct-2026 ([Gupshup](https://partner-docs.gupshup.io/changelog/october-2026)) **[POR VERIFICAR con la tabla de tarifas de Meta]**.
  - Hay dos casos gratis, pero ninguno sirve para el producto:
    - El **número de prueba**, que llega a un máximo de 5 destinatarios registrados ([guía de inicio de Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started); el límite y la gratuidad salen del resumen de un buscador y no se encontraron en la lectura directa de la página **[POR VERIFICAR]**).
    - Las **respuestas** dentro de la ventana de 24 h, con 1 000 mensajes de servicio gratis al mes por número, según la página de precios.
- **SMS.** No hay envío gratuito permanente a Perú, solo créditos de prueba. Por ejemplo, la cuenta de prueba de Twilio solo envía a números verificados y vence ([Twilio](https://www.twilio.com/docs/usage/trials)), y Textbelt da 1 SMS gratis al día ([Textbelt](https://textbelt.com/)).
- **Telegram.** La Bot API no cobra por mensaje y el canal ya está programado y probado sin red (`app/canal_telegram.py`, `test_F4_*`). **Falta el token** (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` en `.env`).

**Cómo se cuenta en el pitch:** Telegram es el canal de la demo. WhatsApp y SMS son el canal a escala, con un costo por mensaje que paga la municipalidad. Ese costo va a la venta (`docs/producto/abordaje-problema-friccion-venta.md`) cuando se confirme la tarifa.

## 3. Hecho el 8-dic

| # | Qué | Archivos | Comprobación |
|---|---|---|---|
| H1 | React en `/`, `prototipo/` en `/v1/`, redirecciones de `/v2/…` y de `/v1`, `/diseno` sin barra final | `app/api.py`, `front/vite.config.js`, `front/index.html`, `front/src/lib/rutas.js`, `Dockerfile` | `front_react_raiz.txt`: todas las rutas probadas dan el código esperado (200, 307 o 404) |
| H2 | Dentro de React, un clic solo navega sin recargar si va a una de las cuatro vistas. `/v1/`, `/diseno/`, `/api` y `creditos.html` los abre el navegador. Por lectura del código, antes un clic en «Fotos de referencia» llevaba a la Ficha | `front/src/App.jsx` | Revisión de código; falta el clic en un navegador |
| H3 | Una ruta de la API que no existe responde 404, y no la app con 200 (en Windows, Starlette entrega la ruta con `\`) | `app/api.py` (`_Aplicacion`) | `/api/noexiste` → 404 |
| H4 | La fecha `AAAA-MM-DD` de un enlace abre ese día. Antes abría la última fecha con aviso, en las dos versiones | `front/src/lib/nw.js`, `prototipo/comun.js` (`fechaInicial`) | Edge sin ventana: `fecha=2024-07-15` → «lunes 15 de julio de 2024» |
| H5 | El enlace del mensaje de Telegram abre `/mi-zona?zona=…&fecha=…` | `app/canal_telegram.py`, `tests/test_aceptacion.py` | `pytest -m "not lenta"`: 14 pasan, 1 se salta |
| H6 | El script del Space copia `front/` sin `node_modules` ni `dist`, más `.dockerignore`, y valida que estén | `deploy/construir_space.sh` | Carpeta armada (81 MB); `npm ci && npm run build` dentro de ella → OK |
| H7 | Avisos de base en el repo | `app/salidas/aviso_2024-07-{15,29}.json` | `/api/salud` → las 2 fechas; React muestra «GFS histórico de Open-Meteo…» y no el archivo 2024 |
| H8 | Documentación de rutas y canal | `README.md` (rutas y pasos de compilación), `CLAUDE.md` §2, `docs/producto/plan.md` F4, `docs/producto/acceptance.md` §7.5 | — |

| H9 | **P0-1 hecho.** `recargar()` borra la caché y vuelve a pedir los avisos; `useDatos()` redibuja las vistas. Las otras pestañas y el aparato se enteran por un `BroadcastChannel` | `front/src/lib/nw.js`, `front/src/lib/useDatos.js`, `MiZona.jsx`, `Parte.jsx`, `Ficha.jsx`, `EstadoDatos.jsx` | `experiments/logs/integracion_back_react.txt` |
| H10 | **P0-3 hecho.** `POST /api/avisos` guarda `canales`, `sms` y `perifoneo` y aplica A3 a los tres textos. SQLite agrega las columnas a una base vieja. Supabase no las recibe (su migración no las tiene) | `app/api.py`, `app/avisos.py`, `app/reglas.py`, `app/almacen.py`, `app/esquema_sqlite.sql`, `Parte.jsx` | 3 pruebas nuevas en `tests/test_aceptacion.py` |
| H11 | **P0-2 hecho.** En el Parte del día: «Calcular este día con el GFS real» (si el día viene del archivo 2024) y «Pedir el pronóstico en vivo», con los segundos reales, error 429 y 502 junto al botón, y salto al día nuevo. El servidor reutiliza un aviso de menos de 1 h | `Parte.jsx` (`Pronostico`), `app/api.py` (`_reciente`) | 30-jul-2024: GFS 25.4 s y modelo 0.9 s; en vivo: 8-dic-2026, «Fuera de temporada». 2 pruebas nuevas |
| H12 | **P0-4 hecho.** `POST /api/avisos/{id}/enviar` manda por Telegram lo que se acaba de firmar; `/api/salud` dice si hay token y `/api/historial` marca lo enviado. En la firma, Telegram muestra su estado real («envío real», «sin configurar», «enviado», «no salió» con «Volver a intentar»); app, SMS y WhatsApp siguen «simulado» | `app/api.py`, `app/canal_telegram.py`, `Parte.jsx` | Con un Telegram falso: un solo mensaje y «ya_enviado» al repetir. 1 prueba nueva. **Falta el bot real** (P1-5) |

| H13 | **Telegram real (P1-5).** Bot de la demo en un grupo; el token y el `chat_id` van en `.env` (no se sube). Primer envío real el 8-dic | `.env`, `app/canal_telegram.py` | `experiments/logs/auto_whatsapp_sms_prueba.txt` §5: dos envíos con `ok: true` |
| H14 | **Cálculo automático.** Al arrancar (si no hay un pronóstico en vivo de menos de 6 h) y cada día a las 17:00 de Lima, en un hilo dentro de la app. Mi zona y el Parte abren en el pronóstico más nuevo sin botón. `NINA_AUTO=0` lo apaga | `app/api.py` (`_bucle_automatico`), `front/src/lib/nw.js`, `Parte.jsx` | Arranque en frío: GFS 2.9 s y modelo 0.9 s (mismo log, §2). 2 pruebas nuevas |
| H15 | **WhatsApp y SMS: la app redacta, la oficina envía** (§5, opciones A y B). Tras firmar: «Abrir en WhatsApp» (`wa.me`), «Abrir en Mensajes» o «Copiar el SMS», y «Ya lo envié», que queda en el historial | `app/api.py` (`/api/avisos/{id}/mensaje`, `/manual`), `Parte.jsx` (`CanalManual`) | Mismo log, §4. 1 prueba nueva |
| H16 | **Quechua: mecanismo sin frases.** Botón «Quechua» en Mi zona (al lado del audio, el castellano primero), pestaña de solo lectura y «Reglas del quechua» en el Parte. **Las frases y los audios los deja el equipo para después:** ver `docs/producto/quechua_pendiente.md` | `app/runasimi.py`, `app/plantillas/runasimi.json`, `front/src/lib/runasimi.js`, `MiZona.jsx`, `Parte.jsx` | Mismo log, §6. 1 prueba nueva |
| H17 | **Rediseño al estilo de Apple** (rama `modern_v1`): tipografía, navegación translúcida, momentos de la Ficha y arreglos de desborde en la firma | `front/src/estilos/apple.css`, `ficha.css`, `parte.css`, `Ficha.jsx` | Capturas en el navegador; sin commit al 8-dic |

**No probado:** la imagen Docker completa con las rutas nuevas, porque esta máquina no tiene Docker. Tampoco se probaron los clics ni las transiciones en el navegador después del cambio de base.

## 4. Lo que falta

### P0 · Antes del cierre del 8-dic: punta a punta visible en React

| # | Qué | Archivos | Se da por hecho cuando |
|---|---|---|---|
| 1 | **Datos que se pueden recargar.** Hoy `nw.js` pide los avisos una vez al abrir (`preparado`), guarda una caché que nunca se borra (`diasZona`) y las vistas listan las fechas una sola vez (`useMemo(..., [])`). Hace falta `recargar()`, que borre la caché y vuelva a pedir los avisos, y un hook `useDatos()` (con `useSyncExternalStore` y un contador de versión) para que las vistas se redibujen | `front/src/lib/nw.js`, `Parte.jsx`, `MiZona.jsx`, `Ficha.jsx` | Un aviso nuevo aparece sin recargar la página |
| 2 | **Botón «Pedir el pronóstico con GFS real»** en Parte del día, que llama a `POST /api/generar`. Necesita estados para el progreso (26 a 39 s medidos, casi todo en la descarga del GFS), para la respuesta 429 (ya hay uno generándose) y para la 502 (error). Al terminar, `recargar()` y saltar a la fecha nueva. En el servidor: si el aviso de esa fecha tiene menos de 1 h, se reutiliza (CLAUDE.md §4 pide refrescar cada 1 a 6 h), para que un Space público no gaste unas 221 llamadas a Open-Meteo por clic | `Parte.jsx`, `app/api.py` | Un clic termina en la fecha nueva, rotulada como producto. En diciembre se ve «fuera de temporada» (A6). Prueba nueva del tiempo mínimo |
| 3 | **La aprobación completa llega al servidor.** `POST /api/avisos` debe aceptar `canales`, `sms` y `perifoneo`, y aplicar A3 a los tres textos (hoy solo revisa `texto`, `app/reglas.py`). SQLite necesita un `ALTER TABLE` condicional, porque `create table if not exists` no agrega columnas a una base que ya existe. Supabase queda para después | `app/api.py`, `app/reglas.py`, `app/almacen.py`, `app/esquema_sqlite.sql`, `Parte.jsx` | Pruebas nuevas: el servidor rechaza un SMS con «puedes quemar» y el historial del servidor muestra los canales |
| 4 | **Telegram como canal real en Parte del día.** Endpoint `POST /api/avisos/{id}/enviar`, que llama a `canal_telegram.enviar()`. En el front, Telegram se agrega a la lista de canales con su estado real («enviado», «sin configurar» o «ya enviado»); app, SMS y WhatsApp siguen «simulado» | `app/api.py`, `front/src/paginas/Parte.jsx` | Sin token, la pantalla dice «sin configurar» y no sale nada; con token, un solo mensaje por aviso (E10) |

### P1 · 8-dic: despliegue y entregables

5. ~~**Token de Telegram.**~~ Hecho (H13). Falta cargarlo en los secretos del Space junto con `NINA_ENLACE` = la dirección del Space, y cambiar el token después del hackathon (`/revoke` en @BotFather), porque se vio en una captura.
6. ~~**`docker build`**~~ Hecho el 8-dic en la laptop de Angelo (`experiments/logs/docker_imagen_prueba.txt`). ~~En una máquina con Docker (la laptop de Angelo lo tiene: `/usr/bin/docker`). Probar `/`, `/v1/`, `/api/salud` y `POST /api/generar?fecha=2024-07-30`, y anotarlo en `experiments/logs/docker_imagen_prueba.txt`.~~
7. ~~**Hugging Face Space** (ver §6).~~ **Descartado el 8-dic:** con la cuenta `Yizens`, crear el Space respondió «402 Payment Required» (los Spaces con Docker en CPU gratuita exigen PRO). El equipo eligió entregar el producto en local (README y Docker), como permiten las bases. ~~ Falta la cuenta, el token y el nombre. **Se confirma con el equipo antes de subir.** Lo primero es crear el Space vacío y comprobar que la cuenta puede usar el hardware gratuito: hay reportes de 2026 de cuentas nuevas sin cuota gratuita. Si no la tiene, se usa el plan B de §6.~~
8. **Guion del video y reporte.** `docs/producto/guion_video.md` (escenas 4 y 5) y `REPORTE_PRODUCTO.md` (puntos 5 y 6) describen `prototipo/` (`municipalidad.html`, `agricultor.html`). Esas direcciones siguen funcionando, pero ahora se ve React. El `REPORTE_PRODUCTO.md` se cambia solo con el visto bueno del equipo.

### P2 · Después del 8-dic, para la final del 12-dic

- **Repetir la revisión con React** (nueva sección en `acceptance.md`): E16 exige repetir las pruebas al pasar el front a otro código. Capturas a 390 y 1440 px, Tab real y la prueba de E10 con el servidor caído.
- **Mapa vivo con el aviso del día.** `producto.py` solo guarda la mediana de cada distrito. Para pintar la grilla de 70×35 hay que guardarla y crear `/api/mapa`. Mientras tanto, el mapa sigue siendo la evidencia de 2024 contra el WRF.
- ~~**Cálculo automático en el Space.**~~ Hecho con un hilo dentro de la app (H14). El envío sigue necesitando la firma de una persona: es una decisión de diseño.
- **Quechua:** frases, audios y mensaje bilingüe (`docs/producto/quechua_pendiente.md`).
- **WhatsApp y SMS reales** con presupuesto: confirmar la tarifa de plantillas de utilidad para Perú en la tabla de Meta y la de un proveedor de SMS. Supabase con inicio de sesión del operador, si se retoma.
- **Decisiones abiertas** D1 (texto del nivel bajo) y D2 (umbrales), en `acceptance.md` §4.
- **Reglas de diseño:** hallazgos R1 a R5 de `docs/producto/reglas-diseno/README.md`. R1 (la acción y el peligro comparten color) cambia la paleta y lo decide el equipo.

## 5. Envío desde un número personal (solo para el pitch)

| Opción | Cómo funciona | Costo | Riesgo | Veredicto |
|---|---|---|---|---|
| **A · Enlace de WhatsApp** (`https://wa.me/51…?text=…`) | Al firmar, un botón abre WhatsApp (en el teléfono o en WhatsApp Web) con el aviso ya escrito para un número o un grupo. La persona pulsa «Enviar» desde su propio número. Es una función oficial de WhatsApp ([FAQ](https://faq.whatsapp.com/5913398998672934/)) | Gratis | Ninguno. No es automático: alguien pulsa «Enviar» | **Recomendada para el pitch.** El mensaje real llega en vivo a un teléfono del equipo o del jurado, y se cuenta tal cual: «la app redacta, la oficina envía» |
| **B · SMS desde el teléfono** (`sms:+51…?body=…`) | Igual que A, con la app de mensajes del teléfono | El SMS del plan del teléfono | Solo funciona en un teléfono, no en la laptop | Opcional, junto con A |
| **C · SMS automático con un Android** (SMS Gateway for Android, código abierto) | La app convierte un teléfono con SIM en un servidor de SMS: la API le pide enviar y el teléfono manda el SMS con su línea ([docs](https://docs.sms-gate.app/)) | El SMS del plan [POR VERIFICAR el plan] | El teléfono y la API deben estar en la misma red (en modo local) o pasar por el servidor de la app. Un sitio dice que el proyecto se archivó en abril de 2026 [POR VERIFICAR] | Opcional si sobra tiempo |
| **D · Automatizar el WhatsApp personal** (whatsapp-web.js, Baileys) | Una librería no oficial se conecta como si fuera WhatsApp Web | Gratis | Va contra los términos de WhatsApp; las propias librerías avisan que pueden bloquear el número. La sesión se pierde al reiniciar el Space. Mostrarlo en un repo público ante una municipalidad da mala imagen | **No** |
| **E · Cloud API con el número personal** | — | Plantillas cobradas | Meta no acepta números en uso con la app normal de WhatsApp; solo los de WhatsApp Business, con «coexistencia» ([Telnyx](https://developers.telnyx.com/docs/messaging/whatsapp/coexistence)) | **No** para el 8-dic |

**Reglas para la demo:** enviar solo a números de personas que aceptaron recibirlo (equipo o jurado). Los números van en `.env`, nunca en el repo. El mensaje dice que es una demostración.

## 6. Hugging Face: qué es y qué planeaba Sophia

**Qué es.** Un *Space* de Hugging Face es un alojamiento gratuito para demos de IA: se sube una carpeta con un `Dockerfile` y Hugging Face construye la imagen y la publica en `https://huggingface.co/spaces/<usuario>/<nombre>`. El hardware gratuito (*CPU basic*) tiene 2 vCPU, 16 GB de RAM y 50 GB de disco **no persistente** ([docs](https://huggingface.co/docs/hub/en/spaces-overview)). Se «duerme» tras 48 h sin visitas y despierta con la siguiente ([docs](https://huggingface.co/docs/huggingface_hub/guides/manage-spaces)). Los secretos, como el token de Telegram, se cargan en la configuración del Space y llegan como variables de entorno ([docs](https://huggingface.co/docs/hub/spaces-sdks-docker)).

**Qué planeaba Sophia** (commit `611d732`: «Pendiente: despliegue en Hugging Face Spaces, Supabase remoto…»):
1. `bash deploy/construir_space.sh` arma una carpeta limpia (`../nina-willay-space`): código, 5 pesos, avisos de base, interfaces y un `README.md` con el encabezado que pide Hugging Face (`sdk: docker`, `app_port: 7860`). Revisa que no entren datos de entrenamiento ni un `.env`. **No sube nada**: subir es un paso aparte que confirma el equipo.
2. El `Dockerfile` instala torch en CPU, copia el modelo y corre la API en el puerto 7860, con permisos de escritura para el usuario sin privilegios que usa Hugging Face. Se probó en Docker local el 7-dic: imagen de 1.73 GB, aviso generado dentro del contenedor en 35.5 s de GFS y 3.7 s de modelo (`experiments/logs/docker_imagen_prueba.txt`).
3. **Supabase remoto para lo que el Space no guarda.** El disco del Space se borra al reiniciar, así que las aprobaciones de la municipalidad se perderían. Sophia preparó Supabase (una base de datos Postgres en la nube) con inicio de sesión del operador y reglas de acceso por fila. Lo probó en local (`experiments/logs/p6_operador_supabase.txt`). Faltaba el proyecto remoto (`npx supabase login` y el *project ref*).

**Qué cambia con la decisión del 8-dic (sin Supabase):** el Space guarda el historial en SQLite y **lo pierde cada vez que se reinicia o se duerme**. Para el pitch alcanza, siempre que el video y el reporte lo digan. Volver a Supabase exige además la pantalla de inicio de sesión en React (hoy el servidor respondería 401).

**Pasos para subir** (cuando el equipo lo apruebe):
1. Crear la cuenta y el Space (SDK Docker) y un token con permiso de escritura.
2. `bash deploy/construir_space.sh`
3. Subir la carpeta con `hf upload <usuario>/<nombre> ../nina-willay-space --repo-type=space` ([docs](https://huggingface.co/docs/huggingface_hub/guides/upload)). El CLI maneja los pesos de 15 MB cada uno; con `git push` habría que configurar LFS o Xet para archivos grandes [POR VERIFICAR el límite exacto].
4. Cargar los secretos (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `NINA_ENLACE`) y esperar la construcción, que compila React y luego instala Python.
5. Probar `/`, `/parte`, `/api/salud` y `POST /api/generar?fecha=2024-07-30`, y anotar la latencia del Space (CLAUDE.md §4 la tiene [POR MEDIR]).

**Riesgo y plan B.** En foros de Hugging Face de 2026 hay reportes de cuentas nuevas sin cuota gratuita de *CPU basic* ([foro](https://discuss.huggingface.co/t/free-cpu-basic-quota-is-0-on-new-account/180764)) [POR VERIFICAR con la cuenta del equipo]. Plan B: correr la app en una laptop que no se suspenda y publicarla con un túnel rápido de Cloudflare (`cloudflared tunnel --url http://localhost:8000`). Es gratis y no pide cuenta, pero la dirección cambia en cada arranque y no tiene garantía de disponibilidad ([docs](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)).
