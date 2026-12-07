# Plan J · tres ideas de docs/referencias/papers que no se han probado (hacia 0.52)

**SynergIA · 2-12-2026 · escrito ANTES de correr.** Punto de partida: #17, LB público **0.51503** (CV 0.5048).
Para llegar a 0.52 faltan **+0.005**, el mismo tamaño que los saltos #13a→#15 juntos. Ninguna de estas ideas lo
garantiza sola: el objetivo realista es +0.001 a +0.002 cada una, sumadas en la mezcla.

Antes de elegirlas se revisó lo ya probado (`registor.md`, `MEJORAS_EQUIPO.md` §3, `MODELO_17.md` §5). Quedaron fuera:
importance weighting, DenseLoss, pérdida de velocidad y dirección, recalibrar el viento, más historia, transformers,
difusión y GAN, pseudo-etiquetas, especialistas por hora, zona o régimen, Markov, LightGBM sobre el error, y TTA.

## Por qué estas tres

Del historial salen dos lecciones:

1. **Lo que más subió la mezcla fueron miembros con otra base**, no con otra arquitectura sobre la misma base: corregir
   el GFS en vez del ridge (+0.014), y las FNO sobre el ridge (`fno_u2`, `fno_u2w`), que suman porque se equivocan distinto.
2. **El test es otro régimen** (más seco, más ventoso, más viento del este) y la red con pocos días memoriza. Lo que ayude
   a generalizar fuera de la distribución del train vale más en el privado que en junio.

J1 ataca la lección 1 con una base física nueva. J2 y J3 atacan la 2 con regularizadores pensados para cambio de distribución.

## J1 · Base MicroMet: el GFS con el viento ajustado al relieve

**Paper:** Liston, G. E. y Elder, K. (2006). *A meteorological distribution system for high-resolution terrestrial
modeling (MicroMet).* Journal of Hydrometeorology 7: 217–234. Ajuste de dirección según Ryan (1977).
Lo usan MeteoIO (SLF) y SnowModel como modelo de viento de terreno complejo.

**Idea.** Antes de la red, se pasa el viento del GFS interpolado por un modelo físico simple de relieve:

- velocidad: `s' = s · (1 + γs·Ωs + γc·Ωc)`, con Ωs = pendiente en la dirección del viento (sube en barlovento, baja en
  sotavento) y Ωc = curvatura (sube en crestas, baja en valles), ambas normalizadas a [−0.5, 0.5];
- dirección: `θ' = θ − γd·Ωs·sin(2(ξ − θ))`, que desvía el flujo para rodear el relieve (ξ = orientación de la ladera).

Los tres γ se ajustan por mínimos cuadrados en una grilla de 75 valores **solo con el train de cada contexto**, y la
red corrige esa base en vez del GFS crudo (`--sobre micromet`). RH y T quedan como en `--sobre gfs`.

**Por qué puede sumar.** Es una base nueva para U y V, que son el 63 % del error. El error que hereda la red es
distinto al de la base GFS y al del ridge, que es justo lo que hizo útiles a `u2` y a las FNO. Además es una
física legible para el reporte y el producto: "el viento acelera en crestas y barlovento y se frena en valles".

**Comprobado** (relieve sintético, sin data): cerro con viento del oeste de 5 m/s → cima 6.25, barlovento 6.63,
sotavento 4.13, lejos 5.00; el flujo se desvía alrededor del cerro; γ = 0 reproduce el GFS; la calibración recupera
los γ con los que se generó la verdad.

## J2 · C-Mixup: mezclar horas con objetivo parecido

**Paper:** Yao, H., Wang, Y., Zhang, L., Zou, J. y Finn, C. (2022). *C-Mixup: Improving Generalization in
Regression.* NeurIPS 2022. [arXiv 2210.05775](https://arxiv.org/abs/2210.05775). Reporta +5.8 % de robustez
fuera de distribución sobre el mejor método previo.

**Idea.** Cada muestra del lote se combina con otra, `x = λ·x_i + (1−λ)·x_j` y lo mismo para el objetivo, con
λ ~ Beta(2, 2). La pareja no es al azar: se elige con probabilidad `exp(−d²/2σ²)`, donde d es la distancia entre
los residuos medios del dominio (Y − base) / c_v de las dos horas. Así se mezclan horas con un error parecido
aunque vengan de regímenes distintos, y la red aprende menos del "tipo de día" que sabe reconocer en el train.
El mixup común, con parejas al azar, falla en regresión porque mezcla objetivos que no tienen nada que ver.

**Por qué puede sumar.** Ataca de frente lo que dice el registro: "la red memoriza días" (forzamiento diario −0.017,
historia larga −0.005). Es un regularizador que no se ha probado (sí se probó ruido en las entradas y dropout).

`--cmixup σ` (σ en unidades de c_v; probar 0.1 y 0.3) · `--cmixup-alfa 2`.

## J3 · SAM: mínimos planos

**Paper:** Foret, P., Kleiner, A., Mobahi, H. y Neyshabur, B. (2021). *Sharpness-Aware Minimization for Efficiently
Improving Generalization.* ICLR 2021. Para el caso fuera de distribución: [arXiv 2412.05169](https://arxiv.org/abs/2412.05169)
(cota de generalización OOD basada en la nitidez del mínimo).

**Idea.** En cada paso se calcula el gradiente en el peor punto a distancia ρ de los pesos actuales y con ese se
actualiza. La red termina en un mínimo plano, que cambia menos cuando las entradas se corren un poco, como pasa del
train (feb–jun) al test (jul–ago). Cuesta el doble por paso.

**Por qué puede sumar.** Hoy solo se usa EMA (pesos promediados), que busca lo mismo por otro camino. SAM es
compatible con EMA y con la U-Net y la FNO sin cambiar la arquitectura.

`--sam ρ` (probar 0.05 y 0.02).

## Cómo correrlo de punta a punta

1. **En la máquina que tiene `experiments/oof/` del #17** (la de Angelo): `git pull` de esta rama.
2. `bash experiments/colas/cola_plan_j.sh j1` (o `j2`, `j3`, `todo`). Deja los logs en `experiments/oof/<nombre>_log.txt`
   e imprime la regla de cada miembro; si J1 pasa, entrena solo su final de 5 semillas.
3. Si algún J1 dio `-> PASA`: `bash experiments/colas/armar_19_j.sh j1_t3c_mm` (o los que pasaron) →
   `submissions/sub_19_plan_j.csv` con la sanidad hecha.
4. Si la mezcla gana ≥ +0.001 sobre el #17 (CV 0.5048, lo imprime m10) y el equipo está de acuerdo, se sube:
   `kaggle competitions submit -c hackathon-ia-pucp-2026 -f submissions/sub_19_plan_j.csv -m "#19 plan J"`.

## Comandos (F2/F3, 3 semillas, pareados con `o_t3c_tta`: F2 0.4916, F3 0.4910)

```bash
T="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --folds F2,F3 --semillas 0,1,2"
# J1: t3c y fno_v1 sobre la base MicroMet (FNO: la familia que más se equivoca distinto)
python experiments/m7_unet_residual.py $T --sobre micromet --nombre j1_t3c_mm
python experiments/m7_unet_residual.py $T --sobre micromet --fno 32,12,10,4 --nombre j1_fno_mm
# J2: t3c con C-Mixup
python experiments/m7_unet_residual.py $T --sobre gfs --cmixup 0.1 --nombre j2_t3c_cmix01
python experiments/m7_unet_residual.py $T --sobre gfs --cmixup 0.3 --nombre j2_t3c_cmix03
# J3: t3c con SAM (doble de tiempo)
python experiments/m7_unet_residual.py $T --sobre gfs --sam 0.05 --nombre j3_t3c_sam05
python experiments/m7_unet_residual.py $T --sobre gfs --sam 0.02 --nombre j3_t3c_sam02
```

Orden sugerido por valor esperado y costo: J1 (las dos), J2 0.1, J3 0.05; el resto si queda tiempo de GPU.
Un solo entrenamiento a la vez (memoria del equipo).

## Reglas de aceptación (las mismas del #15–#17)

- **J1, miembro nuevo:** `a7_regla_combinada.py` contra la mezcla del #17 (46 días, F1+F2+F3): límite inferior del IC90
  > 0 y Δ no negativo en más de un fold → final de 5 semillas → entra a la mezcla. Necesita también la corrida en F1
  (`--folds F1`).
- **J2 y J3, reemplazo de t3c:** la variante sola debe ganar ≥ +0.002 en F2 **y** en F3 frente a `o_t3c_tta` con las
  mismas semillas. Si pasa, se propaga a vesp y rht (y a las FNO), y la mezcla con los reemplazos debe ganar
  ≥ +0.001 en F2 y F3 sobre el #17 → F1 (Δ ≥ 0) → finales de 10 semillas.
  Además, con el juez ponderado al test (`a10_juez_doble.py`): no puede perder (Δ ≥ −0.001), porque la razón de J2
  y J3 es el test.
- Nada se sube a Kaggle sin ≥ +0.001 del juez sobre el #17 y sin avisar al equipo: el cupo es de 10 por día, compartido.

## Riesgos

- J1: si la red ya aprendió este ajuste con `viento_relieve` y `dem_desc` (que entran como canales), la base MicroMet
  se parecerá a la GFS y no sumará diversidad. La señal temprana: la base sola (`base (micromet)` en la salida de m7)
  debería superar a `base (gfs)` en U y V.
- J2: mezclar entradas de GFS de dos horas no es un estado físico real; si σ es muy grande sube el sesgo. Por eso se
  prueban dos σ pequeños.
- J3: duplica el tiempo; con ρ grande se pierde ajuste (sube el error en F2 y F3 a la vez).

## Código

- `experiments/datos.py`: `viento_micromet()`, `calibrar_micromet()`, `_micromet_terreno()`.
- `experiments/m7_unet_residual.py`: `--sobre micromet` (en `preparar`), `--cmixup`, `--cmixup-alfa` y `--sam` (en
  `entrenar`, rama de pérdida estándar; no se combinan con `--ncl`, `--perdida-viento`, `--peso-viento` ni tareas auxiliares).
