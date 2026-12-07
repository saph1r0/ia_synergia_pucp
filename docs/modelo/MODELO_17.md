# Submission #17 · el mejor modelo (LB público 0.51503, puesto 6)

Guía para el equipo: qué es el #17, cómo se llegó a él desde el #12 (0.51027) y cómo reproducirlo.
El detalle de cada prueba (con sus reglas escritas antes de correr) está en `docs/modelo/registor.md`.

## 1. Resumen

| | LB público | Puesto |
|---|---|---|
| #12 (mezcla de 6 U-Net, 10 semillas) | 0.51027 | 13 |
| **#17 (9 miembros + correcciones de sesgo del test)** | **0.51503** | **6** |

El salto vino de dos fuentes:

1. **Correcciones de sesgo de julio–agosto** (+0.0031). El modelo se entrena con feb–jun y el test es la estación seca.
   Esos sesgos no se ven en la validación de junio; se midieron con las constantes oficiales del score y con envíos de prueba.
2. **Tres miembros de otra familia: FNO** (Fourier Neural Operator, `m7 --fno`) (+0.0017). Suman porque se equivocan distinto
   a las U-Net, sobre todo los que corrigen el **ridge** en vez del GFS.

## 2. Composición

**Miembros** (archivo de pesos y receta: `submissions/sub_17_fno_u2w_corr.json`):

| miembro | qué es | semillas (test) |
|---|---|---|
| t3c | U-Net que corrige el GFS + codificador GFS 17×13, sin ridge de entrada | 10 |
| b3 | U-Net sobre GFS + 17×13 con el ridge con recencia como entrada | 10 |
| u3 | U-Net sobre GFS con ridge con recencia (sub #3) | 10 |
| u2 | U-Net que corrige el ridge M1 (sub #2) | 10 |
| vesp | especialista U,V (configuración de t3c) | 10 |
| rht | especialista RH,T (configuración de t3c) | 10 |
| **fno** | FNO sobre el GFS (`--fno 32,12,10,4`, config. de t3c) | 5 |
| **fno_u2** | FNO sobre el ridge M1 (config. de u2, 30 épocas) | 5 |
| **fno_u2w** | FNO sobre el ridge con recencia (`--ridge oof/ridge_M1w_24h.npz`) | 5 |

**Pesos por variable** (símplex, ajustados en F2+F3; CV 0.5048):

| | t3c | b3 | u3 | u2 | vesp | rht | fno | fno_u2 | fno_u2w |
|---|---|---|---|---|---|---|---|---|---|
| RH | .11 | .08 | – | – | .11 | .38 | .16 | – | .16 |
| T | .05 | – | .03 | – | .05 | .64 | – | .03 | .21 |
| U | .06 | – | .05 | .08 | .47 | .06 | .20 | – | .08 |
| V | .13 | .01 | – | .05 | .36 | .13 | .22 | – | .10 |

**Correcciones aplicadas después de la mezcla** (mismas para todo el test):

| corrección | de dónde sale | aporte en el LB |
|---|---|---|
| RH + 1.2 % | constantes oficiales del score (c_v = RMSE de la climatología en TODO el test) → sesgo de RH del test ≈ +1.2 ± 0.8; el envío de prueba dio +1.6 en el público | +0.0014 |
| T − 0.15 K | sesgo de F3 (−0.11) + envío de prueba (público ≈ −0.12) | +0.0010 |
| T − 0.1 K por km sobre la altura media | patrón que se repite en mayo y junio: picos demasiado cálidos, valles demasiado fríos | +0.0006 |

## 3. Historia de envíos del 30-11 / 1-12

| # | cambio | LB | |
|---|---|---|---|
| 12 | punto de partida | 0.51027 | |
| 13a | RH + 1.2 | 0.51171 | ✅ |
| 13b | + T − 0.15 | 0.51274 | ✅ |
| 13c / 13d | U + 0.1 / V + 0.1 (sondas) | 0.51215 / 0.51201 | ❌ el viento no tiene sesgo constante |
| 13e | T por hora (patrón de junio) | 0.51196 | ❌ no se repite en julio |
| 13f | + T por altura | 0.51338 | ✅ |
| 14 | + fno | 0.51424 | ✅ |
| 15 | + fno_u2 | 0.51487 | ✅ |
| 16 | + ciclo diario de RH −8 % | 0.51483 | ❌ |
| **17** | **+ fno_u2w** | **0.51503** | ✅ **mejor** |
| 18b | + RH según la anomalía sinóptica | 0.51409 | ❌ funcionaba en may/jun, no en julio |

## 4. Cómo se decidía (juez)

- **Juez local:** F1 (17–31 may), F2 (1–15 jun), F3 (16–30 jun); pesos de la mezcla ajustados en un fold y evaluados en el otro.
- **Miembro nuevo:** regla de 46 días (`experiments/a7_regla_combinada.py`, F1+F2+F3, bootstrap por días): entra si el límite
  inferior del IC90 > 0 y no pierde en más de un fold. Con `--extra` se compara contra la mezcla actual.
- **Juez doble** (`experiments/a10_juez_doble.py`): además del score normal, uno ponderado a la mezcla de regímenes del test
  (más horas ventosas y secas).
- **Control de mayo con base ampliada:** `experiments/a11_control_f1_base.py`.
- **Correcciones de sesgo:** solo se pueden medir en el LB (junio no tiene el clima de julio); se aceptaron las que subieron el
  LB y además tenían apoyo independiente (constantes oficiales o patrón que se repite en mayo y junio).

## 5. Qué NO funcionó (para no repetirlo)

Importance weighting por régimen, pseudo-etiquetas como miembro (sí sirven para un modelo único liviano: CV 0.4977 solo),
FNO especialistas (U,V y RH,T), FNO con menos modos o 40 épocas, FNO sobre ridge + GFS 17×13, FNO de predicción directa,
especialista de viento sin la hora, sesgo del viento (constante, por altura, por régimen, estirado), T por hora, RH por altura,
ciclo diario de RH, anomalía sinóptica de RH, LightGBM sobre el error de la mezcla, cadenas de Markov (pesos por régimen),
píxeles vecinos (suavizado y mezcla espacial), punto de rocío como objetivo.

**Por qué ya no sube más:** el viento es el 63 % del error y lo que falta son vientos locales (valle, ladera, foehn) que dependen
de información que el GFS oficial no trae (estabilidad, capas altas); con ~120 días independientes, más complejidad memoriza.

## 6. Cómo reproducir el #17

Requiere `data/` (Kaggle) y los ridge `experiments/oof/ridge_M1_24h.npz` y `ridge_M1w_24h.npz` (`m2_ridge_oof.py`).

```bash
# finales de las 3 FNO (5 semillas, todo el train → predicción del test)
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --fno 32,12,10,4 --coords --wd 0.05 --drop 0.3 --ema 0.999"
python experiments/m7_unet_residual.py $F --sobre gfs --static 8 --gfs17 16 --epocas 25 --folds "" --final --semillas 0,1,2,3,4 --nombre fno_v1_fin
python experiments/m7_unet_residual.py $F --sobre ridge --ridge-in --epocas 30 --folds "" --final --semillas 0,1,2,3,4 --nombre fno_u2_fin
python experiments/m7_unet_residual.py $F --sobre ridge --ridge-in --ridge oof/ridge_M1w_24h.npz --epocas 30 --folds "" --final --semillas 0,1,2,3,4 --nombre fno_u2w_fin
# (las OOF de validación salen igual con --folds F2,F3 --semillas 0,1,2 y los nombres fno_v1, fno_u2, fno_u2w)

# mezcla + correcciones → submissions/sub_17_fno_u2w_corr.csv
bash experiments/colas/armar_17.sh
```

Los 6 miembros U-Net vienen del #12 (`train/submission_notebook.ipynb` y `submissions/sub_12_plan_v6.json`).
**Pesos de los modelos:** no van en git (1.6 GB en `models/`); se subirán a Hugging Face/Drive con enlace.
`armar_18.sh` = lo mismo con las FNO en 10 semillas (estimado +0.00005; no se subió).

## 7. Pendiente

1. Respuesta de la organización sobre el GFS de t+1/t+2 → elegir las 2 finales (#17 + el #17 sin correcciones, o #17 + seguro).
2. Notebook reproducible del #17 (hoy reproduce el #9) y pesos en Hugging Face/Drive.
3. Producto, reporte y video.
