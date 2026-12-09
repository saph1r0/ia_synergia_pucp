# Reporte del producto · SynergIA (Nina Willay)

**Integrantes:** Angelo Josue Quispe Suarez, Mauricio Andres Cornejo Alvarez, Jesús Alberto Alfaro Buiza, Sophia Alejandra Esteba Feria
**Producto:** se ejecuta en local, con Docker o con Python (ver README.md, «Inicio rápido»). No hay despliegue público (ver §6).
**Video pitch:** https://www.youtube.com/watch?v=jXtNaPbQZ-Q

---

## 1. ¿Qué modelo o arquitectura usaron?

**En Kaggle** competimos con una **mezcla por variable de 25 miembros**, entrenados solo con la data oficial. Son las dos finales: **#44** (LB público **0.52455**) y **#45** (0.52450, la mejor en validación local). Los miembros son de cinco tipos:

- U-Net residuales sobre el GFS, algunas con cabeza lineal local.
- U-Net con codificador **ResNet-18 o ResNet-34 preentrenado** (ImageNet).
- Cinco **EDSR de superresolución preentrenadas** (DIV2K).
- FNO (operador neuronal de Fourier).
- Núcleos lineales por píxel y hora.

Encima de la mezcla van una mezcla propia a las 00 UTC (cuando el WRF se reinicia), especialistas por hora, correcciones de sesgo y un estiramiento del viento. Los pesos preentrenados son públicos, y **la organización autorizó por escrito** partir de ellos (WhatsApp, 7-dic ~18:20; `docs/modelo/registor.md`, «Respuesta de la organización»). La receta de cada miembro está en `docs/modelo/RECETAS_FINAL_45.md`, y el armado en `train/submission_notebook.ipynb` y `experiments/colas/armar_final.sh`.

**En el producto** corren dos miembros de esa misma mezcla: **rht** para humedad y temperatura (pesa 0.27 en RH y 0.10 en T del #45) y **vesp** para el viento (0.20 en U y 0.09 en V). Las dos son **U-Net residuales**: corrigen el pronóstico GFS de 27 km interpolado a la malla de 3 km (70 × 35). Reciben 37 canales:

- la ventana del GFS de t−2 a t+2 (20);
- el relieve: DEM (1), 8 descriptores y 2 índices de abrigo y de viento–relieve;
- la hora del día en seno y coseno (2);
- dos coordenadas (2).

Además, un codificador convolucional procesa el GFS 17 × 13 completo (16 canales). Las dos redes son iguales y solo cambian las variables que entran en la pérdida. Cada semilla pesa **3 753 358 parámetros**, y el producto corre **5 semillas de cada una** (`models/f_rht_s0..4.pt`, `models/f_vesp_s0..4.pt`). Usamos dos miembros en vez de los 25 por latencia: en CPU son 10 redes, frente a más de 150 de la mezcla. Se entrenaron con el train oficial (18 feb a 30 jun 2024) y se validaron por bloques temporales con 24 h de separación (F1, F2 y F3).

| | |
|---|---|
| Arquitectura | **Kaggle:** mezcla por variable de 25 miembros (U-Net, U-Net con ResNet-18/34 preentrenada, EDSR preentrenada, FNO y núcleos lineales) + mezcla de las 00 UTC y especialistas por hora. **Producto:** U-Net residuales rht (RH, T) y vesp (U, V), miembros de esa mezcla, con codificador del GFS 17 × 13 |
| Parámetros / tamaño de los pesos | **Producto:** 3 753 358 por red · 10 redes (5 semillas × 2 miembros) · unos 150 MB. **Mezcla de Kaggle:** más de 150 redes, varios GB (no están en el repo; ver README, «Modelo de Kaggle») |
| Score en el leaderboard público | **0.52455** (#44) y **0.52450** (#45), las dos finales (`docs/modelo/HISTORIAL_LB.md`). rht y vesp solos no tienen marcador propio |
| Score en tu validación local | Mezcla #45, fuera de fold: F2 **0.5198**, F3 **0.5059** (CV 0.5128; #44: 0.5193 y 0.5056; `experiments/logs/armar_sub_45.txt`). Juez de 46 días del #45 sobre el #44: +0.000335, mejora F1, F2 y F3. Núcleo del producto (rht + vesp, 5 semillas): F2 **0.4989**, F3 **0.4981** (`experiments/logs/validacion_producto_rht_vesp.txt`) |
| Tiempo de inferencia (72 h de pronóstico, 5 semillas) y hardware | **6.3 s en CPU** y 0.7 s en GPU Apple (MPS), en una Mac de desarrollo (`experiments/logs/p3_latencia.txt`). Dentro de la imagen Docker del despliegue, en CPU (Intel i7-13650HX): **3.7 s** del modelo y 35.5 s de descarga del GFS (`experiments/logs/docker_imagen_prueba.txt`). En el cálculo automático del 8-dic, para 48 h: 0.9 s del modelo y 2.9 s de descarga (`experiments/logs/auto_whatsapp_sms_prueba.txt`). |

## 2. ¿Para quién es y qué problema le resuelve?

Usuario final: **municipalidad, agricultor o ganadero** de Marcará y Yungay (Áncash) que quema pasto o rastrojo entre julio y octubre para preparar su tierra. Hoy decide si quema sin información sobre cuándo el fuego se escapa, porque el pronóstico gratuito no muestra el peligro local: en junio de 2024, el GFS no detectó ninguna hora de peligro en Marcará, Carhuaz ni Yungay (0 %). Con el producto recibe, la tarde anterior, un aviso por zona que dice a qué horas el fuego se escapa fácil, con una alternativa. Le llega al grupo de Telegram o WhatsApp de su comunidad y lo puede abrir en su teléfono (Mi zona).

Cliente que paga: la **oficina de gestión del riesgo de desastres de la Municipalidad Provincial de Carhuaz** (el nombre exacto de la oficina y del cargo está por confirmar con la municipalidad). Decide qué distritos reciben aviso y dónde enviar brigada. El producto le muestra las zonas, el texto propuesto, el acierto histórico de cada zona (junio de 2024 contra el WRF; no es la probabilidad de que un aviso acierte) y un registro de lo aprobado. **No hay usuarios entrevistados ni validados**; los perfiles son una hipótesis del equipo.

## 3. ¿Cuál es la propuesta de valor del producto?

Permite avisar a tiempo sobre las tardes con mayor riesgo de que una quema se escape, en vez de avisar todos los días o no avisar. En las zonas piloto, el modelo detecta **65 % a 86 %** de las horas de peligro del WRF de junio de 2024, frente al **0 %** del GFS gratuito (`experiments/logs/p2_zonas_piloto.txt`). Eso es evidencia contra una simulación, no contra incendios reales.

**Estimación económica (no medida):** avisar a 1 000 personas cada tarde durante los 120 días de la temporada seca costaría unos **S/ 15 700 al año** si se enviara por la API de WhatsApp. La pérdida medible por incendios en Áncash en 2024 es de **S/ 2.1 a 3.0 millones** como cota inferior (4 vidas y 57 ha de cultivos; no incluye las 8 590 ha de cobertura natural). El servicio se paga si evita entre el 0.5 % y el 0.75 % de esa pérdida, es decir, **2 o 3 de los 396 incendios** del año, suponiendo un daño igual por incendio (`docs/producto/analisis/producto_analisis_economico.md` §4.3). Por Telegram o con el envío manual por WhatsApp y SMS el costo por mensaje es cero. No tenemos cifras de incendios escapados por zona, así que el ahorro real no está medido.

## 4. ¿Por qué tu producto es diferente a algo usual?

Una app de clima muestra temperatura y lluvia. Nina Willay responde a una pregunta concreta, **¿cuándo el fuego se escapa con facilidad en mi zona?**, con un indicador de humedad, temperatura y viento a 3 km, que el pronóstico gratuito no ve. Las decisiones están pensadas para no confundir: el texto habla de riesgo, nunca de permiso; siempre muestra una alternativa (rastrojo incorporado, cortafuego); indica de dónde viene el dato y la fecha. El agricultor no se registra: entra, elige su distrito y ve el aviso. La municipalidad no tiene que pedir nada: **el servidor calcula solo el pronóstico** cada tarde, y la oficina revisa, edita y firma el parte; ningún aviso sale sin una firma humana. Y llega por los canales que ya usa la comunidad: Telegram de forma automática, y WhatsApp y SMS con un toque desde el teléfono de la oficina, sin costo por mensaje.

## 5. ¿Cómo usa el producto la salida de tu modelo?

1. **Entrada:** `app/gfs_forecast.py` descarga el GFS de Open-Meteo (17 × 13, cuatro variables, con dos horas previas). El GFS es solo entrada; nunca se usa para entrenar.
2. **Modelo:** `app/nucleo.py` (`predecir`) normaliza con constantes congeladas del train (`models/t3c_contexto.npz`, las mismas para rht y vesp) y corre las 5 semillas de cada miembro: RH y T salen de rht, y U y V de vesp. No necesita la carpeta de datos.
3. **Indicador:** `app/producto.py` calcula el índice de peligro FFWI en cada celda de 3 km y clasifica en verde, ámbar y rojo (cortes 20 y 40, **sin calibrar**). Por zona toma el percentil 75 de sus celdas.
4. **Aviso:** para cada distrito piloto, mira las lecturas de 10, 13 y 16 h de Lima. Si alguna tiene señal elevada, el texto lo dice con esa hora; si no, indica que no hay señal elevada en esas lecturas. No inventa intervalos continuos.
5. **Cálculo automático:** al arrancar, si no hay un pronóstico en vivo de menos de 6 h, y luego cada día a las 17:00 de Lima, el servidor descarga el GFS y corre el modelo por su cuenta (`app/api.py`). Si Open-Meteo no responde, reintenta a los 10 min, luego a los 20, 40…, sin pasar de la tarde siguiente. El GFS se actualiza 4 veces al día, así que no se descarga más seguido. La interfaz abre en el pronóstico más nuevo sin que nadie apriete un botón.
6. **Producto:** la API (`app/api.py`) entrega el aviso y sirve la interfaz en React (`front/`):
   - **Mi zona** (`/mi-zona`), en el teléfono del agricultor: el aviso de su distrito, la semana y qué hacer. Tiene un botón para escuchar el aviso y otro para leerlo en quechua (ver §6).
   - **Parte del día** (`/parte`), para la oficina: revisa el aviso del modelo por distrito, edita los textos (mensaje, SMS de 160 caracteres y guion de perifoneo) y firma.
   - **Mapa vivo** (`/mapa`): compara el GFS con el modelo el mismo día y hora.
   - La versión en HTML de las mismas vistas sigue en `/v1/` (`prototipo/`). Si la API no responde, la interfaz muestra la última consulta guardada y lo dice.
7. **Canales:** al firmar, `app/canal_telegram.py` manda el aviso por Telegram con un enlace a Mi zona por distrito; antes vuelve a aplicar las reglas (solo distritos con señal; nunca un texto que permita quemar) y no envía dos veces el mismo aviso. **Se probó con un bot real el 8-dic.** WhatsApp y SMS (`app/canal_manual.py`) quedan listos para enviarse desde el teléfono de la oficina (enlace oficial `wa.me` y la app de mensajes), y la persona confirma «Ya lo envié», que queda en el historial (`experiments/logs/auto_whatsapp_sms_prueba.txt`).

**Verificación:** 46 pruebas automáticas rápidas pasan y 1 se salta (8-dic, tras cambiar el núcleo a rht + vesp) (`tests/test_aceptacion.py`, `python -m pytest tests/ -m "not lenta"`). La lista de aceptación (`docs/producto/acceptance.md` §7) tiene 33 casos y 32 cumplen con evidencia en la versión HTML (pruebas automáticas, `curl` y recorridos en el navegador a 375, 390 y 1440 px). El front en React se probó de punta a punta en el navegador (`experiments/logs/integracion_back_react.txt`), y los mapas que pinta coinciden celda por celda con la salida del modelo (0 de 80 850 celdas distintas, `experiments/logs/fidelidad_mapas.txt`). Falta E1 (que un agricultor entienda el aviso solo), que requiere personas reales.

No usamos LLM. El texto se escribe con plantillas, para que ninguna cifra la cambie un generador de lenguaje.

## 6. Limitaciones y próximos pasos

- **Umbrales sin calibrar (D2).** Con los cortes actuales hay señal elevada en **46.5 %** de las lecturas de julio–agosto en Marcará (46 de 99; Carhuaz 45.5 %, Yungay 36.4 %; `experiments/logs/p5_senal_julio_agosto.txt`). Un aviso casi diario pierde credibilidad. Próximo paso: calibrar con incendios reportados o subir el umbral del aviso.
- **Dos miembros, no la mezcla completa.** El producto usa rht y vesp, no los 25 miembros de la final. Sus pesos (`models/f_rht_s*.pt`, `models/f_vesp_s*.pt`) son de una corrida con la misma receta, data y semillas que los de la mezcla, pero no son los mismos bits, porque los checkpoints exactos de la mezcla no se guardaron. Frente a las predicciones de la mezcla difieren en promedio 1.1 % de RH, 0.12 K y 0.2 m/s, menos que la dispersión entre semillas (`experiments/logs/nucleo_verificar_final_rht_vesp.txt`). **Próximo paso:** guardar los checkpoints de cada miembro y llevar más miembros al producto si la latencia lo permite.
- **Julio–agosto no tiene referencia WRF**: no podemos medir el acierto en la temporada de quema. La evidencia es de junio de 2024.
- **Diciembre a abril está fuera de temporada**: el modelo se entrenó con febrero a junio. El aviso lo marca así.
- **Zonas aproximadas**: cajas de ±0.06° (~13 km) alrededor de coordenadas aproximadas, que hay que verificar con los límites oficiales. No son límites distritales.
- **No da lluvia, ráfagas ni humedad del combustible.** La velocidad del viento se deriva de U y V.
- **Sin validación con usuarios**: no hay entrevistas ni pruebas con agricultores. La claridad de los textos no está probada. El guion de 5 minutos por persona está listo (`docs/producto/prueba_con_personas.md`); no se simuló.
- **Quechua:** el botón, las plantillas y las reglas de diseño están hechos, pero faltan las frases y los audios de un hablante de quechua de Áncash. Hasta entonces, la app dice «pronto». No usamos traducción automática (`docs/producto/quechua_pendiente.md`). La prioridad son los hablantes de castellano; el quechua va debajo y solo si la persona lo pide.
- **Envíos:** Telegram sale solo. WhatsApp y SMS los envía la persona desde su teléfono, porque su envío automático (Cloud API de Meta, proveedor de SMS) se cobra por mensaje (tarifas para Perú por confirmar); ese costo lo pagaría la municipalidad a escala. La notificación de la app y el perifoneo siguen simulados.
- **Arequipa fuera de cobertura**: el dominio es Áncash / Cordillera Blanca.
- **Base de datos:** las firmas van a SQLite. En un host gratuito, el disco se borra al reiniciar y el historial se pierde; para uso real hace falta una base persistente (el esquema de Supabase está listo y probado en local: `experiments/logs/p6_operador_supabase.txt`).
- **Escala:** el cálculo no crece con la población. El modelo corre una vez por región en segundos y entrega todo el dominio de 3 km, así que sumar distritos dentro del dominio cuesta casi cero. Lo que crece es el reparto, y por eso se priorizan canales de uno a muchos (un mensaje por grupo o canal de distrito, perifoneo y radio). Llevarlo a otra región exige un WRF de entrenamiento de esa zona.
- **Despliegue:** Sin despliegue público (decisión del equipo, 8-dic): Hugging Face respondió «402 Payment Required» al crear el Space, porque los Spaces con Docker en CPU gratuita ahora exigen la suscripción PRO. Las bases permiten entregar el producto con un README para ejecutarlo en local; el despliegue es opcional. La imagen Docker está probada y `deploy/construir_space.sh` arma la carpeta del Space, por si se contrata un host. Sin servidor público, el enlace de los mensajes (`NINA_ENLACE`) solo abre en la red donde corre la app.
