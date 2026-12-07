# Análisis detallado · SynergIA · del modelo al producto contra incendios

**Fecha:** 5-dic-2026 · **Rama:** `feat/product-mau` · **Alcance:** solo investigación y documentación (no se programó nada).
**Convención:** cada dato del repo lleva su ruta. Los datos externos llevan su fuente. **[SUPUESTO]** = hipótesis del equipo; **[POR VERIFICAR]** = dato encontrado pero no confirmado en la fuente primaria.

---

## 0. Resumen en 6 líneas
1. El **modelo es fuerte**: LB público **0.52100** (submission #24), frente a ~0.40 del baseline oficial (`docs/modelo/HISTORIAL_LB.md`).
2. El **producto no existe todavía en esta rama**: `app/` es la plantilla con un `predecir()` de relleno (`app/ejemplo_producto.py:40-60`; archivo eliminado el 6-dic-2026).
3. Ya hay **mucha investigación de producto** (`docs/*.pdf`, `experiments/producto_*.md`) que recomienda **incendios por quema agrícola** como usuario ancla.
4. El modelo **solo cubre Áncash** (Cordillera Blanca). **Arequipa queda fuera del dominio**, así que se presenta como expansión, no como demo.
5. Frente al ciclo del incendio, el modelo solo sirve para **prevención y alerta antes de que haya fuego**. Detección, despacho y evacuación necesitan otras fuentes.
6. «Ya tenemos el modelo, pero no basta» porque: falta la conexión de punta a punta, faltan variables (lluvia, ráfagas, combustible), falta una decisión concreta con umbrales locales y falta un canal que llegue al usuario rural.

---

## 1. Lo logrado hasta la fecha

### 1.1 Qué hace hoy el modelo (en palabras simples)
Toma el **pronóstico global GFS** (una cifra cada ~27 km, gratis, cada 6 h) y lo convierte en **mapas de 3 km** de humedad (RH), temperatura (T) y viento (U este-oeste, V norte-sur), imitando lo que calcularía el modelo físico regional **WRF**, que es caro y lento. Es un **emulador**: aprende del WRF, no de estaciones reales.

| Hito | Score LB público | Qué cambió | Fuente |
|---|---|---|---|
| #1 | 0.42943 | Regresión lineal (ridge) por píxel y hora | `submissions/` + `docs/producto/CONTEXTO_SYNERGIA.md` §8 |
| #3 | 0.48164 | U-Net que corrige el GFS interpolado usando el relieve | `models/README.md` |
| #6 | 0.50479 | Mezcla de varias U-Net | `docs/modelo/HISTORIAL_LB.md` |
| #15–#18 | 0.515 | Se suman FNO (redes de operadores de Fourier) | ídem |
| #21 | 0.51706 | Especialistas para las horas del reinicio del WRF (00–06 UTC) | ídem |
| **#24** | **0.52100** | Núcleos lineales por hora (viento cruzado, 6×6 celdas vecinas) | ídem, `submissions/sub_24*.json` |

### 1.2 Qué funciona
- **Validación honesta:** CV temporal con 24 h de embargo. La CV predice bien el LB (la diferencia se conoce).
- **T es muy buena** (≈ 0.8 K frente al WRF). **RH es aceptable** (≈ 8–9 %) para separar «seco» de «húmedo» (`docs/producto/guias/analisis_producto_negocio.pdf` §2).
- **Ve el relieve:** distingue valle, ladera y cresta, que el GFS mezcla en una sola cifra.
- **La temporada encaja:** se entrenó con feb–jun y se evaluó en jul–ago (seco), justo cuando ocurren los incendios en Áncash (55 de los primeros 101 incendios de 2024 fueron en julio, según `docs/producto/guias/analisis_producto_negocio.pdf` [4]).
- **Ya hay un prototipo de decisión:** `experiments/p1_decision_quema.py` calcula el índice de Fosberg (FFWI) y un semáforo, y compara el GFS crudo, el GFS + sesgo, el modelo y el WRF. **Sus resultados no están guardados en `experiments/logs/`**: hay que correrlo y registrarlo antes de citarlo.

### 1.3 Qué está simulado o incompleto
| Pieza | Estado | Consecuencia |
|---|---|---|
| `app/ejemplo_producto.py` → `predecir()` | **Relleno**: interpolación + 6.5 K/km (`app/ejemplo_producto.py:54-60`) | Hoy el producto **no usa nuestro modelo**: no pasa el filtro previo |
| `app/modelo.py` con la mezcla #24 | **No existe** | Hay que portar la mezcla (muchos miembros y semillas) a la inferencia |
| Pesos en `models/` | README de la #3; hay `f_*.pt` sin commitear; la mezcla completa pesa ~276 MB [POR VERIFICAR, cifra de `docs/producto/guias/analisis_producto_negocio.pdf` §2] | Hay que enlazarlos (Release o Kaggle) |
| Qasa (`feat/downscaling-pipeline`) | Web, escuelas y vista UGEL, pero con **mapas WRF históricos**, sin inferencia | Es reutilizable como armazón web, aunque su tema es heladas |
| `REPORTE_PRODUCTO.md` | Vacío | Entregable obligatorio |
| Latencia en CPU | **No medida** | Riesgo para la demo en vivo |

### 1.4 Por qué «ya está el modelo, pero no es suficiente»
1. **Un mapa no es una decisión.** La rúbrica pide «un usuario concreto y una decisión real» (20 pts). Un mapa de RH no le dice al agricultor si quema mañana a las 9:00.
2. **Faltan variables del fuego:** el modelo no da lluvia ni días secos, ráfagas, humedad del combustible, tipo de vegetación ni focos de calor. Los índices estándar (FWI canadiense, FFWI) usan algunas de ellas.
3. **El viento es la variable más débil** (≈ 1.4–1.5 m/s de error, peor a las 16 h de Lima), y es justo la que gobierna la propagación por la tarde.
4. **Emula al WRF, no a la realidad:** no hay validación contra estaciones. El error real frente al terreno es desconocido [POR VERIFICAR con estaciones del SENAMHI, si se consiguen].
5. **Un solo dominio:** Áncash. Arequipa y el resto del Perú quedan fuera sin un WRF nuevo.
6. **Fuera de temporada:** en diciembre (lluvias) el modelo extrapola y casi no hay riesgo de fuego que mostrar.
7. **Sin canal:** nada llega aún a un celular, una radio o un municipio.
8. **Sin incertidumbre:** la mezcla da una media, y la dispersión entre semillas no está calibrada.

---

## 2. Arquitectura actual (y la que se necesita)

### 2.1 Flujo de datos
```
[Open-Meteo GFS]  --gfs_forecast.py-->  X (horas, 17, 13, 4)  RH %, T K, U, V m/s · fila 0 = norte · UTC
        │  caché .npz (~221 llamadas por descarga; límite 5 000/h en el plan gratis)
        ▼
[Ventanas t−2..t+2]  make_windows() (la plantilla trae solo t−2..t)  ← hay que extenderlo a t+2 [verificar en el notebook]
        ▼
[Modelo #24]  mezcla U-Net / FNO / núcleos lineales + especialistas 00–06 UTC
        │  pesos: models/*.pt · configuración: submissions/sub_24*.json · DEM: data/static.npz
        ▼
Y (horas, 70, 35, 4)  mapas de 3 km · fila 0 = sur
        ▼
[Capa de decisión]  FFWI / HDW + umbrales  (prototipo: experiments/p1_decision_quema.py)   ← NO conectada
        ▼
[Salidas]  mapa · semáforo por celda y hora · parte por distrito · mensaje (WhatsApp/SMS/radio)   ← NO existen
```

### 2.2 Componentes y dependencias
| Componente | Archivo | Dependencias | Estado |
|---|---|---|---|
| Descarga del GFS | `app/gfs_forecast.py` | `requests`, `numpy` | ✅ funciona (plantilla oficial) |
| Datos estáticos | `data/static.npz` (no está en git) | Kaggle | ✅ local |
| Utilidades de datos y CV | `experiments/datos.py` | numpy | ✅ |
| Entrenamiento | `experiments/m7_unet_residual.py`, FNO, `m12_*`, especialistas | torch (MPS/T4) | ✅ |
| Notebook reproducible | `train/submission_notebook.ipynb` | — | ⚠️ hay que alinearlo con la #24 |
| Inferencia del producto | — | torch en CPU | ❌ |
| Capa de decisión | `experiments/p1_decision_quema.py` | `datos.py`, OOF | ⚠️ prototipo offline |
| Interfaz | Qasa (otra rama) | servidor Python + JS | ⚠️ tema distinto |

### 2.3 Puntos críticos y cuellos de botella
1. **Reproducir la mezcla #24 fuera de Kaggle:** muchos miembros, semillas y pesos por variable y por hora. Riesgo de que la app «no sea el mismo modelo». *Mitigación [SUPUESTO]:* la app carga el mismo `.json` de la mezcla y los mismos `.pt`, y se prueba que reproduce el CSV de la submission en `test.npz`.
2. **Tamaño de los pesos (> 100 MB)** → enlace externo y un script de descarga.
3. **Latencia en CPU** de toda la mezcla para 48–72 h → medirla. Si es alta, precalcular cada 6 h (el GFS solo cambia cada 6 h).
4. **Cuota de Open-Meteo** (plan gratis, no comercial) → caché. Para B2G real: plan comercial o NOAA directo.
5. **Régimen estacional:** la demo debe usar una fecha de julio (`get_gfs_forecast(start_date=...)` usa el *historical forecast API*).
6. **Orientación de filas** (GFS con el norte arriba, WRF con el sur arriba): una fuente clásica de errores silenciosos.

---

## 3. Cómo aborda la problemática de incendios (el ciclo completo)

| Fase del ciclo | ¿Lo cubre hoy? | ¿Lo puede cubrir el modelo? | Qué falta / quién lo hace hoy |
|---|---|---|---|
| **Prevención** (decidir no quemar o cuándo hacerlo; campañas focalizadas) | ❌ | **✅ Fuerte**: RH, T y viento por quebrada y hora, de 24 a 72 h antes | Una regla de decisión con umbrales locales, un canal y un aliado institucional |
| **Alerta temprana** (avisar del «día o tarde peligrosa») | ❌ | **✅**: índice HDW/FFWI a 3 km | Las alertas oficiales son regionales (SENAMHI, COER) y por provincia |
| **Detección** (ya hay fuego) | ❌ | ❌ (no ve el fuego) | Focos de calor satelitales (SERFOR, FIRMS, boletín del SENAMHI), vigías y reportes vecinales |
| **Despacho y coordinación** | ❌ | ⚠️ Parcial: el viento de las próximas horas sirve para pre-posicionar brigadas | COER, bomberos, SERFOR/ATFFS, municipalidades |
| **Evacuación** | ❌ | ⚠️ Débil: dirección probable del humo y del frente, con un error de viento alto | INDECI y gobiernos locales. SISMATE (alerta al celular) solo lo activa INDECI |
| **Evaluación de daños** | ❌ | ⚠️ Indirecta: reconstruir las condiciones de la fecha con el GFS histórico | MapBiomas/satélite, COER |
| **Logística** | ❌ | ⚠️ Ventanas meteorológicas para operaciones (helicóptero, brigadas) | FAP, PNP, Ejército |

**Conclusión:** el valor diferencial está **antes de la ignición**, porque la mayoría de los incendios en Áncash y Arequipa son de origen humano (quema de pastos y rastrojos). Es la fase con menos cobertura en Perú: `docs/producto/analisis/producto_problemas_soluciones.md` §1 no encontró un sistema peruano que diga **cuándo** quemar o no por zona y hora.

### Dónde se queda corto frente a Perú y Arequipa
- **Arequipa:** el modelo no la cubre. Además, la ordenanza regional (487, adecuada por la 552) enfoca la **prohibición** de quemar rastrojos, paja y granza [POR VERIFICAR la vigencia en El Peruano: https://busquedas.elperuano.pe/dispositivo/NL/2517386-1]. Un «permiso de quema» sería mal visto: allí el producto debe ser **alerta de riesgo + alternativas a la quema + focalización de la fiscalización y las campañas**.
- **Áncash:** también rige la Ley Forestal 29763 (quemar recursos forestales es una falta muy grave). El marco «ventana de quema» debe redactarse como **reducción de riesgo** y validarse con SERFOR [POR VERIFICAR si en Perú existe la quema agrícola autorizada].
- **Conectividad:** casi el 83 % de los hogares rurales tiene internet (2024, ERESTEL/OSIPTEL, citado en `docs/producto/guias/analisis_producto_negocio.pdf` [27]), pero la cobertura en las punas altas es irregular [SUPUESTO]. La radio y el perifoneo siguen siendo clave.
- **Conducta:** la causa es cultural y económica (preparar la tierra). Un semáforo no basta sin una autoridad o comunidad que lo respalde.

---

## 4. Fundamentos y supuestos

### 4.1 Hechos verificados en el repo
| Hecho | Ruta |
|---|---|
| Dominio: lat −10.264 a −8.403, lon −78.033 a −77.104; DEM de 115 a 5 782 m | `data/static.npz`, `docs/producto/CONTEXTO_SYNERGIA.md` §5 |
| LB público #24 = 0.52100 | `docs/modelo/HISTORIAL_LB.md` |
| El WRF se reinicia a las 00 UTC; el error crece con las horas desde el reinicio | `docs/producto/CONTEXTO_SYNERGIA.md` §7 |
| El viento es ~61 % de la pérdida; la vertiente oeste concentra el 75 % del error de viento; la peor hora es 21 UTC (16 h de Lima) | `docs/modelo/informe_D10_viento.md`, `docs/producto/guias/analisis_producto_negocio.pdf` §2 |
| La RH del WRF baja de 81 % (abr) a 61 % (jun): el test (jul–ago) es más seco | `docs/producto/CONTEXTO_SYNERGIA.md` §7 |
| `predecir()` de la app es de relleno | `app/ejemplo_producto.py:54-60` |
| FFWI implementado con umbrales ilustrativos 20/40 | `experiments/p1_decision_quema.py` |
| Comparación de repos: ninguno de incendios usa downscaling con redes | `docs/producto/analisis/producto_repos_comparacion.md` §1 |

### 4.2 Hechos externos (con fuente; ver el detalle en `docs/producto/propuestas-incendios-arequipa.md`)
- Áncash 2024: 396 incendios, 8 590 ha, 4 muertos; la principal causa es la quema de pastizales (Andina/COER, citado en `docs/producto/guias/analisis_producto_negocio.pdf` [2]).
- Perú 2024 (COEN/INDECI, a noviembre): 1 754 incendios, 63 710 ha de cobertura natural, 14 972 ha de cultivos, 35 fallecidos (https://www.gob.pe/institucion/indeci/noticias/1064254-1754-incendios-forestales-fueron-registrados-en-lo-que-va-del-ano).
- Arequipa 2024: 47–56 incendios y más de 2 400 ha a septiembre, con agosto como pico (22). Según el COER, 3 834 ha en el año [POR VERIFICAR] (El Búho, Gestión).

### 4.3 Supuestos e hipótesis por comprobar
| Supuesto | Por qué importa | Cómo comprobarlo rápido |
|---|---|---|
| Los umbrales de quema prescrita de EE. UU. (RH 30–55 %, viento bajo) sirven en los Andes | Definen el semáforo | Correr `p1_decision_quema.py` sobre julio de 2024 contra los incendios reportados; consultar a SERFOR o bomberos |
| El viento a 10 m del modelo es útil por la mañana (menor error) | Es la recomendación «quema de mañana» | Error por hora en `informe_D10_viento.md` |
| El agricultor cambia de conducta si recibe un aviso | Valor real | 2–3 entrevistas o mensajes a una municipalidad o comunidad |
| El municipio o el COER pagaría (B2G) | Modelo de negocio | Preguntar por la partida de gestión de riesgo (PP 0068) [POR VERIFICAR] |
| La mezcla #24 corre en CPU en minutos | Demo y operación | Medirlo |
| La quema agrícola tiene algún marco legal permitido en Perú | Define «ventana de quema» frente a «alerta» | Consultar con SERFOR/OEFA |
