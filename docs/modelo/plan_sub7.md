# Plan para la submission #7 y siguientes · objetivo: primer puesto

> **Para Angelo (o el agente que entrene el modelo).** Este plan junta el estado de `feat/angelo` (sub #6),
> el trabajo de Sophia en `feat/soph` que todavía no está integrado, y el backlog de
> `docs/modelo/mejoras_bibliografia.md`. Está ordenado por **ganancia esperada / costo**. Las reglas de
> aceptación son las mismas del Plan v3.1 (sección 3 de `mejoras_bibliografia.md`) y todo se anota en `registor.md`.
>
> Escrito el 29-11-2026 por Mauricio (con ayuda de Claude) sobre `feat/angelo` en `c44d7d1` y `feat/soph` en `03cf3eb`.

---

## 1. Dónde estamos y cuánto falta

| | |
|---|---|
| Mejor submission | **#6: LB 0.50479, puesto 14** (mezcla T3c + B3 + #3 + #2, CV F2/F3 0.4977) |
| Primer puesto | **0.525** (anotado por Sophia en `feat/soph:registor.md`, 29-11 ~01:40; puede haber subido). En ese momento 12 equipos estaban sobre 0.505 |
| **Brecha** | **≈ +0.020**. Hay que confirmar el top actual antes de cada envío |
| Calibración | CV → LB: +0.0087 → +0.0092 en el #6 y +0.0081 → +0.0088 en el #5. **El juez F2/F3 es confiable**: decidir por CV |
| Plazo | Kaggle cierra el **mar 8 dic, 23:59**. Quedan ~9 días × 5 envíos. **Hay tiempo de GPU para buscar hiperparámetros**, que hasta ahora no se ha hecho sobre T3c |

**Lectura honesta:** cada idea pendiente aporta del orden de +0.001 a +0.005. Para llegar a +0.020 hay que
**sumar varias**, en este orden: (1) mejor U-Net base (hiperparámetros), (2) miembros diversos para U y V,
y (3) una mezcla más fina. Los números de "ganancia esperada" de abajo son estimaciones para priorizar, no promesas.

### Qué dice el análisis de la #6 (`analisis_sub6.md`)
- V pesa el 34 % de la pérdida, U el 29 %, T el 20 % y RH el 17 %. **El viento es el 63 %.**
- Peores momentos: **21 UTC** (V 0.852) y de **06 a 12 UTC** (V ~0.73). Las 00 UTC son casi perfectas (score 0.85).
- **La vertiente oeste** pierde mucho más (score 0.448 contra 0.589 en la este).
- Los 10 píxeles con más error de V están en un valle de la vertiente oeste (≈ −9.89, −77.79, a 1,800–2,300 m).
  El 20 % de los píxeles concentra el 47 % del error de V.
- Solo el 3 % del MSE de U y V es un sesgo común de toda la hora: **casi todo el error es patrón espacial**. Por eso
  fallan las entradas constantes por hora o por día (8.2, R04, R16). Lo que ayuda es mejor modelado espacial,
  diversidad de modelos y mezclas por zona.
- Sophia (X1, `feat/soph:docs/modelo/informe_X1_explicabilidad.md`): en el ridge, el V del WRF **casi no sigue al V
  del GFS** (confianza 0.15–0.26, la más baja de las 4 variables). V es sobre todo circulación local (valle y
  ladera), lo que respalda trabajarlo con la red y con pesos por zona.

---

## 2. Paso 0 · Integrar el código de Sophia (prerrequisito de varias ideas)

> **✅ HECHO (29-11): rama `feat/integra-sophia`** (commit `eab92f5`) = `feat/angelo` (`c44d7d1`) + `feat/soph`, con
> los conflictos resueltos según las reglas de abajo. Para usarla: `git merge origin/feat/integra-sophia` desde
> `feat/angelo` (no debería haber conflictos si `feat/angelo` no cambió `m5`, `m7` ni `m10` después de `c44d7d1`).
>
> **Verificado con data sintética** (mismas formas, coordenadas y fechas que la oficial, no la data real):
> - `m7` de punta a punta con la configuración de T3c más **todos** los flags nuevos a la vez (`--perdida-viento vel_dir`,
>   `--peso-viento`, `--peso-regimen`, `--pred-todas`, `--amp`, `--final`).
> - 11 comprobaciones: con residuo 0, `vel_dir` da exactamente RMSE(|GFS|−|Y|)/C_VEL; con predicción perfecta da ≈ 0;
>   DenseLoss tiene media 1 y pondera más los vientos raros; RH y T no se ponderan; las formas y el parser están bien.
> - Sin EMA, las pérdidas nuevas **sí cambian la predicción**, sobre todo en U y V (0.13 y 0.09 m/s frente a la base).
> - `m10` en 3 modos (clásico, `--grupos vertiente,bloque --recal-viento`, `--metodo caruana --grupos vertiente`).
>   El JSON clásico conserva el formato por variable que usa el notebook.
> - `m5` con 2 pruebas de Optuna sobre la configuración de T3c.
>
> **Errores encontrados y corregidos en la integración:**
> 1. `--peso-regimen` quedaba definido dos veces en el parser, así que **m7 no arrancaba**.
> 2. `m10` usaba `sc[2]` para F3, y con solo F2/F3 **se caía**. Ahora usa `folds_ok.index('F3')`.
> 3. `m10 --grupos` ignoraba `--metodo caruana` sin avisar. Ahora usa el método elegido.
> 4. `m5` preparaba el GFS 17×13 solo con `--glob`, y con T3c (`--gfs17 16`) **cada prueba fallaba**
>    (`conv2d` recibía `None`; reproducido con el m5 original). Ahora usa `glob or gfs17 > 0`, igual que m7.
>
> **Ojo con DenseLoss:** con α = 0.5, en la prueba los vientos del p99 pesaron ~10 veces más que los típicos.
> Probar también **α = 0.25**.
>
> Las reglas de abajo quedan como referencia de lo que se hizo.

`feat/soph` tiene 2 commits sobre `32caf87` (tu rama de la noche del 28) que **no están en `feat/angelo`**:

| Pieza | Dónde | Estado | ¿Se integra? |
|---|---|---|---|
| `--amp` (autocast fp16) | m7 | Listo | **Sí**: acelera la búsqueda de hiperparámetros y permite más semillas |
| Hooks de Optuna (reporte y poda por época, `parser()` reutilizable) + `m5_optuna_unet.py` (TPE + Hyperband, confirma el top-k en F2/F3) | m7, m5 | Listo | **Sí** (sección 4, idea G1) |
| `--perdida-viento vel_dir` (S3, Dupuy 2023: RMSE de la velocidad + error de dirección ponderado) | m7 | Listo, no probado | **Sí** (idea G2) |
| `--peso-viento α` (E2, DenseLoss: más peso a velocidades raras) | m7 | Listo, no probado | **Sí** (idea G3) |
| `--grupos vertiente,bloque` (E3, pesos de la mezcla por zona y bloque horario) | m10 | Listo, no probado | **Sí** (idea C1) |
| `--recal-viento` (E4, a·P + b por vertiente × hora) | m10 | Listo, no probado | Sí, pero con baja expectativa (C3) |
| `--peso-regimen` booleano (E1) | m7 | **Choca con tu `--peso-regimen λ` (B1)**, que hace lo mismo con `D.pesos_iw` | **No**: quedarse con tu B1 |
| `x1_explicabilidad.py`, `informe_X1`, `investigacion_papers.md`, `docs/referencias/papers/README.md` | nuevos | Listo | **Sí** (no chocan; sirven para el reporte y el pitch) |

**Merge simulado** (`git merge origin/feat/soph` sobre `feat/angelo`): conflictos en `m7_unet_residual.py`
(6 bloques), `m10_ensamble.py` (3) y `registor.md`. Reglas para resolverlos:

1. `preparar(...)`: la firma debe ser la **unión** de las dos:
   `lags, ctx, peso_regimen (float, el tuyo), todas, peso_viento`. Quitar el `peso_regimen` booleano de Sophia y su
   función `pesos_regimen()`.
2. Diccionario de salida de `preparar`: conservar `ev` (tuyo, necesario para `--pred-todas`) **y** agregar `wv` y
   `Ba` (de Sophia).
3. `entrenar`: `usar_w = args.peso_eval != 1 or bool(args.vida_media) or bool(args.peso_regimen)` (tu versión), más
   la línea `Wv = ...` de Sophia.
4. Curva de validación: usar **tu** versión `D.score(P[Dt["ev"]], Dt["Yv"][Dt["ev"]])` (solo horas evaluadas) y
   agregar debajo el `trial.report(...)` de Optuna de Sophia.
5. **Ojo con S3 y `--sobre gfs`:** `perdida_vel_dir(pred_uv, obj_uv, base_uv, ...)` asume que `pred_uv` es el
   residuo en unidades físicas. En tu código la red sale escalada (`net(xb) * sdr`). Hay que pasarle
   `(net(xb) * sdr)[:, 2:4]` y `Ba[b]` (la base GFS de U, V), no la salida cruda. Verificarlo con un lote: la pérdida
   de velocidad de "predecir residuo 0" debe ser igual a RMSE(|GFS| − |Y|)/C_VEL.
6. `m10`: conservar `--metodo {simplex,caruana}` **y** `--grupos/--recal-viento`. Comprobar que `ajustar_grupos()`
   use la función `ajustar` elegida (simplex o Caruana) y no `mejores_pesos` fija.
7. `m5_optuna_unet.py`: su `--base-args` por defecto es la configuración vieja con ridge. Para T3c, pasar los flags
   de T3c **sin** los que Optuna busca (`lr, wd, drop, epocas, base, ema, lote`), porque argparse se queda con el último.
8. `registor.md`: conservar ambas secciones. Agregar una nota: "Tanda E y Plan v2 de Sophia: reglas escritas,
   resultados pendientes (¿se corrieron?)". **Preguntar a Sophia** si corrió S0–S5 en su Mac y con qué resultado.

Prueba rápida tras integrar: `python experiments/m7_unet_residual.py <flags de T3c> --folds F3 --semillas 0 --epocas 2`
debe correr con y sin `--amp`, `--perdida-viento vel_dir` y `--peso-viento 0.5`.

---

## 3. Fase 1 · CPU, minutos, sobre los OOF que ya existen (candidatos para la sub #7)

| Id | Idea | Cómo | Ganancia esperada | Aceptación |
|---|---|---|---|---|
| **C1** | **Pesos de la mezcla por zona y hora** (E3 de Sophia) | `m10` con los mismos miembros del #6 + `--grupos vertiente`, `--grupos bloque` y `--grupos vertiente,bloque` | +0.001 a +0.004. El análisis de la #6 muestra comportamientos muy distintos entre vertientes y horas | Pesos elegidos en F2 y medidos en F3, y al revés. Gana si sube ≥ +0.001 en **ambos** sentidos. Si "vertiente,bloque" sobreajusta (64 pesos), quedarse con la variante de menos grupos |
| **C2** | **Suavizado temporal 8.4** (cola G) | `m_suavizado.py --cv oof/g_t3c_todas.npz`. Aplicarlo **al miembro T3c antes de mezclar**: es el único con predicción en todas las horas | +0.000 a +0.003 | `a` por variable elegido en F2 y medido en F3, y al revés |
| C3 | Recalibración del viento por vertiente × hora (E4) | `m10 … --recal-viento`, **después** de C1 | ≤ +0.001 (tu E4 global ya dio eso). Con RMSE, la contracción de la amplitud es en parte óptima | Igual que C1. Si no pasa, cerrar la idea del todo |
| C4 | Poda de la mezcla (P2) | Quitar #3 (−0.0003 según Caruana) | 0 en score, **−64 MB** de pesos | Ya medido. Hacerlo si el tamaño de `models/` es un problema |

**Sub #7 propuesta:** mezcla del #6 + lo que pase de C1 y C2 (y C3 si pasa). Es barata y de bajo riesgo.

---

## 4. Fase 2 · GPU, sobre la base T3c (candidatos para las subs #8 y #9)

| Id | Idea | Comando base | Ganancia esperada | Por qué |
|---|---|---|---|---|
| **G1** | **Búsqueda de hiperparámetros de T3c con Optuna** (m5 de Sophia, con `--amp`) | `python experiments/m5_optuna_unet.py --estudio t3c --pruebas 30` (en `feat/integra-sophia`, el `--base-args` por defecto ya es T3c con `--amp`), luego `--resumen` y `--confirmar 3` | **+0.002 a +0.008**: la más alta de las pendientes | T3c hereda `lr 2e-3`, `base 48`, `lote 16` y `wd 0.05 / drop 0.3` de configuraciones viejas (R10). Desde que cambiaron la base (GFS), las entradas (GFS 17×13, sin ridge) y las épocas (25), nunca se volvieron a ajustar. A3 ya mostró que las épocas importan (+0.006) |
| **G2** | **Miembro de viento con pérdida de velocidad y dirección** (S3) | T3c + `--perdida-viento vel_dir` (λ_vel, λ_dir chicos: 0.1–0.3) + `--vars U,V` opcional | +0.001 a +0.003 como miembro en U y V | Una pérdida distinta da errores distintos (diversidad). Ataca la contracción de la velocidad (−0.44 m/s de media en la #6). **Solo como miembro**: el modelo principal sigue con Σ RMSE/c |
| G3 | Miembro con DenseLoss en el viento (E2) | T3c + `--peso-viento 0.25` y `0.5` | +0.000 a +0.002 como miembro | El test tiene 53 % de horas de viento fuerte contra 33 % en el train. Riesgo: aleja la predicción de la media condicional, así que solo entra si suma a la mezcla en F2 **y** F3 |
| G4 | Más semillas en los miembros finales | 10 semillas para T3c (0–9), con `--amp` | +0.001 a +0.002 | Medir primero cuánto subió de 3 a 5 semillas en `e_t3c_s34`. Si fue ≥ +0.002, ir a 10 |
| G5 | U-Net "hermana" con hiperparámetros distintos (del top-3 de G1) como miembro | El 2.º y 3.º mejor de Optuna, 5 semillas | +0.001 a +0.003 | Diversidad barata: los buenos de Optuna que no ganan solos suelen sumar en la mezcla |

**Orden recomendado en GPU:** terminar la cola G → **G1** (lo más grande) → G2 y G3 sobre la mejor configuración
de G1 → G4 y G5 para la mezcla final. Cada miembro nuevo se evalúa con el punto 3 del protocolo (suma ≥ +0.001 a
la mezcla en F2 y F3).

**No repetir** (probado y descartado): forzamiento del día (8.2), GFS 00 UTC (8.3), análogos como miembro (P1),
ridge como entrada, historia larga, peso ×3 a horas evaluadas, ancho 64, ruido, rama FiLM, recencia en la pérdida
(T3b), 20 épocas.

---

## 5. Uso de los 5 envíos diarios

| Envío | Contenido | Objetivo |
|---|---|---|
| #7 | #6 + C1 + C2 (+ C3 si pasa) | Confirmar en el LB que la mezcla por zona y el suavizado suman (esperado +0.002 a +0.005) |
| #8 | T3c optimizado (G1) en la mezcla | La apuesta grande (esperado +0.003 a +0.008) |
| #9 | + miembros de viento G2 y G3 + G4 y G5 | Diversidad para U y V |
| Reserva | Un envío por día sin usar | Para corregir si algo sale mal |

Enviar solo lo que **gana en CV** (el LB no elige). Avisar en el grupo antes de cada envío.

### Las 2 submissions finales (privado = ~70 % de los días)
1. **La mejor mezcla en CV.**
2. **Una robusta y distinta:** sin los miembros o post-procesos más arriesgados (C3, G3), o con pesos solo por
   variable. Si la mejor y la robusta difieren en < 0.001 de CV, elegir como segunda la que tenga **menos varianza
   entre F2 y F3**.

---

## 6. Para congelar (en paralelo, no bloquea)

- **P3 determinismo:** seeds + `torch.use_deterministic_algorithms(True, warn_only=True)` +
  `CUBLAS_WORKSPACE_CONFIG=:4096:8`. Correr el notebook dos veces y comparar el hash del CSV.
- **Pesos > 100 MB** (4 miembros × 5 semillas ≈ 260 MB): subirlos a Hugging Face con el link en `models/README.md`,
  o podar con C4. `models/README.md` todavía describe la #3.
- `train/submission_notebook.ipynb` debe reproducir **exactamente** la mezcla elegida, con los post-procesos C1, C2 y C3
  si entran. Si el suavizado (C2) entra, el notebook tiene que predecir el test en todas las horas (`--pred-todas`).
- Integrar todo en `dev` por PR antes del 8 dic. Hoy `dev` está vacía.
