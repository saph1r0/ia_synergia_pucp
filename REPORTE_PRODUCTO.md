# Reporte del producto · SynergIA (Nina Willay)

**Integrantes:** [POR COMPLETAR: nombres de los integrantes del equipo]
**Producto:** [POR COMPLETAR: enlace al Space] · también se ejecuta en local (ver README.md)
**Video pitch:** [POR COMPLETAR: enlace]

---

## 1. ¿Qué modelo o arquitectura usaron?

El modelo es una **U-Net residual**: corrige el pronóstico GFS de 27 km interpolado a la malla de 3 km (70 × 35). Recibe 37 canales: la ventana del GFS en t−2 a t+2 (20), el relieve (DEM, 1), el relieve derivado (8 descriptores y 2 índices de abrigo y de viento–relieve), la hora del día en seno y coseno (2) y dos coordenadas. Además, un codificador convolucional procesa el GFS 17 × 13 completo (16 canales). Cada semilla pesa **3 753 358 parámetros** (`experiments/oof/f_t3c_s0_log.txt`). El producto promedia **5 semillas** (`models/f_t3c_s0..4.pt`, unos 72 MB en total). Se entrenó con el train oficial (18 feb a 30 jun 2024) y se validó por bloques temporales con 24 h de separación (F2 y F3).

| | |
|---|---|
| Arquitectura | U-Net residual con codificador del GFS 17 × 13 (miembro t3c del ensamble #24) |
| Parámetros / tamaño de los pesos | 3 753 358 por semilla · 5 semillas · unos 72 MB |
| Score en el leaderboard público | **0.52100** para el ensamble #24 completo (`docs/modelo/HISTORIAL_LB.md`). El miembro t3c solo no tiene marcador propio |
| Score en tu validación local | t3c, una semilla: F2 **0.4717**, F3 **0.4766** (`experiments/oof/f_t3c_s0_log.txt`) |
| Tiempo de inferencia (72 h de pronóstico, 5 semillas) y hardware | **6.3 s en CPU** y 0.7 s en GPU Apple (MPS), en una Mac de desarrollo (`experiments/logs/p3_latencia.txt`). Dentro de la imagen Docker del despliegue, en CPU (Intel i7-13650HX): **3.7 s** del modelo y 35.5 s de descarga del GFS (`experiments/logs/docker_imagen_prueba.txt`). En un host gratuito será más lento; **[POR MEDIR en el host]** |

## 2. ¿Para quién es y qué problema le resuelve?

Usuario final: **agricultor o ganadero** de Marcará y Yungay (Áncash) que quema pasto o rastrojo entre julio y octubre para preparar su tierra. Hoy decide si quema sin información sobre cuándo el fuego se escapa, porque el pronóstico gratuito no muestra el peligro local: en junio de 2024, el GFS no detectó ninguna hora de peligro en Marcará, Carhuaz ni Yungay (0 %). Con el producto recibe, la tarde anterior, un aviso por zona que dice qué horas tienen señal elevada, con una alternativa.

Cliente que paga: la **oficina de gestión del riesgo de desastres de la Municipalidad Provincial de Carhuaz** [POR VERIFICAR: nombre exacto de la oficina y del cargo]. Decide qué distritos reciben aviso y dónde enviar brigada. El producto le muestra las zonas, el texto propuesto, el acierto histórico de cada zona (junio de 2024 contra el WRF; no es la probabilidad de que un aviso acierte) y un registro de lo aprobado. **No hay usuarios entrevistados ni validados**; los perfiles son una hipótesis del equipo.

## 3. ¿Cuál es la propuesta de valor del producto?

Permite avisar a tiempo sobre las tardes con mayor riesgo de que una quema se escape, en vez de avisar todos los días o no avisar. En las zonas piloto, el modelo detecta **65 % a 86 %** de las horas de peligro del WRF de junio de 2024, frente al **0 %** del GFS gratuito (`experiments/logs/p2_zonas_piloto.txt`). Eso es evidencia contra una simulación, no contra incendios reales. **No cuantificamos costos evitados**: no hay cifras de incendios escapados en la zona [POR VERIFICAR].

## 4. ¿Por qué tu producto es diferente a algo usual?

Una app de clima muestra temperatura y lluvia. Nina Willay responde a una pregunta concreta, **¿cuándo el fuego se escapa con facilidad en mi zona?**, con un indicador de humedad, temperatura y viento a 3 km, que el pronóstico gratuito no ve. Las decisiones están pensadas para no confundir: el texto habla de riesgo, nunca de permiso; siempre muestra una alternativa (rastrojo incorporado, cortafuego); indica de dónde viene el dato, la fecha y que el aviso está preparado pero no enviado. Y el agricultor no se registra: entra, elige su distrito y ve el aviso. La vista de la municipalidad permite revisar, editar y aprobar, y deja un registro.

## 5. ¿Cómo usa el producto la salida de tu modelo?

1. **Entrada:** `app/gfs_forecast.py` descarga el GFS de Open-Meteo (17 × 13, cuatro variables, con dos horas previas). El GFS es solo entrada; nunca se usa para entrenar.
2. **Modelo:** `app/nucleo.py` (`predecir_t3c_congelado`) normaliza con constantes congeladas del train (`models/t3c_contexto.npz`) y corre las 5 semillas. No necesita la carpeta de datos.
3. **Indicador:** `app/producto.py` calcula el índice de peligro FFWI en cada celda de 3 km y clasifica en verde, ámbar y rojo (cortes 20 y 40, **sin calibrar**). Por zona toma el percentil 75 de sus celdas.
4. **Aviso:** para cada distrito piloto, mira las lecturas de 10, 13 y 16 h de Lima. Si alguna tiene señal elevada, el texto lo dice con esa hora; si no, indica que no hay señal elevada en esas lecturas. No inventa intervalos continuos.
5. **Producto:** la API (`app/api.py`) entrega el aviso y sirve la interfaz `prototipo/`. **Mi zona** (`agricultor.html`) lo muestra en el teléfono; **Parte del día** (`municipalidad.html`) permite revisarlo, editar el texto y registrar la aprobación (queda como **simulada**); **Mapa vivo** (`mapa.html`) compara el GFS con el modelo el mismo día y hora. Si la API no responde, la interfaz muestra la última consulta guardada y lo dice.
6. **Canal:** `app/canal_telegram.py` toma el aviso que la municipalidad aprobó y lo manda por Telegram con un enlace a Mi zona por distrito. Antes de enviar vuelve a aplicar las reglas (solo distritos con señal; nunca un texto que permita quemar) y no envía dos veces el mismo aviso. **Todavía no se envió ningún mensaje real**: falta el token del bot (`experiments/logs/f4_telegram_prueba.txt`).

**Verificación:** la lista de aceptación (`docs/producto/acceptance.md` §7) tiene 33 casos; 32 cumplen con evidencia (pruebas automáticas, `curl` y recorridos en el navegador a 375, 390 y 1440 px). El que falta, E1 (que un agricultor entienda el aviso solo), requiere personas reales.

No usamos LLM. El texto se escribe con plantillas, para que ninguna cifra la cambie un generador de lenguaje.

## 6. Limitaciones y próximos pasos

- **Umbrales sin calibrar (D2).** Con los cortes actuales hay señal elevada en **46.5 %** de las lecturas de julio–agosto en Marcará (46 de 99; Carhuaz 45.5 %, Yungay 36.4 %; `experiments/logs/p5_senal_julio_agosto.txt`). Un aviso casi diario pierde credibilidad. Próximo paso: calibrar con incendios reportados o subir el umbral del aviso.
- **Solo un miembro del ensamble.** La versión en vivo usa t3c (5 semillas), no los 16 modelos del #24. La diferencia de score no está medida con el ensamble en el producto.
- **Julio–agosto no tiene referencia WRF**: no podemos medir el acierto en la temporada de quema. La evidencia es de junio de 2024.
- **Diciembre a abril está fuera de temporada**: el modelo se entrenó con febrero a junio. El aviso lo marca así.
- **Zonas aproximadas**: cajas de ±0.06° (~13 km) alrededor de coordenadas aproximadas [POR VERIFICAR]. No son límites distritales.
- **No da lluvia, ráfagas ni humedad del combustible.** La velocidad del viento se deriva de U y V.
- **Sin validación con usuarios**: no hay entrevistas ni pruebas con agricultores. La claridad de los textos no está probada. El guion de 5 minutos por persona está listo (`docs/producto/prueba_con_personas.md`); no se simuló.
- **Quechua y audio pendientes** de validación por hablantes. No hay traducción generada.
- **Sin envío real todavía**: el canal de Telegram está programado y probado sin red, pero no ha enviado mensajes (falta el token). WhatsApp Cloud API es el siguiente paso.
- **Arequipa fuera de cobertura**: el dominio es Áncash / Cordillera Blanca.
- **Base de datos**: el esquema de Supabase está aplicado en local, con RLS, y la prueba de operador pasa (`experiments/logs/p6_operador_supabase.txt`). El proyecto remoto no está creado todavía; sin Supabase configurado, los registros van a SQLite local.
- **Despliegue**: **[POR COMPLETAR]** tras elegir el host.
