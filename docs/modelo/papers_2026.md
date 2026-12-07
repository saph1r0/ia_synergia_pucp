# Papers 2026 · emuladores GFS→WRF, cambio de distribución y resultados negativos

**SynergIA · 2-12-2026.** Búsqueda de trabajos **nuevos** (2026, salvo uno) que no estaban en `docs/referencias/papers/README.md`,
`investigacion_papers.md` ni `PLAN_J_PAPERS.md`. Cada uno se comparó con los tres problemas medidos por el equipo:

- **P1:** el test está en otro régimen (más seco, más ventoso, más viento del este).
- **P2:** el viento fuerte se subestima; la vertiente oeste concentra el 75 % del error del viento.
- **P3:** hay pocos datos por celda (feb–jun).

Todos se revisaron en su fuente (página de arXiv o EGUsphere). Donde solo se leyó el resumen, o los números vienen de un
resumen extraído del HTML y no del texto literal, se indica.

## A. Los más parecidos al reto (buenos resultados y trabajo futuro)

| Paper (2026) | Qué hace | Resultados | Qué podemos tomar |
|---|---|---|---|
| **FiLMeR v1.0**: Prasad, Lad, Rafiuddin, Bhatia y Batra. Preprint EGUsphere egusphere-2026-4377, en revisión en GMD (discusión desde el 28-09-2026) | **El más parecido al reto:** emula los campos de superficie del WRF (9 km, India) a partir de **estados actuales y previos del GFS** más campos estáticos. Dos codificadores (forzamiento y fisiografía) y un decodificador condicionado con FiLM según la hora del día y el día del año. Seis variables, entre ellas T, humedad y viento | T2m con RMSE de 1.50 K, unas 38 000 veces más rápido que el WRF. En la v1.1, según las respuestas de los autores en la discusión: T 1.26 frente a 1.58 K y viento 2.38 frente a 2.70 m/s contra la mejor referencia | **Resultados negativos útiles:** (1) un solo codificador **le ganó** a dos (t3c y b3 usan un codificador GFS aparte); (2) lo que aporta FiLM es casi todo **temporal**; (3) lat/lon no ayudó; (4) la entrada de espaciado de grilla empeora en dominios no vistos; (5) eligieron el modelo final mirando el año de test, y lo reconocen como problema |
| **Sha et al.**: *AI-Based Regional Emulation for Kilometer-Scale Dynamical Downscaling*, arXiv 2602.18646 (NCAR); también en JGR: Machine Learning and Computation | Transformer Swin con FiLM más un posprocesador U-Net; de ERA5 o GDAS a 4 km horarios (CONUS404) | Viento a 10 m con RMSE de 1.30–1.47 m/s. Forzar cada 3 h baja el RMSE un 18–24 % frente a cada 6 h | **Negativos:** pierde varianza en escalas de 10–100 km (suaviza). Según el resumen extraído (no literal): sesgo frío en T2m y subestima el máximo diurno, lo mismo que corregimos a mano con T −0.15 K y −0.1 K/km |
| **Yu et al.**: *Generalizable Neural Downscaling of Earth System Model Wind Fields via Continuous Dynamics Modeling*, arXiv 2610.03757 | **FNO en U** con 32 bloques residuales para viento a 10 m; entrena con factores de escala al azar entre 3 y 6 | MAE de UV 0.046 frente a 0.142 de la interpolación (entrada de 0.75°) | Respalda los miembros FNO del #17. **Negativo:** sobreestima los vientos calmos (< 1 m/s) y no le gana a BCSD en la media climatológica (0.195 frente a 0.192 m/s). Revisar si nuestras FNO hacen lo mismo de noche en los valles |
| **JADNet**: Cui et al., JGR: Machine Learning and Computation (**solo se leyó el resumen**) | U-Net **multivariable conjunta**, de ERA5 a 25 km a WRF a 4 km, en la península arábiga (2014) | Supera a ERA5 interpolado en intensidad, momento y patrón de eventos extremos, incluido un **jet de brecha** (Tokar Gap) | El jet de brecha es viento canalizado por el relieve, análogo a nuestros valles. Sirve para comparar el modelo conjunto con los especialistas `vesp` y `rht` |

## B. El que más puede sumar: cambio de distribución (P1)

**Wang, Yadav y Ganguly (2026)**, *Domain-Adaptive Climate Downscaling Under Temporal Distribution Shift*, arXiv 2607.05645.

- **Qué hace:** combina un downscaler supervisado (RCAN) con un clasificador de dominio con inversión de gradiente
  (estilo DANN). Ese clasificador usa **las entradas de baja resolución del periodo nuevo, sin etiquetas**.
- **Resultados:** el MSE baja de 4.55 a 4.15 (2006–2040) y de 5.01 a 4.39 (2071–2099). Las ganancias son mayores donde el
  cambio es mayor. **En las zonas más altas el RMSE baja de unos 3.1 a 2.5 °C.**
- **Negativos:** corregir con mapeo de cuantiles después del modelo **empeoró** el resultado (4.93 frente a 4.55). El
  modelo sigue subestimando la cola alta y advierten que puede haber transferencia negativa.
- **Por qué nos sirve:** `test.npz["X"]` (GFS jul–ago) es data oficial sin etiquetas, justo lo que pide el método. Ya
  descartamos el *importance weighting* (repondera muestras) y las pseudo-etiquetas; DANN es otro mecanismo: alinea las
  representaciones internas de la red.
- Algunos números vienen de un resumen extraído del HTML, no del texto literal.

## C. Resultados negativos que nuestro modelo podría resolver

1. **Helbig et al. (2026)**, DEVINE mejorado, EGUsphere egusphere-2026-5871 (en revisión en NPG).
   - Viento de superficie en relieve complejo, entrenado con relieves sintéticos y simulaciones ARPS: MAE de 1.13 m/s,
     contra 1.23 m/s del WRF-LES.
   - **Falla en las tormentas de viento descendente (*downslope windstorms*): MAE de 5.6 m/s.**
   - Conecta directo con nuestro caso: el test tiene un 71 % de viento del este, y con viento del este la **vertiente
     oeste queda a sotavento**, con flujo descendente. Es justo donde concentramos el 75 % de la pérdida del viento.
   - Si mostramos que nuestro modelo, o la base MicroMet del Plan J, reduce el error en ese régimen, resolvemos el
     problema abierto del paper. Buena historia para el pitch.

2. **CORDEX-ML-Bench**: Rampal et al., arXiv 2606.29172 (40 configuraciones de 13 instituciones).
   - Los modelos entrenados con el pasado **subestiman sistemáticamente el cambio** en el periodo nuevo.
   - Un RMSE bajo no garantiza una buena climatología.
   - En temperatura, los modelos deterministas siguen siendo competitivos frente a la difusión y las GAN.
   - Respalda dos decisiones nuestras: descartar la difusión y aplicar correcciones de sesgo para julio–agosto.
   - El artículo de posición que lo acompaña (Rampal, Gutiérrez et al., arXiv 2611.40450, 30-11-2026) deja como retos
     abiertos la memoria temporal, el multivariable y la transferencia.

3. **Agana Navarro et al. (2026)**, *Assessing the Robustness of Climate Foundation Models under No-Analog Distribution
   Shifts*, arXiv 2603.23043.
   - Ante cambios "sin análogo", un modelo fundacional preentrenado (ClimaX) tiene el menor error absoluto pero **es el que
     más se degrada en términos relativos**. U-Net y ConvLSTM se degradan menos.
   - Sirve para justificar en el reporte por qué no usamos un modelo grande preentrenado.

4. **Singh et al. (2026)**, *Temporal Coverage over Density: Parsimonious Training-Set Design for ML Climate
   Downscaling*, arXiv 2606.07898.
   - Entrenar con un bloque contiguo del pasado da **los peores resultados**. Muestrear años repartidos rinde casi igual
     con una décima parte de los datos: el RMSE sube solo 3.13 % en precipitación y 12.81 % en temperatura.
   - Para nosotros: con solo feb–jun, cubrir **regímenes** importa más que tener muchas horas. Apoya reentrenar el
     modelo final con todo el train, incluido fines de junio.

5. **Cai et al. (2026)**, KiloGen, arXiv 2607.21460 (**solo se leyó el resumen**).
   - Difusión con muestreo posterior, sin pares de entrenamiento; reduce un 10 % el RMSE con viento mayor a 20 m/s en
     montaña (Shanxi, China).
   - No sirve para la métrica (RMSE), pero sí como "próximo paso" del producto: ensambles probabilísticos para alertas de
     viento.

6. **Hernanz et al. (2024)**, *On the limitations of deep learning for statistical downscaling of climate change
   projections*, Atmospheric Science Letters. Anterior a 2025; **solo se leyeron resúmenes de buscador**, no el texto.
   - Al extrapolar, la U-Net tuvo **más sesgo que el método lineal** en temperatura.
   - Respalda mantener el ridge como base y como miembro.

## D. Qué probar antes del cierre (8-12)

1. **DANN con el GFS de test** (sección B): ataca P1 con un mecanismo que no hemos probado. Antes, confirmar que usar
   `test.npz["X"]` sin etiquetas es conforme a las bases, como ya lo usamos para ponderar.
2. **Diagnóstico de viento descendente** (sección C.1): medir el error en la vertiente oeste con viento del este,
   comparando el #17 contra J1 MicroMet. Cuesta poco y, si mejora, es la historia del pitch.
3. **Condicionar con FiLM solo la hora del día**, nunca el día del año: el test (jul–ago) queda fuera del rango del train,
   y Getter 2024 (archivo 41 de `docs/referencias/papers/README.md`) advierte lo mismo.
4. **Cuidado con el LB público:** FiLMeR admite haber elegido su modelo mirando el test. Nuestras correcciones #13
   salieron de sondas al LB público (~30 % de los días), así que conviene que una de las 2 submissions finales sea la más
   conservadora.

## No verificado

- El paper base (Carhuancho et al. 2025): ScienceDirect devolvió 403; queda lo anotado en `docs/producto/CONTEXTO_SYNERGIA.md` §12.
- Un paper de una U-Net para viento de tifones (Taylor & Francis, doi 10.1080/19475705.2026.2707747): 403 y sin resumen
  encontrado en otro lado. Fuera de la lista.

## Enlaces

| paper | enlace |
|---|---|
| FiLMeR v1.0 | https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4377/ |
| Sha et al. 2026 | https://arxiv.org/abs/2602.18646 · https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2026JH001313 |
| Yu et al. 2026 | https://arxiv.org/abs/2610.03757 |
| JADNet (Cui et al. 2026) | https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2026JH001275 |
| Wang, Yadav y Ganguly 2026 | https://arxiv.org/abs/2607.05645 |
| Helbig et al. 2026 (DEVINE) | https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5871/ |
| CORDEX-ML-Bench | https://arxiv.org/abs/2606.29172 |
| Rampal et al. 2026 (CORDEX, posición) | https://arxiv.org/abs/2611.40450 |
| Agana Navarro et al. 2026 | https://arxiv.org/abs/2603.23043 |
| Singh et al. 2026 | https://arxiv.org/abs/2606.07898 |
| KiloGen (Cai et al. 2026) | https://arxiv.org/abs/2607.21460 |
| Hernanz et al. 2024 | https://doi.org/10.1002/asl.1195 |
| Revisión crítica 2026 (MDPI Water 18:271) | https://www.mdpi.com/2073-4441/18/2/271 |
