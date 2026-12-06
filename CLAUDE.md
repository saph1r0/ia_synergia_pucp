# CLAUDE.md · SynergIA · Hackathon IA PUCP 2026

> Contexto mínimo para cada sesión. El detalle se consulta **bajo demanda** (ver §5); no se vuelca aquí.
> Ramas del producto: `feat/product-mau` (base) y `feat/soph123` (plan y prototipo). Última actualización: 2026-12-05.
> **Fuente de verdad del producto: `plan.md`.** El porqué (problema, usuarios, venta): `abordaje-problema-friccion-venta.md`.

> **Actualización de diseño, 6-dic:** el usuario eligió `output/diseno/v2/exploracion-ihc.html` como base institucional, con el mapa refinado. Las demás propuestas generadas fueron eliminadas. La vista del usuario final queda pendiente; no reutilizar Consulta guiada, descartada. Ver `output/diseno/v2/ESTADO_DISENO.md`. Las referencias al prototipo de Sophia más abajo son antecedentes, no la selección visual vigente.

## 0. Cómo trabajar (obligatorio)
1. **Explicar en lenguaje claro.** Cada término técnico (RMSE, U-Net, GFS, WRF, FFWI…) se explica en una frase sencilla la primera vez.
2. **Cero datos inventados.** Toda cifra del repo lleva su ruta. Toda cifra externa lleva su fuente. Lo no comprobado se marca **[SUPUESTO]** o **[POR VERIFICAR]**. Si falta un dato, se pregunta.
3. **Pedir confirmación antes de** acciones destructivas o costosas: subir a Kaggle (10 por día), borrar o sobrescribir pesos en `models/`, `push`, `merge`, reescribir `README.md` o `REPORTE_PRODUCTO.md`, o lanzar entrenamientos largos.
4. **No se programa sin un plan aprobado** (`plan.md`). Flujo: plan → prototipo → `acceptance.md` → backend → construcción → despliegue. **Fase actual: prototipo** (`prototipo/`, HTML estático; aún sin backend ni el modelo conectado).
5. **Datos del prototipo:** solo salidas reales del modelo (`prototipo/datos/semaforo.json`, generado por `experiments/p2_zonas_piloto.py`), con la etiqueta de su origen. Nada de números inventados en pantallas.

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
| Evidencia de decisión (incendios) | Semáforo FFWI que compara GFS, modelo y WRF en junio de 2024: dominio y **zonas piloto** (ver §3) | `experiments/p1_decision_quema.py` (apunta a `oof/c_t3c.npz`; el archivo real es `oof/f_t3c.npz`) · `experiments/p2_zonas_piloto.py` → `experiments/logs/p2_zonas_piloto.txt` |
| Plan y prototipo | `plan.md` aprobado; **prototipo HTML construido** (Mi zona, Parte del día, Mapa vivo) con datos reales de 2024; se abre con doble clic en `prototipo/index.html`. **Riesgo:** el modelo marca ámbar casi todas las tardes de jul–ago → calibrar los umbrales (`plan.md` §7b) | `plan.md`, `prototipo/`, `DESIGN.md`, `PRODUCT.md` |
| Pesos | `models/` desactualizado (el README describe la #3); hay `.pt` sin commitear | `models/README.md` |
| Reporte | `REPORTE_PRODUCTO.md` vacío | raíz |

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
- Pesos > 100 MB → GitHub Release o dataset de Kaggle con enlace. La latencia en CPU **no está medida**.

## 5. Consultar bajo demanda (no cargar todo)
| Archivo | Para qué |
|---|---|
| **`plan.md`** | Qué hace la app, quién la usa, las funciones del MVP, las fases y la aceptación (fuente de verdad) |
| **`abordaje-problema-friccion-venta.md`** | El problema específico, los usuarios, qué nos diferencia, interfaces sin fricción y la venta económica y social |
| `prototipo/` · `DESIGN.md` · `PRODUCT.md` | Prototipo HTML clicable (Mi zona, Parte del día, Mapa vivo), su sistema visual «Hoja técnica» (NW-1) y el resumen del producto para el diseño |
| `interfaz-virtual-telefono-laptop.md` · `propuestas-producto-interfaz-incendios.md` · `usuarios-incendios-beneficio.md` | Bocetos, banco de ideas y beneficio por usuario (antecedentes del plan) |
| `RESUMEN-feat-soph123.md` | Qué se hizo en la rama `feat/soph123` |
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
