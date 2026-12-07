# Guía para llevar el LB público de 0.52100 a 0.53 · SynergIA

> 6-dic-2026, noche. Para el equipo. Junta la revisión de las 180 iteraciones (`docs/modelo/registor.md`), del
> artículo base (Carhuancho et al. 2025, `docs/referencias/papers/README.md`), de fuentes externas y un diagnóstico nuevo, solo de lectura y en CPU:
> `experiments/d12_constantes_viento.py` → `experiments/logs/d12_constantes_viento.txt` (en adelante, **D12**).
> Cada cifra lleva su ruta. Lo no comprobado va marcado **[SUPUESTO]**, **[ESTIMADO]** o **[POR VERIFICAR]**.
> **No se subió nada a Kaggle.** Cada envío lo decide el equipo (`CLAUDE.md` §0.3).

**Términos.**
- *RMSE*: el error típico, en las unidades de la variable (raíz del promedio de los errores al cuadrado).
- *Climatología* (S): el promedio histórico del train para cada píxel y hora. Es el `sample_submission.csv`.
- *c_v*: la constante oficial de cada variable, igual al RMSE de esa climatología en el test.
- *Puntaje*: score = 1 − ¼·Σ RMSE_v / c_v. A cada cociente RMSE_v / c_v lo llamamos **cociente**.
- *LB público* (*leaderboard*): ~30 % de los días del test, unos 10 de 33. El *privado* es el ~70 % restante y define el
  resultado (`docs/producto/CONTEXTO_SYNERGIA.md` §4).
- *CV de 46 días*: la validación por bloques de tiempo F1 + F2 + F3 (17-may a 30-jun).
- *Miembro global*: un modelo que entra a la mezcla en todas las horas.
- *α por hora*: la corrección que un especialista aplica solo en ciertas horas.
- *Sonda*: un envío hecho para medir algo, no para ganar.

---

## 0. Resumen

1. **Distancia.** Para llegar a 0.53, la suma de los 4 cocientes tiene que bajar de 1.916 a 1.880 (−1.9 %). Eso es
   unas 6 veces la mejor subida reciente (+0.00143, #24, `docs/modelo/HISTORIAL_LB.md`). Más mezclas y especialistas no
   alcanzan: de la iteración 152 a la 180 no pasó ninguna (`registor.md`, «Estado al 6-12»).
2. **Hallazgo nuevo, la palanca más grande disponible.** Las constantes oficiales no cuadran con un #24 bien calibrado.
   Si lo estuviera, el LB daría **0.462**, no 0.521 (D12 §2b). La explicación coherente es que **el #24 se queda corto en
   la amplitud de U y V en julio–agosto**: el test es más ventoso. Alejar el viento de la climatología un ~13–16 % vale
   entre **+0.001 y +0.010**. En el escenario central vale **+0.004** (D12 §2b).
3. **Cómo asegurarlo.** Con 2 envíos de sonda (U y V por separado) se mide cuánto estirar, y un tercero lo aplica. Lo
   simulamos en F1, F2 y F3, como si fueran el test: el protocolo gana en los tres folds (D12 §3).
4. **Qué se trasladó al LB.** Los miembros globales con información nueva rindieron en el LB **101 %** de lo que prometía
   el CV (núcleos con recencia, #23–#24). Los ajustes por hora rindieron **33 %**, y en el #25 y el #26, nada (§2). Con
   ~30 días para ajustar, más pesos traen más ruido que mejora. La literatura lo llama el «rompecabezas de la combinación
   de pronósticos».
5. **Plan (7 y 8 de dic):**
   - **P1:** estirar el viento con sondas.
   - **P2:** #24 + `nhw_lc4` como miembro global, sin los α nuevos.
   - **P3:** terminar la iteración 179 (recencia de 15 días).
   - **P4:** preguntar por escrito a la organización si se puede usar el GFS del test sin etiquetas.
   - **P5:** elegir las 2 finales con la regla de la §6.
6. **Expectativa honesta.** P1 + P2 + P3 llevarían el LB a **0.523–0.531**, con **~0.526** como valor central
   **[ESTIMADO]**. 0.53 queda en la parte optimista del rango: se alcanza si en julio la RH y la T son más difíciles que en
   junio, porque entonces el viento tiene más margen.
7. **Rúbrica.** El modelo vale 35 puntos, proporcionales al score privado frente al mejor equipo. Llegar a 0.53 (+0.009)
   suma ~0.6 puntos [ESTIMADO: 35 × 0.009 / 0.534; el 1.º del público tenía 0.53397 el 4-12, `registor.md:1150`]. El notebook
   reproducible vale 10 puntos y sigue **pendiente** (`CLAUDE.md` §2). No debe quedar sin hacer por perseguir el LB.

---

## 1. Dónde estamos

| | RH | T | U | V | suma | puntaje |
|---|---|---|---|---|---|---|
| Cociente RMSE/c del #24 en el CV de 46 días (D12 §1) | 0.339 | 0.384 | 0.556 | 0.655 | 1.934 | 0.5166 |
| LB público del #24 | | | | | 1.916 | **0.52100** |
| Meta | | | | | 1.880 | 0.53 |

- El viento (U + V) es el 63 % de la pérdida. La mayor parte es error de escala chica, que el GFS de 27 km no resuelve:
  solo el 17–20 % sobrevive a un suavizado de 4 píxeles (`registor.md`, diagnóstico del paquete 151).
- **Cuánto ruido tiene el LB público** (D12 §1: se sortearon 10 de los 43 días del CV, 5000 veces):
  - El nivel del puntaje se mueve **±0.016** según qué días toquen. Afecta a todos los equipos por igual.
  - La diferencia entre dos envíos se mueve **±0.0012** cuando la diferencia real es de +0.0066 (#24 frente a #20).
    Para cambios más chicos, el ruido es proporcionalmente menor **[SUPUESTO]**.
  - Por eso, las caídas del #25 y el #26 (−0.0002 y −0.0004) son ruido una por una. Pero que las tres mejoras del CV no
    aparecieran en el LB sí es una señal (§2).

---

## 2. Qué enseñan los envíos #19 a #26

Fuente: `docs/modelo/HISTORIAL_LB.md` (CV = 46 días frente al envío anterior).

| Envío | Qué cambió | Tipo | CV | LB | Traslado |
|---|---|---|---|---|---|
| #19 | mezcla propia a las 00 UTC | por hora | +0.0013 | +0.00058 | 45 % |
| #20 | `fno_an` + especialista `h00` | mixto | +0.00100 | +0.00041 | 41 % |
| #21 | especialista 00–06 con α a las 03 UTC | por hora | +0.00117 | +0.00101 | 86 % |
| #22 | `t3c_lc4`, `vesp_lc4`, `n00` y promedio a las 03 | mixto | +0.00235 | +0.00086 | 37 % |
| **#23** | **`an_lc4` + núcleo con recencia `nh24w25`** | **global, recencia** | +0.00176 | +0.00165 | **94 %** |
| **#24** | **núcleos `nh24vw` + `nh24k6w` con recencia** | **global, recencia** | +0.00128 | +0.00143 | **112 %** |
| #25 | `nhw_lc4` + α a las 03 + α común 09–21 | mixto, sobre todo por hora | +0.00143 | −0.00018 | — |
| #26 | ventanas centradas del α común | por hora | +0.00020 | −0.00021 | — |

- **Globales con recencia** (#23 + #24): CV +0.00304 → LB +0.00308 (**101 %**).
- **Por hora o mixtos** (los otros seis): CV +0.00745 → LB +0.00247 (**33 %**).

**Lectura:**
1. **Lo que trae información nueva se traslada.** Lo que solo re-pesa lo que ya hay, con parámetros ajustados en junio,
   se traslada poco. Esto se conoce como el **rompecabezas de la combinación de pronósticos**: el promedio simple suele
   ganarle a los pesos «óptimos», porque estimar pesos con pocos datos agrega más varianza que la ganancia que buscan, y
   más todavía si el régimen cambia (Smith y Wallis 2009; Claeskens et al. 2016). Aquí, julio no es junio.
2. **La recencia funciona porque el test viene después del train.** Es la misma idea del promedio con decaimiento que
   usa NCEP para corregir sesgos: peso 0.02 por día, unos 50–60 días de memoria, y 0.1 (unos 10 días) para sesgos
   rápidos (Cui et al. 2012 y presentaciones de NCEP). Nuestra vida media de 25 días equivale a un peso de ~0.027 por
   día: está en ese rango.
3. **No esperar milagros de los métodos de cambio de distribución.** En el benchmark Wild-Time, ningún método le ganó de
   forma consistente al entrenamiento estándar cuando la distribución cambia con el tiempo (Yao et al. 2022).

**Consecuencia para el plan:** priorizar (a) correcciones que usen información del propio test, como las constantes
oficiales, y (b) miembros globales con recencia. No seguir con α, pesos por hora, zona o banda, ni variantes de
especialistas: 28 medidas sin pasar (`registor.md`, 152–180).

---

## 3. Hallazgo: el viento del #24 se queda corto en julio–agosto

### 3.1 La cuenta

Se usan cuatro cantidades: S (la climatología), P (nuestra predicción), Y (la verdad del test) y c (la constante
oficial). Se cumple la identidad

  c² = d + a + 2m

donde:
- d = mean((P − S)²) se calcula con nuestro CSV;
- a = MSE(P) = RMSE² no se conoce;
- m = mean((P − Y)·(S − P)) mide si la verdad está **más lejos** de la climatología que nuestra predicción (m > 0) o
  **más cerca** (m < 0).

Si P estuviera bien calibrada en amplitud, sería m = 0 y entonces a = c² − d.

| | RH | T | U | V | puntaje |
|---|---|---|---|---|---|
| Cociente si el #24 estuviera calibrado (m = 0) (D12 §2b) | 0.313 | 0.423 | 0.669 | 0.746 | **0.4623** |
| LB público real | | | | | **0.52100** |

El LB real es 0.059 más alto. Eso equivale a ~3.7 desviaciones del ruido de nivel (0.016, D12 §1). Entonces los errores
reales son menores que los de la fila «calibrado», y eso solo es posible si m > 0 en alguna variable: **la verdad se
aleja de la climatología más que nuestra predicción**. Con el patrón del CV (RH 0.339 y T 0.384, cerca de su valor
calibrado), la diferencia cae sobre U y V.

**Supuesto clave [SUPUESTO, respaldado].** Asumimos que c_v se calculó sobre todo el test. El respaldo: con esa
suposición, el sesgo de RH despejado (+1.2 ± 0.8) coincidió con la sonda del LB (+1.5 a +1.75, `MODELO_17.md` §2,
`registor.md` Fase 3). Si c_v se calculó solo con los días del privado o del público, la idea sigue valiendo, pero hay
más incertidumbre.

### 3.2 Por qué tiene sentido físico

- El test es más ventoso y más del este que el train: las horas de viento fuerte pasan de 25.0 % a 39.5 %
  (`RESUMEN_MODELO_24.md` §5) y el viento del este, de 50 % a 71 % (`registor.md`, notas del 27-11).
- Todos los miembros achican el viento fuerte. Con 8–10 m/s reales predicen ~2 m/s menos
  (`docs/modelo/APORTE_R2_VIENTO.md` §3.3). Es lo esperable cuando se minimiza el RMSE sin saber dónde soplará la
  ráfaga, y en un mes más ventoso se nota más.
- **En junio no se ve.** El λ óptimo del viento cambia de signo entre folds: F1 −0.09 / −0.08, **F2 +0.07 / +0.08**,
  F3 −0.07 / −0.07 (D12 §3). Por eso el diagnóstico D4 encontró la mezcla calibrada y `APORTE_R2_VIENTO.md` §6.3
  concluye que no hay una línea de viento prometedora: **los dos miran junio**. Las constantes miran julio–agosto, y
  ahí la señal es más grande y tiene un solo signo.

### 3.3 Cuánto vale

La corrección es P' = P + λ·(S − P) para U y V. Con λ < 0 se **estira** la anomalía, es decir, se aleja de la
climatología. El λ óptimo es λ* = −m/d y depende de cuánto se equivoca el #24 en el test en las otras variables.
Escenarios compatibles con el LB 0.52100 (D12 §2b):

| RH y T en el test, frente a su cociente del CV | λ* U / V | Ganancia con λ* | Ganancia con 0.7·λ* |
|---|---|---|---|
| 15 % más fáciles | −0.08 / −0.07 | +0.0011 | +0.0010 |
| 10 % más fáciles | −0.10 / −0.10 | +0.0020 | +0.0018 |
| **iguales (central)** | **−0.13 / −0.16** | **+0.0044** | **+0.0040** |
| 10 % más difíciles | −0.17 / −0.21 | +0.0079 | +0.0072 |
| 15 % más difíciles | −0.18 / −0.24 | +0.0101 | +0.0092 |

Usar 0.7·λ* conserva el ~90 % de la ganancia y protege si λ* sale sobreestimado. En RH y T, el λ* del test es casi 0
(RH +0.009, T −0.019; ganancia ≤ +0.0001, D12 §2): **no vale la pena tocarlos**.

### 3.4 Simulación: ¿funciona en datos con verdad conocida?

En cada fold se hizo lo mismo que en el test (D12 §3):
- S_F = climatología previa al fold;
- c_F = RMSE(S_F, Y) en todo el fold;
- una sonda con U y V estirados (λ1 = −0.07), medida en un 30 % de los días al azar (300 sorteos).

| Fold | λ* real U / V | λ estimado con la sonda (media ± desv.) | Ganancia con 0.7·λ | P(pierde) | Ganancia con 0.5·λ | P(pierde) |
|---|---|---|---|---|---|---|
| F1 | −0.09 / −0.08 | −0.09 / −0.08 (± 0.06 / 0.05) | +0.00048 | 0.08 | +0.00044 | 0.08 |
| F2 | +0.07 / +0.08 | +0.08 / +0.09 (± 0.05 / 0.07) | +0.00060 | 0.09 | +0.00061 | 0.07 |
| F3 | −0.07 / −0.07 | −0.06 / −0.06 (± 0.08 / 0.07) | +0.00017 | 0.24 | +0.00023 | 0.23 |

- La sonda **encuentra el λ correcto en promedio**, también cuando el signo cambia (F2).
- En junio la ganancia es chica porque |λ| es chico (0.07–0.09). En el test, |λ| central es ~0.13–0.16 y la ganancia
  crece con λ². Además, el público tiene ~10 días, no los ~5 de un 30 % de F3: la sonda del test es menos ruidosa.
- **No usar** el atajo de estimar el error con el cociente de otros folds: en F2 pierde −0.0013 con las 4 variables
  (D12 §3). La sonda es necesaria.

### 3.5 Protocolo (regla escrita antes de enviar)

1. **Sondas** (2 envíos): el #24 con **solo U** estirado (λ1 = −0.07) y el #24 con **solo V** estirado (λ1 = −0.07).
   Todo lo demás, idéntico al #24. Lo esperado en el escenario central es +0.0017 (U) y +0.0015 (V) **[ESTIMADO]**.
2. **Despejar λ*** con el puntaje de cada sonda: código abajo, el mismo cálculo de D12 §3.
   - **Control:** el RMSE implícito debe ser creíble (U entre 1.2 y 1.8 m/s, V entre 1.1 y 1.6). Si no, se descarta.
3. **Envío** = #24 con U y V estirados con **0.7·λ*** (o el de P2, §4).
   - Si una sonda **baja** el puntaje, esa variable no se toca: λ* > −0.035, sin margen.
   - El λ sale de la constante del test completo. La sonda solo calibra el error; no se elige λ mirando el LB.
4. **Opcional** (2 envíos más): una segunda sonda con λ1 = −0.14 permite despejar λ solo con el público, sin usar las
   constantes. Si coincide con λ* (± 0.05), aumenta la confianza.

```python
import numpy as np, pandas as pd
C = {"RH": 25.360, "T": 2.0652, "U": 2.6776, "V": 2.0876}
S = pd.read_csv("data/sample_submission.csv").set_index("id")
P = pd.read_csv("submissions/sub_24.csv").set_index("id").loc[S.index]

def estirar(P, lam):                      # lam = {"U": -0.07}; λ < 0 aleja de la climatología
    Q = P.copy()
    for v, l in lam.items():
        Q[v] = P[v] + l * (S[v] - P[v])
    return Q                              # guardar con Q.reset_index().to_csv(..., index=False, float_format="%.4f")

def lam_desde_sonda(v, s_base, s_sonda, l1=-0.07):
    c2, d = C[v] ** 2, ((S[v] - P[v]) ** 2).mean()
    dR = -4 * C[v] * (s_sonda - s_base)                # cambio del RMSE de v en el público (< 0 = mejoró)
    a = np.linspace(0.05, 1.0, 200_000) * c2           # MSE posibles del #24 en v (la función es creciente: raíz única)
    f = np.sqrt(np.maximum(a + l1 * (c2 - d - a) + l1 ** 2 * d, 0)) - np.sqrt(a) - dR
    a = a[np.argmin(np.abs(f))]
    return -(c2 - d - a) / (2 * d), np.sqrt(a)        # λ*, RMSE implícito del #24 en v

# lamU, rU = lam_desde_sonda("U", 0.52100, PUNTAJE_SONDA_U); ídem V
# final = estirar(P, {"U": 0.7 * lamU, "V": 0.7 * lamV})
```

**Variante (no simulada).** Estirar sin mover la media: P' = P + λ·[(S − P) − media(S − P)]. Las sondas de sesgo del #13
pusieron el sesgo medio de U y V cerca de 0 (−0.045 y −0.036 m/s, `registor.md` Fase 3). La versión simple mueve la media
de U ~−0.07 m/s con 0.7·λ*; el costo de eso es < +0.0001 **[ESTIMADO]**. Queda la versión simple, que es la simulada.

**Riesgos.**
- (a) El supuesto de la §3.1 sobre c_v.
- (b) El público puede diferir del privado: por eso se aplica 0.7·λ*.
- (c) Es una calibración posterior, como las del #13 (RH + 1.2, T − 0.15): usa solo data oficial, la definición de la
  métrica y el LB. El producto sigue con t3c sin esta corrección. **No** llevarla al aviso del agricultor sin medir las
  falsas alarmas: el mapeo de cuantiles del viento duplicó los rojos falsos (`APORTE_R2_VIENTO.md` §4.2).

---

## 4. Plan priorizado (7 y 8 de dic)

| # | Acción | Por qué | Costo | Envíos | Ganancia esperada | Regla para adoptarla |
|---|---|---|---|---|---|---|
| **P1** | Estirar U y V (§3.5) | Constantes del test completo + LB (§3) | CPU, minutos | 2 sondas + 1 | +0.001 a +0.010 (central +0.004) [ESTIMADO] | Sondas > 0 y RMSE implícito creíble |
| **P2** | **#24 + `nhw_lc4` como miembro global**, con las 00 y 03 UTC del #24 y **sin** el α común del #25/#26; después se aplica P1 | Lo global se traslada (§2); `nhw_lc4` sumó +0.00069 sobre el #24 en 46 días (it. 94, final de 5 semillas) y su final ya existe (`oof/k_nhw_lc4_fin_test.npz`) | CPU: `armar_24.sh` + el miembro de `armar_25.sh` | 1 | +0.0004 a +0.0007 [ESTIMADO] | b7 con esa configuración ≥ +0.0005 sobre el #24 en 46 días, sin empeorar folds |
| P2b | Opcional: el promedio fijo `nhwk5` (nhw + 6×6) en lugar de `nhw_lc4` | +0.000128 a nivel global, se reprodujo con otras semillas (it. 170/172) | CPU, si los finales 6×6 llegan de Kaggle | 0–1 | +0.0001 | la misma |
| **P3** | **Terminar la iteración 179** (recencia de 15 días en los núcleos miembros) | Es la familia que se traslada ~1:1. NCEP usa ~10 días de memoria para sesgos rápidos | CPU, horas: construir **una base a la vez** (`experiments/colas/juez179.sh`; en paralelo se cayó) | 0–1 | +0.0002 a +0.0005 [ESTIMADO] | La escrita en la 179 (≥ +0.0002 en 46 días, sin folds negativos) |
| **P4** | **Pregunta por escrito a la organización** (hoy), en un solo mensaje: (1) ¿se puede usar el GFS de t+1 y t+2? (2) ¿se puede usar `test.npz["X"]`, sin etiquetas, para entrenar (adaptación de dominio, pseudo-etiquetas)? | (1) es un riesgo de reglas abierto (`RESUMEN_MODELO_24.md` §8). (2) habilita DANN: como reemplazo en la mezcla dio +0.0004 a +0.0008, consistente pero bajo la regla de +0.001 («Objetivo 0.53», it. 2, 6 y 9 de `registor.md`), y TTA para regresión (SSA, Adachi et al. 2025) | Mensaje: 5 min. GPU: ~1 h por final en Kaggle | 0–1 | +0.0005 a +0.001 [ESTIMADO] | Solo con un «sí» escrito. Si al 8-dic a las 12:00 no hay respuesta, se descarta |
| P5 | Pesos de la mezcla ajustados con más peso en F3 (la quincena más cercana a julio) | La it. 106 vio que agregar mayo empeora junio; por analogía, F3 podría servir más para julio | CPU | 1 sonda | ±0.0003 | Solo si sobran envíos; se adopta si sube el LB ≥ +0.0005 |

**Para el reporte (sin envío):** la entrada `test.npz` muestra «quiebres» del GFS más fuertes entre las 05 y las 06 UTC,
y también en 11–12, 17–18 y 23–00 (D12 §0). Es compatible con un GFS armado con corridas cada 6 h, como hace la API
histórica de Open-Meteo **[POR VERIFICAR con la organización]**. La red ya ve la hora, así que no se espera ganancia;
no gastar tiempo en esto antes del 8-dic.

**Qué NO hacer:** más α, pesos por hora, zona, banda o píxel, variantes de especialistas, LightGBM o FWLS como miembros,
suavizados, más semillas de miembros que ya tienen 5–10, o sondas de muchas constantes a la vez (sobreajuste al público).
Todo eso ya se midió (`registor.md`, 106–180).

---

## 5. Calendario de envíos

El cupo es de 10 por día y se reinicia a las 00:00 UTC, las 19:00 de Lima (`CONTEXTO_SYNERGIA.md` §4). Antes del cierre
(8-dic, 23:59 de Lima) quedan tres ventanas. **[POR VERIFICAR]** cuántos quedan en la actual: el #26 se subió el 6-dic
hacia las 23:55.

| Ventana (hora de Lima) | Envíos sugeridos |
|---|---|
| hasta el 7-dic, 19:00 | Sonda U, sonda V → #27 = #24 + 0.7·λ* → #28 = P2 + 0.7·λ*. En CPU, de fondo: P3. Mensaje a la organización (P4) |
| 7-dic 19:00 → 8-dic 19:00 | P3 si pasa su regla (+ λ*); P4 si autorizan; las sondas opcionales con λ1 = −0.14 |
| 8-dic 19:00 → 23:59 | Solo marcar las 2 finales. Nada nuevo después de las 19:00 |

---

## 6. Elegir las 2 finales (pesa más que +0.001)

El privado tiene ~23 días y el público ~10. La práctica habitual en Kaggle es elegir una final por el LB público y otra
por la validación, sobre todo cuando el privado es mucho más grande que el público (Kaggle Handbook; Sakata, «Shake-up
を科学する»).

| Situación al 8-dic | Final A | Final B |
|---|---|---|
| Las sondas confirman P1 y no hay problema con t+1/t+2 | El mejor envío **con** el estiramiento (#28 o #27) | El **#26 + el mismo estiramiento**: cubre la duda del α por hora (mejor CV) |
| Las sondas confirman P1, pero no hay un «sí» escrito sobre t+1/t+2 | El mejor con estiramiento | La mezcla sin futuro (receta `submissions/seguro_sin_futuro.json`; hay que generar su CSV) + estiramiento, con λ* recalculado sobre ese CSV. Es el plan del equipo (`registor.md:508`) |
| Las sondas no confirman P1 | #24 (0.52100) | #26 (mejor CV) |

---

## 7. Fuentes externas consultadas

| Fuente | Qué dice | Qué tomamos |
|---|---|---|
| Carhuancho et al. (2025), *AI in Geosciences* 6, 100143 (pp. 4–5) | WRF 4.5.0; GFS de 0.25° **horario** como condición inicial y de borde; dos dominios anidados en una sola vía (15 km, 59×89 → 3 km, 36×71); 18-feb a 6-ago de 2024; «no spin-up»; física YSU, Noah, MM5, RRTM, Grell–Freitas y Morrison | El anidamiento explica por qué el borde sigue al dominio padre y no al GFS (it. 59). En la data, a las 00 UTC el WRF casi repite el GFS (U 0.36 m/s, frente a 1.8–3.1 m/s el resto del día; D12 §0): se comporta como un reinicio diario **[POR VERIFICAR frente al «no spin-up» del artículo]** |
| Smith y Wallis (2009), *Oxford Bull. Econ. Stat.* 71(3); Claeskens et al. (2016), *Int. J. Forecasting* | Con pocos datos, los pesos «óptimos» de una combinación no le ganan al promedio simple; empeora con cambios de régimen | Explica el 33 % de traslado de los α (§2). No agregar parámetros de mezcla |
| Cui et al. (2012), *Weather and Forecasting* 27; presentaciones de NCEP | Corrección de sesgo con promedio con decaimiento: peso 0.02 (~50–60 días); 0.1 (~10 días) para sesgos rápidos | Respalda la recencia de 25 días y la prueba de 15 días (P3) |
| Yao et al. (2022), Wild-Time, NeurIPS | Ante cambios con el tiempo, ningún método supera de forma consistente al entrenamiento estándar | Expectativa baja para DANN y similares |
| Adachi et al. (2025), *Test-time Adaptation for Regression by Subspace Alignment*, ICLR (código: `kzkadc/regression-tta`) | Adapta en la inferencia, sin etiquetas, alineando el subespacio de rasgos importantes | Opción de P4, solo con autorización |
| *When Does Test-Time Adaptation Help Precipitation Nowcasting?* (NeurIPS 2026) | La adaptación en el test ayuda cuando el cambio es estructurado (de intensidad), no siempre | Nuestro cambio es estructurado (más seco, más ventoso): P4 tiene sentido si la autorizan |
| Open-Meteo, Historical Forecast API | Arma una serie continua juntando corridas sucesivas; el GFS se actualiza cada 6 h | Posible origen de los quiebres de D12 §0 |
| Kaggle Handbook (*Tips & Tricks To Survive a Kaggle Shake-up*); Sakata, *Shake-upを科学する* | Con un público chico, confiar en la validación y repartir las 2 finales | Regla de la §6 |
| Rosales et al. (2022), *Atmosphere* 13:344; Llanganuco (AGU 2015) | En el Santa, el flujo canalizado y las brisas de ladera (y la convergencia de las brisas de valle con el este) dominan la tarde | Razón física de que el viento de la tarde sea lo más difícil; no hay nada aplicable antes del 8-dic |

**Lo que no encontramos:** soluciones ganadoras publicadas de competencias de Kaggle de *downscaling* parecidas a esta.
Los trabajos de corrección en dos etapas (DSAF, GenBCSR) confirman el esquema que ya usamos: corregir el GFS y después
bajar la escala.

**Enlaces:**
[Smith y Wallis 2009](https://econpapers.repec.org/RePEc:bla:obuest:v:71:y:2009:i:3:p:331-355) ·
[Claeskens et al.](https://lirias.kuleuven.be/retrieve/373254) ·
[Cui et al. 2012 / NCEP](https://ams.confex.com/ams/94Annual/webprogram/Manuscript/Paper232804/AMS94_extabs_hg_20140220.pdf) ·
[Wild-Time](https://arxiv.org/abs/2211.14238) ·
[SSA, Adachi et al.](https://arxiv.org/abs/2410.03263v2) ·
[TTA en nowcasting](https://neurips.cc/virtual/2026/180060) ·
[Open-Meteo Historical Forecast API](https://open-meteo.com/en/docs/historical-forecast-api) ·
[Kaggle Handbook](https://medium.com/global-maksimum-data-information-technologies/kaggle-handbook-tips-tricks-to-survive-a-kaggle-shake-up-23675beed05e) ·
[Sakata](https://speakerdeck.com/rsakata/shake-upwoke-xue-suru) ·
[Rosales et al. 2022](https://www.mdpi.com/2073-4433/13/2/344) ·
[Llanganuco, AGU 2015](https://agu.confex.com/agu/fm15/webprogram/Paper64126.html) ·
[DSAF](https://arxiv.org/pdf/2312.12476v1.pdf) ·
[GenBCSR](https://arxiv.org/html/2412.08079v1)

---

## 8. Archivos de esta guía

- `experiments/d12_constantes_viento.py` → `experiments/logs/d12_constantes_viento.txt`. Secciones:
  - §0: el reloj del WRF y del GFS por hora;
  - §1: el ruido del LB de 10 días;
  - §2 y §2b: λ* del test y escenarios compatibles con el LB;
  - §3: simulación en F1–F3.

  Solo lee la data, `experiments/oof/paq_24.npz`, `data/sample_submission.csv` y `submissions/sub_24.csv`/`sub_26.csv`
  (estos dos no van a git). Tarda ~45 s en CPU.
- Pendiente de crear, si el equipo aprueba P1: `experiments/colas/armar_27.sh` con las funciones de §3.5.
