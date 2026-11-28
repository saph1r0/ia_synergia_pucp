# D10 · ¿Dónde y cuándo falla el viento? (1 página)

**Modelo analizado:** ridge R01 (submission #1, λ=5, GFS t−1..t+1), predicciones fuera de fold en
F1–F3, solo horas evaluadas (343 h × 2450 píxeles). Se reproduce con
`python experiments/d10_errores_viento.py`. Tablas completas en `informe_D10_tablas.md` y mapas en
`figs/d10/`.

## Hallazgos

1. **El problema es que el ridge no alcanza los vientos fuertes.** El WRF promedia 3.2 m/s y el ridge
   2.8 (el GFS, 1.7). Cuando el WRF sopla a más de 6 m/s, el ridge se queda corto en 1.5 a 4.5 m/s.
   Es la "regresión a la media" de un modelo lineal por píxel.
2. **Dónde:** el error del viento por píxel sigue a la velocidad media del WRF (correlación 0.67).
   Los puntos críticos son las crestas de la **Cordillera Negra** (SO del dominio, ~−77.8, −9.85) y
   una zona alta en el borde oeste (~−78.0, −9.3). No es un efecto de borde del WRF: el interior tiene
   más error que los bordes. **El 20 % de los píxeles aporta el 45 % de la pérdida del viento.**
3. **El lado oeste de la divisoria** (Callejón de Huaylas, Cordillera Negra y vertiente del Pacífico)
   es el 61 % de los píxeles pero el **75 % de la pérdida del viento**. La vertiente este es la más fácil
   (RMSE U 1.42 vs 2.07).
4. **Cuándo:** a las 00 UTC (reinicio del WRF) el error es casi cero (0.2 m/s). Desde las 03 UTC sube a
   ~1.8 y el **peor momento es las 21 UTC (16 h de Lima)**, con 19 % de la pérdida, por el viento de
   la tarde (valle–montaña) que el GFS no ve.
5. **Con viento GFS fuerte** el error crece: esas horas son el 31 % de los datos y el 40 % de la pérdida.
   **El test tiene 53 % de horas de viento fuerte** (el train, 33 %): el viento pesará más en julio.
6. Con viento del **oeste** el ridge falla más que con viento del este (32 % de la pérdida con 27 % de
   las horas). En el test el viento del oeste es menos frecuente (14 % vs 36 %).
7. **El tipo de relieve local casi no separa el error** (valle, ladera y cresta pierden ~1/3 cada uno), y
   los descriptores del DEM correlacionan poco con el error por píxel (|r| ≤ 0.23; el mayor es el
   abrigo hacia el oeste). Lo que importa es **el patrón espacial completo** (qué cresta, qué paso), no
   un número local.

## Qué implica para el modelado

- **U-Net (M7/M8):** tiene sentido. Ve el patrón espacial completo y puede aprender dónde acelera el
  viento. Revisar en la validación si mejora en la **vertiente oeste** y a las **21 UTC**.
- **Pérdida:** el ridge subestima los extremos. Una red entrenada con Σ RMSE/c no debería suavizar
  tanto, pero conviene vigilar el p99 de la velocidad predicha (WRF 10.2, ridge 9.2).
- **LightGBM (M3):** la hora y el régimen de viento del GFS (catálogo por hora) son buenas entradas.
  Los descriptores locales del DEM aportarán poco solos; combinarlos con el viento GFS (D11).
- **Validación:** como el test es más ventoso, al elegir modelos revisar también el score en las
  horas `regimen_viento == 'fuerte'`.

## Para el producto (pitch)

Las zonas donde el viento del WRF es más fuerte (crestas de la Cordillera Negra y pasos altos) son
justo donde el GFS falla más: ahí el modelo aporta más valor para andinistas o alertas de viento.
