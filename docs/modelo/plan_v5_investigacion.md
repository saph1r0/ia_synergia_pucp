# Plan v5.1 · qué estamos haciendo y qué docs/referencias/papers buscar (para Sophia y el equipo)

**SynergIA · 29-11-2026, 18:30.** Resume el plan en marcha para pasar del #9 (LB 0.51014, puesto 12) hacia 0.525
(1.º del público). Reglas y resultados al detalle: `registor.md` (sección "Plan v5.1"). Ideas de Mauricio:
[`propuestas_sub10.md`](propuestas_sub10.md). Guía general: [`MEJORAS_EQUIPO.md`](MEJORAS_EQUIPO.md). Lista de docs/referencias/papers con
enlaces: [`../papers/README.md`](../papers/README.md) (los nuevos están en la sección "Plan v5.1").

---

## 1. Qué le falta al modelo (medido sobre F2 + F3, la validación de junio)
| hallazgo | número | qué implica |
|---|---|---|
| Sumar a la mezcla cualquiera de los ~60 modelos ya entrenados | ninguno da +0.001 en F2 y F3 | los modelos viejos no sirven: hace falta algo nuevo |
| Errores de los 6 miembros de la mezcla | correlación 0.94–0.97 | **falta diversidad**: con ρ = 0.90 y la misma calidad, la mezcla ganaría ~+0.012 |
| El WRF se reinicia a las 00 UTC | score 0.84 a las 00 UTC → 0.44–0.46 entre las 06 y las 12 | el error crece durante el día y la red solo ve t−2..t+2 |
| Sesgo medio del dominio en cada hora | valdría +0.019 si se conociera | pero un ridge con resúmenes del GFS no lo predice (F2 −0.002 / F3 +0.002) |
| Error del viento en el mapa | 20 patrones (EOF) explican solo el 60 % | es detalle local: valles y crestas del oeste, 1,800–3,250 m |
| Test frente a validación | 50 % de horas con viento fuerte frente a 33 % | el viento fuerte del este en días secos es lo que más pesa en el test |
| Desplazar el GFS al predecir (TTA) | empeora (F3 −0.003 a −0.010) | la posición exacta del GFS es información, no ruido |

Lo que **ya se probó y no sirvió** está en `MEJORAS_EQUIPO.md` (sección 3). No vale la pena buscar más de eso: inflar el
viento, pérdidas para extremos, recalibrar, historia larga del GFS como canales, resúmenes diarios, Optuna, más épocas.

---

## 2. Ideas y estado (se actualiza en `registor.md`)
| id | idea | estado | docs/referencias/papers que la respaldan |
|---|---|---|---|
| I4 | Pesos de la mezcla ponderados hacia el régimen del test | junio +0.0006 / +0.0004, pero F1 −0.0001 y LB igual: **sale** | Sugiyama 2007 |
| I3 | TTA con el GFS desplazado | **no pasa** | — |
| I2 | Abrigo del relieve a barlovento y sotavento según la dirección del viento de cada hora | **no pasa** (F2 −0.0024 / F3 −0.0040) | Winstral 2002, Dujardin y Lehning 2022, Le Toumelin 2023, Lian 2024 |
| I1 | U-Net con ConvGRU que recorre el día desde el reinicio de las 00 UTC | **no pasa** (versión Angelo): F2 +0.0019 / F3 −0.0134 sola; en la mezcla +0.0013 / −0.0007. Falta la versión de Mauricio | Shi 2015, Ballas 2015, Afshari 2023, DL4DS, Höhlein 2020 |
| I5 | Par de U-Net con aprendizaje de correlación negativa | **no pasa**: igual a t3c con 5 redes; en la mezcla +0.0001 / −0.0001 | Liu y Yao 1999, Brown 2005, Reeve y Brown 2018, Krogh y Vedelsby 1995 |
| I7 | Pseudo-etiquetas en el test (Noisy Student), solo con simulación honesta | pendiente: confirmar las bases | Xie 2020, Ruder y Plank 2018 |
| I6 | Bagging por semanas | si sobra GPU | — |
| C1 | Corregir el sesgo medio de cada hora con un modelo chico | **descartada** (medida) | — |

---

## 3. Qué docs/referencias/papers buscar (preguntas concretas)
Cada paper que encuentren debe responder **una** de estas preguntas con algo que podamos probar en menos de un día y en
una GPU de 8 GB. Que no repita la lista de `docs/referencias/papers/README.md` ni la de `feat/mauricio:docs/modelo/mejoras_bibliografia.md`.

1. **Diversidad barata para ensambles de CNN en regresión.** ¿Qué métodos dan miembros que se equivocan distinto sin
   empeorar? Por ejemplo: subredes independientes en una sola red (MIMO), *snapshot ensembles*, entradas distintas
   por miembro, *deep ensembles* con otra pérdida. Lo ideal es un paper que mida la correlación del error.
2. **Emuladores temporales del WRF o de modelos regionales con pocos datos** (~120 días de train). ¿Cómo regularizan
   una ConvLSTM o ConvGRU para que no memorice días? ¿Usan *teacher forcing*, *dropout* temporal o secuencias cortas?
3. **Descriptores del relieve según el flujo** además de Sx: curvatura en la dirección del viento, pendiente a
   barlovento, canalización en valles (por ejemplo, el ajuste de MicroMet de Liston y Elder 2006). ¿Cuáles pesan más
   en las atribuciones de Wind-Topo o de modelos parecidos?
4. **Por qué una red subestima el viento fuerte con MSE y qué información lo corrige** (no forzando la amplitud): ¿qué
   variables de gran escala anticipan el viento fuerte del este en los Andes (gradiente de presión, chorro de bajo nivel)?
   Ojo: solo tenemos GFS de 4 variables en superficie (RH, T, U, V).
5. **Ciclo diario en montaña:** brisas de valle y montaña, la transición de las 21 UTC (16 h local) y la madrugada.
   ¿Qué estructura de red o qué entrada lo captura mejor?
6. **Adaptación al cambio de régimen** (de abril–junio húmedo a julio–agosto seco y ventoso) sin datos externos:
   *importance weighting*, *test-time adaptation* o normalización adaptativa (AdaBN).

## 4. Cómo mandar lo que encuentren
Con la plantilla de `MEJORAS_EQUIPO.md` (sección 6), en `experiments/idea_<nombre>.md` en su rama, o a Angelo.
Lo importante: **qué error ataca, qué hay que cambiar y cómo se prueba**. Ideas hasta el **jueves 3 de diciembre**.

## 5. Reglas que no se pueden romper
- Solo la data oficial (train, test y static). Ningún dataset externo ni modelo preentrenado con datos de clima.
- Nada de código ni predicciones de otros equipos.
- El producto usa el mismo modelo con el GFS de Open-Meteo: nada que no exista en ese GFS.
