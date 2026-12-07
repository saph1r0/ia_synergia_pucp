# Contexto funcional y límites

Revisión: 6 de diciembre de 2026. Este archivo es una base fechada; no reemplaza las instrucciones nuevas ni el plan actualizado.

## Fuentes del proyecto

En el repositorio, consultar `plan.md`, `abordaje-problema-friccion-venta.md`, `PRODUCT.md` (solo contenido funcional), `docs/modelo/HISTORIAL_LB.md`, la receta `submissions/*.json` seleccionada y los contratos del adaptador. Si un archivo solo existe en otra rama, leerlo con `git show rama:ruta`; no hacer merge o checkout para consultar contexto.

Base funcional leída: `origin/feat/soph123`, commit `918439a658b1a215a9ecdc2bf83a8d5d17df7e7b`. Historial del modelo contrastado en `origin/feat/product-mau`, commit `61dd2a0`. Estos commits son referencias, no versiones que deban imponerse para siempre.

Qasa y su flujo escuela/UGEL están descartados por instrucción del usuario. **Selección vigente, 6-dic-2026:** `output/diseno/v2/exploracion-ihc.html` es la base institucional elegida, con mapa refinado. Las demás propuestas generadas fueron eliminadas; Consulta guiada fue descartada. **La vista del usuario final sigue pendiente de diseño y validación.** No dar por aceptado un flujo rural anterior ni generar más alternativas sin que se soliciten. Sophia y el proyecto IHC son referencias. No trasladar NW-1 a la versión científica del modelo: es una identificación del diseño.

## Núcleo del proyecto

El modelo transforma GFS regional de aproximadamente 27 km en RH, T, U y V sobre una grilla de 70 × 35, aproximadamente 3 km, en el dominio fijo de Áncash/Cordillera Blanca. Aprende a emular WRF; WRF es una simulación de referencia, no medición en campo. El producto debe ejecutar el modelo de la submission final seleccionada con GFS de Open-Meteo como entrada y el mismo preprocesamiento. No sustituir el ensamble por un miembro ligero sin resolver la equivalencia requerida.

Contrato interno: RH en porcentaje, T en kelvin y U/V en m/s; fechas en UTC; GFS con fila cero al norte y WRF/DEM con fila cero al sur. Para presentar al usuario: °C, viento con unidad explícita y fecha/hora de Perú (`America/Lima`). La velocidad se deriva de U/V; no equivale a ráfagas. No ofrece lluvia, humedad del combustible, focos de calor o diagnóstico de un incendio.

El dominio aproximado es latitud −10.26 a −8.40 y longitud −78.03 a −77.10. Una celda no representa una parcela exacta. Arequipa es una expansión pendiente, no cobertura disponible. La resolución temporal de una salida concreta debe verificarse: el export del prototipo contiene lecturas separadas y no demuestra cada hora intermedia.

## Funcionalidades vigentes: Nina Willay

El plan de Sophia se centra en condiciones meteorológicas que favorecen la propagación del fuego asociado a quemas agrícolas, con piloto Carhuaz/Marcará y Yungay.

| Necesidad | Función que debe sobrevivir al rediseño | Dependencia o límite |
|---|---|---|
| Entender condiciones locales | Elegir zona sin registro, consultar fecha, nivel y lecturas disponibles; explicación sencilla | Geolocalización opcional con alternativa manual; coordenadas aproximadas por verificar |
| Comunicar a población rural | Mensaje entendible, compartir y acceso a explicación; audio/quechua previstos | Idioma, nombre y audio requieren revisión por hablantes; no simular una traducción validada |
| Priorizar actuación municipal | Revisar zonas, condiciones y evidencia; preparar y editar el aviso | No asignar probabilidad calibrada inexistente |
| Mantener control institucional | Revisar, aprobar, distribuir y consultar historial de estados | Separar preparado, aprobado, enviado y recibido; la simulación no prueba entrega |
| Mostrar el aporte del modelo | Comparar GFS y modelo en la misma fecha, hora, variable, escala y referencia | Métricas acotadas a su muestra, región, versión y método |
| Avisar con anticipación | Distribución propuesta a las 18 h solo para zonas que cumplan una regla validada | Fatiga de alertas, duplicados, actualización y fallo de canal pendientes |

El agricultor requiere poco texto y acceso desde teléfono; el operador municipal necesita revisión y trazabilidad en escritorio y móvil. Sus nombres ficticios y los supuestos sobre dispositivos, idioma y hábitos no equivalen a entrevistas reales. Que la municipalidad sea un cliente objetivo no demuestra contrato ni presupuesto.

## Evidencia y pendientes que afectan al diseño

`prototipo/datos/semaforo.json` se generó con `experiments/p2_zonas_piloto.py`: un miembro t3c, no el ensamble #24; umbrales FFWI ilustrativos (20 y 40); agrupación espacial aproximada. Junio de 2024 contiene evaluación fuera de muestra frente a WRF. Julio/agosto de 2024 contiene salidas históricas sin WRF para medir acierto.

El log `experiments/logs/p2_zonas_piloto.txt` mide acuerdo del aviso binario con WRF de 86.2 % en Marcará, 86.3 % en Carhuaz y 87.3 % en Yungay en las lecturas evaluadas de junio. No son probabilidades de que ocurra un incendio, ni confianza calibrada de un aviso individual. El mismo log muestra señales en 46.5 % de las lecturas de 10/13/16 h de Marcará en julio/agosto; no equivale al porcentaje de días ni prueba incendios reales.

En el historial remoto consultado #24 tiene score público 0.52100; #25 tiene 0.52082. El ranking no mide por sí solo utilidad ni riesgo local. La selección final, inferencia operativa, latencia CPU, calibración y funcionamiento fuera del régimen entrenado deben comprobarse antes de presentarlos como resueltos.

El plan propone dos niveles rurales y tres institucionales. Mantén esa simplificación como hipótesis funcional, pero evita «sin peligro»: propone «Sin señal elevada en estas lecturas» y documenta el cambio de texto para revisión. Un nivel bajo nunca significa permiso de quema. No derives recomendaciones como «termina antes de las 10» sin una regla local validada.

La inferencia y el canal real no se ejecutan al crear maquetas. Carga y contraste de fuentes no autorizan entrenamientos, envíos externos, despliegues ni push.
