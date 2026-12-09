# CLAUDE.md · SynergIA · Hackathon IA PUCP 2026

> Contexto mínimo para cada sesión. El detalle se consulta **bajo demanda** (ver §5); no se vuelca aquí.
> **Rama de entrega: `main`** (8-dic-2026): une el producto (`feat/product-mau`, `feat/soph123`, `feat/angelo-prototipo`) con el modelo de `feat/mau-sophi` (envíos hasta el #45). Finales de Kaggle: **#44** (LB 0.52455) y **#45** (LB 0.52450).
> **Fuente de verdad del producto: `docs/producto/plan.md`.** El porqué (problema, usuarios, venta): `docs/producto/abordaje-problema-friccion-venta.md`.

> **Actualización de diseño, 6-dic:** el usuario eligió `output/diseno/v2/exploracion-ihc.html` como base institucional, con el mapa refinado. Las demás propuestas generadas fueron eliminadas. La vista del usuario final queda pendiente; no reutilizar Consulta guiada, descartada. Ver `docs/producto/ESTADO_DISENO.md`. Las referencias al prototipo de Sophia más abajo son antecedentes, no la selección visual vigente.

> **Actualización de front, 7-dic:** para el pitch, el front es `prototipo/` (Ficha, Mi zona, Parte del día, Mapa vivo) sobre el backend de `app/`. Lee la inferencia real por `/api/aviso` y cumple 32 de 33 casos de `docs/producto/acceptance.md` §7 (falta E1, con personas). La maqueta IHC sigue disponible en `/diseno/exploracion-ihc.html`. Ver la nota del 7-dic en `docs/producto/ESTADO_DISENO.md`.

> **Actualización de front, 8-dic:** el front del pitch pasa a ser **React (`front/`) en `/`**; `prototipo/` queda en `/v1/` y las direcciones viejas (`/agricultor.html`, `/v2/…`) llevan a la vista nueva. Despliegue **sin Supabase** (SQLite). Canal real: **Telegram** (WhatsApp y SMS no son gratis para avisos que salen sin que el agricultor escriba primero). Plan y estado: `docs/producto/plan_integracion_react.md`.

## 0. Cómo trabajar (obligatorio)
1. **Explicar en lenguaje claro.** Cada término técnico (RMSE, U-Net, GFS, WRF, FFWI…) se explica en una frase sencilla la primera vez.
2. **Cero datos inventados.** Toda cifra del repo lleva su ruta. Toda cifra externa lleva su fuente. Lo no comprobado se marca **[SUPUESTO]** o **[POR VERIFICAR]**. Si falta un dato, se pregunta.
3. **Pedir confirmación antes de** acciones destructivas o costosas: subir a Kaggle (10 por día), borrar o sobrescribir pesos en `models/`, `push`, `merge`, reescribir `README.md` o `REPORTE_PRODUCTO.md`, o lanzar entrenamientos largos.
4. **No se programa sin un plan aprobado** (`docs/producto/plan.md`). Flujo: plan → prototipo → `docs/producto/acceptance.md` → backend → construcción → despliegue. **Fase actual: construcción y despliegue** (backend `app/` con el núcleo conectado y probado en local; falta desplegar).
5. **Datos del prototipo:** solo salidas reales del modelo (`prototipo/datos/semaforo.json`, generado por `experiments/p2_zonas_piloto.py`), con la etiqueta de su origen. Nada de números inventados en pantallas.

## 1. Reglas duras del reto (bases v1.3; incumplirlas descalifica)
- El modelo se entrena **solo con la data oficial de Kaggle**. Sin KFold aleatorio: la CV es temporal (F1/F2/F3 con 24 h de embargo).
- El **producto usa el mismo modelo** (los mismos pesos) de Kaggle. El GFS de Open-Meteo (`app/gfs_forecast.py`) es **solo entrada**, nunca data para reentrenar. Una interfaz sobre datos de test **no es producto**.
- **Aclaración escrita de la organización (7-dic, WhatsApp):** (1) **sí** se puede entrenar con el X de `test.npz` (adaptación de dominio, pseudo-etiquetas), siempre que se reproduzca desde el repo; (2) **sí** se puede usar el GFS de t+1 y t+2 para predecir t, pero el producto tiene que funcionar en las últimas horas del pronóstico, donde no hay t+1 (`indice_lag` en `experiments/datos.py` rellena con la hora más cercana); (3) **sí** se puede partir de los pesos de cualquier modelo público; la 7d prohíbe entrenar o ajustar con data que no sea la oficial.
- Fechas: **8 dic 23:59 (Lima)**, cierre de Kaggle y entregables (A Kaggle · B repo público · C producto · D video ≤ 5 min). 10 dic, finalistas. 12 dic, final en la PUCP.
- La rúbrica tiene 100 puntos: 35 modelo · **20 valor para el usuario** · **15 punta a punta** · 10 originalidad · 10 reproducibilidad · 10 video.

## 2. Estado real (verificado el 6-dic)
| Pieza | Estado | Dónde |
|---|---|---|
| Modelo (Kaggle) | Mejor (7-dic, 22:00): **#37, LB público 0.52375** = #31 + dos U-Net con codificador **ResNet-34 y ResNet-18 preentrenados** (ImageNet, torchvision; autorizado por la organización), sin relieve ni lugar (it. 217 y 225: #36 0.52362, #37 0.52375). Quinta tanda (215–234) cerrada; 0.53 no se alcanzó. El producto usa solo el miembro **t3c** (5 semillas), no el ensamble completo | `docs/modelo/HISTORIAL_LB.md`, `docs/modelo/registor.md` (215–234), `experiments/colas/armar_37.sh` |
| Núcleo sin `data/` | **Hecho.** `predecir()` con contexto congelado; reproduce las predicciones de referencia (máx |Δ| 1.1·10⁻⁴). Latencia en CPU: 6.3 s para 72 h y 5 semillas, en una Mac | `app/nucleo.py`, `models/t3c_contexto.npz`, `experiments/logs/nucleo_verificar_congelado_refactor.txt`, `experiments/logs/p3_latencia.txt` |
| Producto (punta a punta) | **Hecho en local.** GFS → núcleo → semáforo por zona → aviso. Generación en vivo con `POST /api/generar` | `app/producto.py`, `app/semaforo.py`, `app/reglas.py`, `app/avisos.py`, `app/api.py` |
| Interfaz (pitch) | **8-dic:** `front/` (React) en `/`: Ficha, `/mi-zona`, `/parte` y `/mapa`, leyendo la API. `prototipo/` (HTML, revisado en acceptance §7) en `/v1/`. En React ya se genera en vivo, la firma completa llega al servidor y Telegram es el canal real (P0 1–4, 8-dic). Falta el token del bot y el despliegue (P1) | `front/`, `prototipo/`, `docs/producto/plan_integracion_react.md`, `experiments/logs/integracion_back_react.txt` |
| Interfaz (maqueta IHC) | Vista institucional alternativa y su Mi zona, servidas en `/diseno/` | `output/diseno/v2/`, `experiments/logs/p4_mi_zona_check.txt` |
| Canal (F4) | Bot de Telegram en modo prueba: envía solo lo aprobado, revalida A2/A3 y no duplica; el enlace abre `/mi-zona`. **Falta el token**. WhatsApp y SMS siguen simulados: no son gratis (8-dic) | `app/canal_telegram.py`, `experiments/logs/f4_telegram_prueba.txt`, `docs/producto/plan_integracion_react.md` §2 |
| Base de datos | Supabase **local**: migración aplicada, RLS activa, prueba de operador pasa. Sin Supabase configurado usa SQLite | `supabase/migrations/20261206180500_init.sql`, `app/almacen.py`, `experiments/logs/p6_operador_supabase.txt` |
| Despliegue | **Pendiente**: falta el token de Hugging Face y el nombre del Space. Imagen Docker probada en local el 7-dic (`experiments/logs/docker_imagen_prueba.txt`). 8-dic: el script del Space ya copia `front/` y los avisos de base están en el repo; la imagen con las rutas nuevas **no se ha probado en Docker** | `Dockerfile`, `deploy/construir_space.sh` |
| Supabase remoto | **Pendiente**: falta `npx supabase login` y el *project ref* | — |
| Evidencia de decisión (incendios) | Semáforo FFWI que compara GFS, modelo y WRF en junio de 2024: dominio y zonas piloto (ver §3) | `experiments/p2_zonas_piloto.py` → `experiments/logs/p2_zonas_piloto.txt` |
| Señal en jul–ago (sin calibrar, D2) | 46.5 % en Marcará · 45.5 % en Carhuaz · 36.4 % en Yungay | `experiments/p5_senal_julio_agosto.py` → `experiments/logs/p5_senal_julio_agosto.txt` |
| Pesos | `models/f_t3c_s0..4.pt` (5 semillas, ~72 MB) y `models/t3c_contexto.npz` | `models/README.md` |
| Reporte y README | Reescritos. Tienen [POR COMPLETAR] para el enlace del Space, el video y los integrantes | `REPORTE_PRODUCTO.md`, `README.md` |
| Notebook reproducible de entrenamiento | **Pendiente** (entregable obligatorio): todavía reproduce el #9, no el #24 | `train/submission_notebook.ipynb` |
| Notebook de punta a punta | **Hecho** (6-dic): data oficial → t3c desde cero → mezcla global del #24 → análisis → producto. Probado en modo `humo`; `rapido` y `completo` sin correr | `train/pipeline_punta_a_punta.ipynb`, `experiments/logs/pipeline_punta_a_punta_humo.txt` |
| Repetibilidad con semillas | Con el código actual, la misma semilla **no** repite el modelo en la GPU; con el modo estricto de PyTorch, sí. Falta activarlo en `m7` | `experiments/r1_determinismo.py` → `experiments/logs/r1_determinismo.txt` |
| Confianza por lectura (A8, 7-dic) | **Hecha en el backend.** Dispersión del FFWI entre las 5 semillas: lectura alta acierta 90.7 % (n = 86), media 80.6 % (n = 175), junio de 2024. Falta mostrarla en la interfaz | `app/confianza.py`, `app/confianza_cortes.json`, `experiments/logs/p7_confianza_cortes.txt` |
| Aporte frente al artículo (R2, relieve, viento; 7-dic) | R2 −40 % de error de viento y −80 % de T frente al GFS. Ablación A13: el relieve como entrada **no** ayuda (quitarlo sube el CV +0.0053; sin relieve ni lugar, +0.0068, 3 semillas). Producto sin cambios; candidato abierto para Kaggle | `docs/modelo/APORTE_R2_VIENTO.md`, `experiments/logs/a12_aporte_r2_viento.txt`, `experiments/logs/a13_ablacion_regiones.txt` |

## 3. Foco del producto: incendios (por quema agrícola)
- **Dónde funciona el modelo:** solo en un dominio fijo de **Áncash / Cordillera Blanca** (lat −10.26 a −8.40, lon −78.03 a −77.10; 70×35 celdas de 3 km). **Arequipa queda fuera**: el modelo **no** puede dar mapas de Arequipa. Para llevarlo allá hace falta un WRF de entrenamiento de esa región.
- **Decisión del equipo:** la demo y el producto en **Áncash** (Callejón de Huaylas y Cordillera Negra). **Arequipa es el mercado de expansión** y se presenta así, con honestidad.
- **Producto:** «Nina Willay» (*aviso del fuego* [POR VERIFICAR el quechua]). Avisa la tarde anterior qué distritos tendrán una tarde en la que un fuego de quema se escapa fácil.
- **Zona piloto (decidida el 5-dic):** provincia de **Carhuaz** (distrito de **Marcará** para la historia) + **Yungay**. Huaraz solo como dato del problema (42 incendios en 2026): ahí el modelo acierta menos.
- **Usuarios (decididos):** **usuario final** = agricultor o ganadero de Marcará/Yungay que quema en jul–oct («Don Teodoro», ficticio) · **cliente que paga** = responsable de Gestión del Riesgo de Desastres de la **Municipalidad Provincial de Carhuaz** («Ing. Rosa», ficticia) [POR VERIFICAR el nombre de la oficina] · tercer actor = brigada comunal · escala = Municipalidad de Yungay, COER Áncash, Arequipa.
- **Niveles:** el agricultor recibe **2 niveles** («tarde peligrosa» = ámbar + rojo / «sin peligro»). La municipalidad ve **3 colores + confianza**. Motivo: el rojo solo no es confiable en una provincia.
- **Evidencia por zona** (junio de 2024, contra el WRF; `experiments/logs/p2_zonas_piloto.txt`):

  | Zona | Peligro detectado GFS → modelo | Aviso de 2 niveles correcto, 10–16 h, GFS → modelo | Rojos detectados (modelo) |
  |---|---|---|---|
  | Marcará | 0.0 → 65.4 % | 64.3 → 86.2 % | 6.2 % |
  | Carhuaz | 0.0 → 68.7 % | 63.8 → 86.3 % | 4.4 % |
  | Yungay | 0.0 → 86.0 % | 63.0 → 87.3 % | 49.2 % |
  | Huaraz | 2.9 → 50.6 % | 47.8 → 76.4 % | 1.3 % (88 % falsos) |
  | Dominio | 3.5 → 68.1 % | 73.2 → 87.2 % | 42.6 % |

  Límites: es junio (no el pico), un solo miembro (t3c), umbrales de EE. UU. y contra una simulación, no contra incendios reales.
- **Lenguaje:** de riesgo, nunca de permiso («el fuego se escapa fácil», jamás «puedes quemar»). Siempre con una alternativa (adelantar a la mañana, cortafuego, incorporar el rastrojo).
- **El modelo da:** RH, T y viento U/V a 2–10 m, cada hora, a 3 km. **No da:** lluvia, ráfagas, humedad del combustible ni focos de calor (hay que tomarlos de otras fuentes, solo como capa externa).
- **Ojo legal [POR VERIFICAR]:** en Arequipa una ordenanza regional (487/552) se refiere a la *prohibición* de quemar rastrojos. Allí, el enfoque «cuándo quemar» choca con la norma; conviene «alerta de riesgo + alternativas».

## 4. Restricciones técnicas del producto
- El modelo usa el GFS de t−2..t+2: hay que pedir de 48 a 72 h a Open-Meteo y recortar los bordes. Cada descarga son ~221 llamadas: usar **caché** y refrescar cada 1–6 h.
- Diciembre (lluvias) está fuera del régimen de entrenamiento (feb–jun). La demo debe usar una fecha de julio con `--desde`, más un aviso de «fuera de temporada» en vivo.
- Pesos > 100 MB → GitHub Release o dataset de Kaggle con enlace. Los 5 pesos (~72 MB) caben en el repo. Latencia medida en CPU: 6.3 s (72 h, 5 semillas) en una Mac; en el host gratuito [POR MEDIR].

## 5. Consultar bajo demanda (no cargar todo)
| Archivo | Para qué |
|---|---|
| **`docs/producto/plan.md`** | Qué hace la app, quién la usa, las funciones del MVP, las fases y la aceptación (fuente de verdad) |
| **`docs/producto/abordaje-problema-friccion-venta.md`** | El problema específico, los usuarios, qué nos diferencia, interfaces sin fricción y la venta económica y social |
| **`docs/producto/plan_integracion_react.md`** | Plan de acción para conectar el backend de `app/` con el front en React: decisiones, lo hecho y lo que falta |
| `docs/producto/reglas-diseno/` | Nueve fichas de reglas de diseño (percepción, color, lectura, memoria) y su revisión contra el front en React |
| `docs/modelo/APORTE_R2_VIENTO.md` | Aporte frente al artículo base: R2, relieve y arranque del WRF, error por piso de Pulgar Vidal, vertiente, latitud y clima, confianza por semillas, ablación A13 y papers |
| **`docs/modelo/RESUMEN_MODELO_24.md`** | Resumen del modelo vigente: hiperparámetros y activaciones de t3c, semillas y repetibilidad, notebook de punta a punta, relación con el artículo base (Carhuancho et al. 2025) y veredicto |
| `prototipo/` · `docs/producto/DESIGN.md` · `docs/producto/PRODUCT.md` | Prototipo HTML clicable (Mi zona, Parte del día, Mapa vivo), su sistema visual «Hoja técnica» (NW-1) y el resumen del producto para el diseño |
| `docs/producto/interfaz-virtual-telefono-laptop.md` · `docs/producto/propuestas-producto-interfaz-incendios.md` · `docs/producto/usuarios-incendios-beneficio.md` | Bocetos, banco de ideas y beneficio por usuario (antecedentes del plan) |
| `docs/producto/RESUMEN-feat-soph123.md` | Qué se hizo en la rama `feat/soph123` |
| `docs/producto/analisis-detallado.md` | Lo logrado, la arquitectura, el ciclo del incendio, los hechos y los supuestos |
| `docs/producto/propuestas-incendios-arequipa.md` | Marco del ganador, investigación sobre Arequipa y Perú, opciones disruptivas |
| `docs/reglamento/` | Bases oficiales v1.3 y el PDF «El reto» |
| `docs/producto/guias/analisis_producto_negocio.pdf` | Las 4 propuestas (A quemas, B heladas, C cumbre, D plataforma), la matriz y el MVP |
| `docs/producto/guias/ideas_usuarios_originales.pdf` | 9 usuarios no obvios (escuelas, salud, riego, rescate…) |
| `docs/producto/analisis/producto_problemas_soluciones.md` | Problemas de Áncash y soluciones existentes (CONAF, ABT, FWI, AFDRS) |
| `docs/producto/analisis/producto_repos_comparacion.md` | Repos abiertos de incendios y heladas, comparados con el nuestro |
| `docs/producto/analisis/producto_analisis_economico.md` | Costo de cada problema y rendimiento de cada solución |
| `docs/modelo/registor.md` · `HISTORIAL_LB.md` · `MODELO_17.md` | Historial del modelo (solo si se toca el modelo). Las iteraciones nuevas se registran en `docs/modelo/registor.md` (antes `experiments/registor.md`); colas en `experiments/colas/`, recetas de envío en `submissions/*.json` |
| `docs/producto/CONTEXTO_SYNERGIA.md` | Contexto largo del 29-nov (parcialmente desactualizado) |

## 6. Convenciones
- Ramas `feat/<nombre>`, integradas por PR. Nunca se suben `data/`, los CSV ni tokens. Las corridas se guardan con `| tee experiments/logs/<nombre>.txt`.
- Orientación de los datos: WRF/DEM con fila 0 = sur; GFS con fila 0 = norte; columna 0 = oeste. Hora de Lima = UTC − 5.
