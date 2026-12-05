# CLAUDE.md · SynergIA · Hackathon IA PUCP 2026

> Contexto mínimo para cada sesión. El detalle se consulta **bajo demanda** (ver §5); no se vuelca aquí.
> Rama de trabajo del producto: `feat/product-mau`. Última actualización: 2026-12-05.

## 0. Cómo trabajar (obligatorio)
1. **Explicar en lenguaje claro.** Cada término técnico (RMSE, U-Net, GFS, WRF, FFWI…) se explica en una frase sencilla la primera vez.
2. **Cero datos inventados.** Toda cifra del repo lleva su ruta. Toda cifra externa lleva su fuente. Lo no comprobado se marca **[SUPUESTO]** o **[POR VERIFICAR]**. Si falta un dato, se pregunta.
3. **Pedir confirmación antes de** acciones destructivas o costosas: subir a Kaggle (10 por día), borrar o sobrescribir pesos en `models/`, `push`, `merge`, reescribir `README.md` o `REPORTE_PRODUCTO.md`, o lanzar entrenamientos largos.
4. **No se programa sin un plan aprobado** (`plan.md`). Hoy la fase es de investigación y documentación.

## 1. Reglas duras del reto (bases v1.3; incumplirlas descalifica)
- El modelo se entrena **solo con la data oficial de Kaggle**. Sin KFold aleatorio: la CV es temporal (F1/F2/F3 con 24 h de embargo).
- El **producto usa el mismo modelo** (los mismos pesos) de Kaggle. El GFS de Open-Meteo (`app/gfs_forecast.py`) es **solo entrada**, nunca data para reentrenar. Una interfaz sobre datos de test **no es producto**.
- Fechas: **8 dic 23:59 (Lima)**, cierre de Kaggle y entregables (A Kaggle · B repo público · C producto · D video ≤ 5 min). 10 dic, finalistas. 12 dic, final en la PUCP.
- La rúbrica tiene 100 puntos: 35 modelo · **20 valor para el usuario** · **15 punta a punta** · 10 originalidad · 10 reproducibilidad · 10 video.

## 2. Estado real (verificado el 5-dic)
| Pieza | Estado | Dónde |
|---|---|---|
| Modelo | Mezcla de U-Net, FNO y núcleos lineales sobre el GFS + relieve. **LB público 0.52100 (#24)** | `experiments/HISTORIAL_LB.md`, `submissions/sub_24*.json` |
| Error típico frente al WRF | T ≈ 0.8 K (la mejor) · RH ≈ 8–9 % · viento ≈ 1.4–1.5 m/s (la más débil, peor a las 16 h de Lima) | `docs/analisis_producto_negocio.pdf` §2, `experiments/registor.md` |
| Producto en esta rama | **Plantilla**: `app/ejemplo_producto.py` con un `predecir()` **de relleno** (no es nuestro modelo) | `app/` |
| Producto en otra rama | «Qasa» (heladas y escuelas, web + vista UGEL) **sin la inferencia real** del modelo | `feat/downscaling-pipeline` (commit `9a30929`) |
| Decisión previa sobre incendios | Semáforo FFWI que compara GFS, modelo y WRF en junio (sin log guardado) | `experiments/p1_decision_quema.py` |
| Pesos | `models/` desactualizado (el README describe la #3); hay `.pt` sin commitear | `models/README.md` |
| Reporte | `REPORTE_PRODUCTO.md` vacío | raíz |

## 3. Foco del producto: incendios (por quema agrícola)
- **Dónde funciona el modelo:** solo en un dominio fijo de **Áncash / Cordillera Blanca** (lat −10.26 a −8.40, lon −78.03 a −77.10; 70×35 celdas de 3 km). **Arequipa queda fuera**: el modelo **no** puede dar mapas de Arequipa. Para llevarlo allá hace falta un WRF de entrenamiento de esa región.
- **Decisión del equipo:** la demo y el producto en **Áncash** (Callejón de Huaylas y Cordillera Negra). **Arequipa es el mercado de expansión** y se presenta así, con honestidad.
- **Usuarios en Áncash:** el agricultor o ganadero que quema pastos o rastrojo (jul–oct), la oficina de riesgo de la municipalidad y el COER Áncash, y las brigadas comunales (SERFOR) y los guardaparques (SERNANP).
- **El modelo da:** RH, T y viento U/V a 2–10 m, cada hora, a 3 km. **No da:** lluvia, ráfagas, humedad del combustible ni focos de calor (hay que tomarlos de otras fuentes, solo como capa externa).
- **Ojo legal [POR VERIFICAR]:** en Arequipa una ordenanza regional (487/552) se refiere a la *prohibición* de quemar rastrojos. Allí, el enfoque «cuándo quemar» choca con la norma; conviene «alerta de riesgo + alternativas».

## 4. Restricciones técnicas del producto
- El modelo usa el GFS de t−2..t+2: hay que pedir de 48 a 72 h a Open-Meteo y recortar los bordes. Cada descarga son ~221 llamadas: usar **caché** y refrescar cada 1–6 h.
- Diciembre (lluvias) está fuera del régimen de entrenamiento (feb–jun). La demo debe usar una fecha de julio con `--desde`, más un aviso de «fuera de temporada» en vivo.
- Pesos > 100 MB → GitHub Release o dataset de Kaggle con enlace. La latencia en CPU **no está medida**.

## 5. Consultar bajo demanda (no cargar todo)
| Archivo | Para qué |
|---|---|
| `analisis-detallado.md` | Lo logrado, la arquitectura, el ciclo del incendio, los hechos y los supuestos |
| `propuestas-incendios-arequipa.md` | Marco del ganador, investigación sobre Arequipa y Perú, opciones disruptivas |
| `ddd/` | Bases oficiales v1.3 y el PDF «El reto» |
| `docs/analisis_producto_negocio.pdf` | Las 4 propuestas (A quemas, B heladas, C cumbre, D plataforma), la matriz y el MVP |
| `docs/ideas_usuarios_originales.pdf` | 9 usuarios no obvios (escuelas, salud, riego, rescate…) |
| `experiments/producto_problemas_soluciones.md` | Problemas de Áncash y soluciones existentes (CONAF, ABT, FWI, AFDRS) |
| `experiments/producto_repos_comparacion.md` | Repos abiertos de incendios y heladas, comparados con el nuestro |
| `experiments/producto_analisis_economico.md` | Costo de cada problema y rendimiento de cada solución |
| `experiments/registor.md` · `HISTORIAL_LB.md` · `MODELO_17.md` | Historial del modelo (solo si se toca el modelo) |
| `CONTEXTO_SYNERGIA.md` | Contexto largo del 29-nov (parcialmente desactualizado) |

## 6. Convenciones
- Ramas `feat/<nombre>`, integradas por PR. Nunca se suben `data/`, los CSV ni tokens. Las corridas se guardan con `| tee experiments/logs/<nombre>.txt`.
- Orientación de los datos: WRF/DEM con fila 0 = sur; GFS con fila 0 = norte; columna 0 = oeste. Hora de Lima = UTC − 5.
