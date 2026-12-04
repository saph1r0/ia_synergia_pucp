# Qasa: prototipo local del producto escolar

Consulta de una mañana para una escuela o punto dentro del dominio. Aún no es el
producto final del hackathon: falta conectar el ensamble #17 con GFS actual y
calibrar el motor de recomendación. El nombre Qasa es provisional.

## Probar con la referencia histórica oficial

Desde la raíz del repositorio, en PowerShell:

```powershell
.\.venv\Scripts\python.exe app/qasa.py --mapas data/train.npz --fuente wrf-referencia --nombre "Punto de demostración (no escuela verificada)" --lat -9.5 --lon -77.5 --altura 3800 --fecha 2024-06-24
```

Requiere Python y NumPy (`python -m pip install numpy` si no tienes un entorno).
El punto y su altura son datos de demostración: no pertenecen a una escuela verificada.
Usar `--nombre`, `--lat`, `--lon` y `--altura` para consultar una ubicación documentada.

La consulta selecciona las 06, 07 y 08 h de Perú (UTC-5), la celda más cercana y los
centros de celdas del entorno dentro de 5 km. Incluye temperatura, humedad y
velocidad del viento. El ajuste opcional de altura de 4.2 K/km proviene del plan
del equipo; debe validarse. El entorno no equivale a una ruta real ni predice
el punto exacto más frío del camino.

## Abrir la interfaz local

Desde la raíz del repositorio, en PowerShell:

```powershell
.\app\iniciar.ps1
```

Alternativa si no se pueden ejecutar scripts PowerShell:

```powershell
.\.venv\Scripts\python.exe -m app.servidor
```

Abrir `http://127.0.0.1:8765/`. Para detener, Ctrl+C en la terminal.
Solo escucha en la propia computadora. No requiere Flask, Streamlit ni Node para
funcionar: utiliza NumPy y la biblioteca estándar de Python. Para preparar un
entorno nuevo: `python -m venv .venv`, luego
`.\.venv\Scripts\python.exe -m pip install numpy`.

Funciones implementadas:

- Selección de provincia, escuela y fecha entre las 122 mañanas históricas completas.
- Temperatura, humedad y viento de 06 a 08 h, gráfico y condiciones del entorno.
- Aviso con vista previa. La directora puede comunicar que mantiene el horario
  habitual o indicar una nueva hora. El navegador permite copiar el aviso y, en
  dispositivos compatibles, abrir el menú de compartir para escoger WhatsApp.
- Los avisos de horario basados en fechas históricas o mañanas ya iniciadas se
  identifican como simulación. La escuela y la fecha seleccionadas se guardan en
  la dirección de la consulta para recuperar la vista al recargar.
- Vista de las 26 escuelas, ordenadas por temperatura, y esquema de sus ubicaciones.
- Estilo de impresión para guardar la consulta en PDF desde el navegador.
- Observaciones voluntarias guardadas solo en `app/salidas/retroalimentacion.jsonl`,
  identificadas como declaraciones no verificadas, separadas del entrenamiento.

Actualmente utiliza `data/train.npz`: no ejecuta el #17. La interfaz indica
referencia histórica WRF y no asigna retrasos, semáforos ni confianza calibrada.
Para usar mapas reales del modelo cuando llegue el adaptador:

```powershell
.\.venv\Scripts\python.exe -m app.servidor --mapas ruta/mapas.npz --fuente modelo --modelo-id VERSION_CONFIRMADA
```

El NPZ debe cumplir el contrato descrito abajo. La equivalencia con Kaggle se
comprueba ejecutando los checkpoints con el GFS oficial y comparando las salidas.
Los 18 archivos de predicciones guardadas del equipo ya permitieron reconstruir
exactamente las 646 800 filas del CSV #17 y reproducir el CV de 0.5048. La
ejecución de los checkpoints con entradas nuevas sigue pendiente.

### Catálogo de escuelas

`app/catalogo_escuelas.json` contiene una selección reproducible del padrón MINEDU
del 25 de noviembre de 2026: 10 locales de Huaraz, 10 de Recuay y 6 de Carhuaz.
Se seleccionaron servicios públicos, rurales, activos, de primaria/secundaria,
con coordenadas dentro del dominio y celda DEM de al menos 3500 m.

Fuente: https://escale.minedu.gob.pe/documents/10156/958881/Padron_web_20261125.zip

Las coordenadas son del padrón, no verificadas en campo. No contiene la altura
real de las escuelas; por eso `altura_m` es nulo y no se aplica ajuste de altura.
La altura de la celda se conserva en otro campo. El catálogo excluye director,
teléfono, correo y datos de estudiantes. Los nombres pueden repetirse entre
servicios/locales: el identificador es código modular + anexo.

Para reproducir la selección, descargar el ZIP oficial y ejecutar:

```powershell
.\.venv\Scripts\python.exe app/importar_escuelas.py --zip RUTA_AL_ZIP_OFICIAL
```

El archivo de salida conserva la URL y el SHA-256 de la descarga. El importador
lee el DBF con la codificación OEM 850 declarada en su cabecera, sin instalar
lectores de hojas de cálculo. El ZIP original permanece fuera de Git.

Pruebas de consulta y HTTP local:
`.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"`.

Guarda el detalle y un mensaje compartible en `app/salidas/consulta_escolar.json`.
La salida histórica se identifica como WRF de referencia, nunca como pronóstico
actual. No asigna retrasos ni niveles de confianza sin calibración.

## Contrato para integrar el modelo

El adaptador del ensamble deberá exportar un NPZ con:

- `Y`: `(N, 70, 35, 4)`, orden RH (%), T (K), U y V (m/s), fila 0 al sur.
- `times`: `N` cadenas `YYYYMMDDHH` UTC, sin duplicados.
- El mismo `static.npz` y orden de coordenadas usados en entrenamiento.

Entonces se consulta con `--fuente modelo --modelo-id <version>` y `--mapas <archivo>`.
La fuente es declarada por quien exporta: este lector no certifica que el archivo
fue producido por el #17. Hay que comprobar la reproducción del CSV antes de usarlo
en la entrega. No usar `data/test.npz` directamente: no contiene `Y`.

## Próximos pasos

1. Conseguir el paquete de inferencia completo del #17 y validar sus predicciones.
2. Conectar Open-Meteo con caché y cobertura temporal del contexto que usa el modelo.
3. Incorporar una lista verificada de escuelas y el trazado de la ruta protagonista.
4. Calibrar la decisión y la confianza con predicciones fuera de muestra.
5. Añadir la interfaz de consulta y la vista de la UGEL.

Pruebas: `python -m unittest discover -s tests -p test_qasa.py`.

## Revisión de planes y estado real (3 de diciembre de 2026)

Fuentes contrastadas: `analisis_producto_negocio.pdf` (1 de diciembre),
`ideas_usuarios_originales.pdf` (1 de diciembre) y `PLAN_PRODUCTO.md`
(2 de diciembre), compartidos por el usuario desde Downloads. Sus propuestas son
insumos de diseño; los contactos, presupuestos y resultados que plantean todavía
requieren verificación. No se han enviado mensajes a terceros.

El análisis inicial prioriza quemas y el modelo #15. El anexo amplía las opciones
y recomienda considerar escuela/UGEL. El plan posterior integra esas ideas:
escuela como núcleo y quemas como segundo mensaje opcional. Seguimos ese orden.
Salud y seguro agrícola quedan como posibilidades de expansión; riego,
fumigación, helicópteros, hielo vial, glaciares y humo no entran en este MVP.

### Nueva evidencia tras el pull del 3 de diciembre

Se integró `experiments/producto_analisis_economico.md` desde `feat/product-mau`
(commit a9d2e2e). Es una investigación económica nueva, no una revisión explícita
del alcance de `PLAN_PRODUCTO.md`. Prioriza avisos de incendio por rentabilidad
esperada y sitúa las heladas agrícolas en segundo lugar. La decisión escuela/UGEL
del plan permanece como alcance de esta implementación hasta que el equipo la cambie.

Puntos que sí añade:

- Diferenciar usuario que recibe el mensaje del cliente institucional que podría pagar.
- Evaluar costo completo, adopción y acciones del usuario, no solo precisión meteorológica.
- Mantener separados el perjuicio por frío en escuelas y el daño a cultivos: son
  decisiones, usuarios, temporadas e indicadores diferentes.

Límites encontrados al contrastar:

- El Informe Defensorial 225 es de septiembre de 2024. La cifra de US$57.9 M
  se cita allí a partir de prensa; no presentarla como un cierre anual auditado.
- Comparar pérdidas con presupuesto de prevención no mide cuánto evitaría nuestra app.
- El cálculo de equilibrio con 2-3 incendios evitados es un escenario del autor:
  usa daños promedio, valoración social de vidas y costo de mensajería; no es ROI
  demostrado ni presupuesto total de desarrollo, operación y adopción.
- El informe CIES/MEF sí estudia asistencia escolar y frío; respalda investigar
  el problema, pero no demuestra que nuestros retrasos recuperen clase o eviten daño.
- El documento no calcula el retorno económico específico de una escuela/UGEL;
  por tanto, su ranking no es una comparación medida entre quemas y nuestro MVP escolar.
- `informe_D10_viento.md` evalúa el ridge de la submission #1, no el ensamble #17.
  No trasladar sus errores por zona/hora como confianza calibrada del modelo final.
- La temporada de test y el score público no certifican el comportamiento operativo
  ante incendios ni fuera del período entrenado.

Fuentes primarias contrastadas:
https://www.defensoria.gob.pe/wp-content/uploads/2024/09/Informe-Defensorial-n.%C2%B0-225-Incendios-forestales.pdf
https://www.mef.gob.pe/contenidos/archivos-descarga/Efectos_Heladas_Friajes_Informe_final.pdf
https://meetingorganizer.copernicus.org/EMS2018/EMS2018-858.pdf

Orden técnico vigente: C0 (paquete e inferencia reproducible del mejor envío
confirmado), C1 (GFS actual/histórico con caché), y cierre de C2-C5 (escuelas,
entorno, calibración y mensajes). El descargador y la interfaz existentes son
avances parciales; todavía no cierran C0 ni C1 de punta a punta.

### Selección del modelo

Usar el mayor score confirmado, no el número de submission más alto.
Tras actualizar las referencias remotas el 3 de diciembre, el registro disponible
(`experiments/HISTORIAL_LB.md` y `experiments/registor.md`) indica:

| Modelo | Evidencia disponible | Decisión |
|---|---|---|
| #17 | LB público 0.51503 | Base provisional: mayor score confirmado en el registro |
| #18 | Más semillas FNO; preparado pero no enviado según el registro | No tiene score público confirmado aquí |
| #18b | LB público 0.51409 | Inferior al #17 |

Esto no es una consulta autenticada al leaderboard. Pedir al equipo el nombre
exacto del CSV, score y fecha del mejor envío vigente. Si existe uno superior,
actualizar la receta, el paquete y la prueba de reproducción juntos. El producto
debe usar el mismo modelo de una submission final seleccionada.

### Orden de trabajo y criterios de cierre

| Paso | Estado comprobado | Falta para cerrar |
|---|---|---|
| 0. Alcance | Escuela/UGEL según el plan más reciente | Validar con un director cómo toma la decisión y confirmar norma aplicable en Áncash |
| 1. Inventario de inferencia (C0) | Checkpoints identificados en Drive. La mezcla de predicciones guardadas reproduce el CSV #17 fila por fila | Verificar el conjunto exacto de checkpoints y preparar la normalización y las entradas ridge para inferencia |
| 2. Inferencia exacta (C0) | No implementada en la aplicación | Ejecutar desde GFS oficial, comparar con CSV y documentar tolerancia, discrepancia máxima y hardware |
| 3. GFS actual e histórico (C1) | Descarga actual de 72 h útiles verificada con contexto temporal y caché de 6 h. La app consulta WRF histórico | Ejecutar el #17 con el GFS actual y comprobar la vigencia de los mapas en la app |
| 4. Escuelas y entorno (C2/C3) | Catálogo oficial de 26 escuelas y consulta por celda/entorno | Altura real del local, verificación con usuario, escuela protagonista y ruta real |
| 5. Recomendación (C4) | No calibrada; salida sin retraso | OOF horarias, umbrales evaluados fuera de muestra, horario de entrada, rango autorizado, confianza y comparación contra regla fija |
| 6. Mensajes y consulta (C5/C6) | Pantalla local con fuente/fecha, gráfico, mensaje y JSON | Prueba con director y posterior conexión al modelo confirmado |
| 7. Complementos (C6-C9) | Vista UGEL, impresión PDF y registro local de observaciones | Quechua revisado y validación de uso; quemas solo si el núcleo pasa el corte del sábado 5 a las 18:00 |
| 8. Entrega | README y reporte principales siguen como plantillas | Notebook final, pesos accesibles, dependencias fijadas, instalación limpia, video <=5 min y formulario |

La consulta histórica implementada es una parte de C3/C5, no el cierre de C0
ni un producto completo. Los siete tests verifican el software, no la precisión
meteorológica ni la utilidad de las recomendaciones.

### Detalles que impiden avanzar con supuestos

- Las OOF habituales evalúan 00,03,...,21 UTC. De las 06/07/08 h de Perú,
  solamente las 07 h están en esas horas oficiales. Pedir predicciones horarias
  fuera de muestra para 11/12/13 UTC (por ejemplo, salidas `oof_all_idx` y
  `oof_all_P` de `--pred-todas`). No interpolar objetivos para simular evidencia.
- El CSV de Kaggle contiene solo las horas evaluadas; no basta como entrada
  para la consulta completa de 06 a 08 h ni reemplaza un adaptador de inferencia.
- La calibración de umbral debe mantener fijo el evento de referencia
  (p. ej., WRF < 0 °C), e informar TP/FP/FN/TN y la definición de falsa alarma.
  Las cifras del plan no son resultados reproducidos en esta copia.
- Resolver decisiones de 15/30 minutos con mapas horarios exige una regla
  explícita y validada. No presentar interpolación como resolución temporal medida.
- Una celda de 3 km no observa una parcela, un aula ni el trayecto exacto.
  El ajuste por altura no agrega observaciones ni está validado aún.
- La dispersión entre semillas no equivale a una probabilidad calibrada.
- Temperatura y RH no bastan para certificar helada blanca/negra o daño real.
- Confirmar el uso de contexto t+1/t+2, y la política de correcciones de julio
  al operar en diciembre, antes de cerrar modelo y reporte.

### Mensaje listo para pedir el paquete al responsable del modelo

> Estamos integrando el producto escolar. Queremos usar el modelo con mayor score
> confirmado: en el repo es #17 (0.51503); #18 figura sin enviar. ¿Hay un envío
> posterior mejor? Comparte por favor nombre del CSV, score y fecha.
>
> Necesitamos un enlace a un ZIP/carpeta o repositorio que permita inferencia sin
> reentrenar: código `predecir(X, times, static)`, todos los checkpoints del ensamble,
> arquitectura y configuración por miembro, estadísticos de normalización, ridge
> M1/M1w con coeficientes y preprocesamiento, pesos exactos de mezcla, recortes y
> correcciones finales. Incluir dependencias/versiones, instrucciones de carga,
> orden de variables, orientación de grillas y contexto temporal requerido.
>
> Para verificarlo necesitamos el CSV enviado a Kaggle y una prueba que lo reproduzca
> sobre `test.npz`, indicando tolerancia numérica. Para calibrar el producto necesitamos
> además predicciones fuera de muestra F1/F2/F3, con índices/fechas y cobertura de
> 06/07/08 h locales. Los NPZ OOF/test son útiles para evaluación, pero no sustituyen
> los coeficientes ni el código para predecir GFS nuevo. Si falta algo, indícalo.

En el #17 la receta documenta 75 checkpoints (6 U-Net x 10 semillas y 3 FNO x 5).
Si cambia el mejor modelo, confirmar el inventario en lugar de asumir ese número.
No hacen falta estados del optimizador para inferencia. No incluir credenciales,
tokens ni datos personales en el paquete.

Con el inventario confirmado, el siguiente trabajo de código es el adaptador C0.
Mientras llega, se puede verificar la lista de escuelas y preparar la evaluación;
no se reemplaza el modelo por interpolación ni se inventan umbrales para completar
visualmente el flujo.
