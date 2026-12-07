# Guion del video · Nina Willay (entregable D, ≤ 5 min)

> **Borrador para que el equipo lo grabe.** Sigue `docs/producto/abordaje-problema-friccion-venta.md` (problema, usuarios, momento ajá y frases §6.3) y muestra el producto real de `prototipo/` servido por `app/api.py`. Cada cifra lleva su ruta; las personas son **ficticias** (arquetipos, no entrevistas) y se dice así en pantalla.
>
> Rúbrica (bases v1.3): 35 modelo · 20 valor para el usuario · 15 punta a punta · 10 originalidad · 10 reproducibilidad · 10 video. El guion reparte el tiempo en ese orden de peso.

**Antes de grabar**
- `python -m uvicorn app.api:app --port 8000` y abrir `http://127.0.0.1:8000/`. Fecha de la demo: **29 de julio de 2024** (aviso real del modelo: Marcará y Carhuaz con señal en las lecturas de 13 y 16 h, Yungay en la de 16 h; `app/salidas/aviso_2024-07-29.json`, `experiments/logs/producto_2024-07-29.txt`).
- Base limpia para que el historial no muestre pruebas viejas: borrar `app/salidas/nina.sqlite` antes de grabar (se recrea sola).
- Mi zona a 375 px (teléfono o la vista de dispositivo del navegador). Parte del día y Mapa vivo a 1440 px.
- Si hay token de Telegram: tener el chat abierto en un teléfono para la escena 5. Si no, esa escena se graba con `python -m app.canal_telegram --fecha 2024-07-29` (muestra el mensaje sin enviarlo) y se dice que el envío real es el siguiente paso.

| # | Tiempo | Pantalla | Qué se dice (texto base; decirlo con palabras propias) | Fuente de lo que se dice |
|---|---|---|---|---|
| 1 | 0:00–0:35 | Ficha (`/`), portada y bloque del problema | «En Áncash hubo 396 incendios forestales en 2024. El 95 % tiene causa humana, sobre todo la quema de pastos y rastrojo para preparar la chacra. El agricultor quema sin saber qué tarde el fuego se le va a escapar, y los avisos que existen son por región y llegan tarde.» | COER vía Andina y SERFOR vía Defensoría: `docs/producto/analisis/producto_analisis_economico.md` §1.2 |
| 2 | 0:35–1:15 | Ficha: «Lo que el pronóstico gratis no ve» y el corte del relieve | «El pronóstico gratuito, el GFS, ve el mundo en cuadros de 27 km: mezcla valle, ladera y puna. En junio de 2024 no marcó ni una hora de peligro en Marcará, Carhuaz ni Yungay. Nuestro modelo baja ese pronóstico a 3 km, hora por hora.» | `experiments/logs/p2_zonas_piloto.txt` (GFS 0.0 % en las tres zonas) |
| 3 | 1:15–2:05 | Ficha: «Cómo funciona» → Mapa vivo (cortina GFS / modelo, mismo día y hora) | «El modelo es una U-Net: una red que mira el mapa entero y corrige el pronóstico usando el relieve. Lo entrenamos solo con la data del reto, con validación por bloques de tiempo. En Kaggle, la mezcla llegó a 0.521 en el marcador público; el producto usa uno de sus miembros, t3c, con sus 5 semillas, los mismos pesos. Con él, en Carhuaz se detecta el 69 % de las horas de peligro que el GFS no veía.» | LB 0.52100: `docs/modelo/HISTORIAL_LB.md`. 68.7 %: `experiments/logs/p2_zonas_piloto.txt`. Pesos idénticos: `docs/producto/acceptance.md` §7.1 A7 |
| 4 | 2:05–2:55 | Parte del día (`municipalidad.html`), 29-jul-2024 | «La Ing. Rosa, de Gestión del Riesgo de la Municipalidad de Carhuaz (personaje ficticio), recibe el parte listo: qué distritos tienen señal y en qué lecturas. Revisa el texto propuesto, lo edita y lo aprueba. El sistema no deja avisar a un distrito sin señal ni escribir algo que suene a permiso para quemar: esa regla vive en el servidor.» Mostrar «Revisar y aprobar» → sello «Aprobado · simulado» → historial | Reglas A2/A3: `app/reglas.py`, pruebas en `tests/test_aceptacion.py` |
| 5 | 2:55–3:35 | Telegram en un teléfono (o la salida de `app.canal_telegram`) → toque en el enlace → Mi zona a 375 px | «A Don Teodoro, que siembra en Marcará (también ficticio), le llega el aviso con un enlace. No se registra: abre, ve su distrito, el día y las lecturas de 13 y 16 h con señal elevada, y qué hacer: evitar el fuego en esas horas y, mejor aún, incorporar el rastrojo o hacer un cortafuego. Nunca le decimos que puede quemar.» | Aviso del 29-jul: `app/salidas/aviso_2024-07-29.json`. Texto de la acción: `prototipo/agricultor.html:151`. Canal: `experiments/logs/f4_telegram_prueba.txt` |
| 6 | 3:35–4:05 | Ficha: «Hoy, con el pronóstico real» | «Todo esto corre con el pronóstico de verdad: el producto descarga el GFS de Open-Meteo, corre el modelo y arma el aviso. Hoy es diciembre, fuera de la temporada con la que se entrenó, y la app lo dice.» | `experiments/logs/producto_vivo_2026-12-07.txt` (`fuera_de_temporada: true`) |
| 7 | 4:05–4:35 | Ficha: «Lo que todavía no resolvemos» | «Lo que falta, dicho claro: los umbrales del semáforo vienen de EE. UU. y hay que calibrarlos, porque hoy marcan señal en casi la mitad de las lecturas de julio y agosto en Marcará. La evidencia es contra una simulación, no contra incendios reales. Y el texto hay que probarlo con agricultores de la zona.» | 46.5 %: `experiments/logs/p5_senal_julio_agosto.txt`. Límites: `REPORTE_PRODUCTO.md` §6 |
| 8 | 4:35–4:55 | Ficha: «Cómo crece» → cierre | «Funciona en el dominio de la Cordillera Blanca. Para llevarlo a otras regiones, como Arequipa, hace falta un WRF de entrenamiento de allá. El código, los pesos y las pruebas están en el repositorio.» | `CLAUDE.md` §3; `README.md` |

**Frases que NO se dicen** (chocan con `acceptance.md` o con los datos):
- «De 12 a 17 h» u otro intervalo: el aviso habla de **lecturas** (13 y 16 h), no de horarios continuos (E12).
- «Puedes quemar», «día seguro» o «sin peligro» como promesa: el texto bajo es «Sin señal elevada en estas lecturas» (D1, A3).
- «Probado con agricultores» o «validado en Carhuaz»: aún no hay prueba con personas (E1, `docs/producto/prueba_con_personas.md`).
- «Envía por WhatsApp»: el canal de la demo es Telegram; WhatsApp es el siguiente paso.
- Cifras de ahorro en soles: no están cuantificadas (`REPORTE_PRODUCTO.md` §3).
- Quechua en pantalla: no hay traducción validada (E13).

**Duración objetivo:** 4:55, con 5 s de margen bajo el límite de 5 min. Si sobra tiempo, se recorta de la escena 6; si falta, la 3 es la que más pesa en la rúbrica (modelo, 35 puntos) y no se recorta.
