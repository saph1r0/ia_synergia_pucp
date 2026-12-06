---
version: 1
slug: "prototipo-index-html"
primary_target: "prototipo/index.html"
related_targets: ["prototipo/agricultor.html","prototipo/municipalidad.html","prototipo/mapa.html"]
---

# Surface brief · prototipo Nina Willay

Scope: `prototipo/` (index, agricultor, municipalidad, mapa). Mode: operate (index works as the product's datasheet cover). Static HTML/CSS/JS; reads real 2024 model output from `prototipo/datos/semaforo.js`.
Audience and jobs: farmer in Marcará/Yungay decides whether to burn tomorrow (phone, sun, 2 levels); Carhuaz municipal risk officer approves and sends the day's warning (laptop, 3 colours + confidence); jury sees GFS vs model.
Constraints: data labelled as 2024 validation, never live; risk language, never permission; colour + word + mark; targets ≥ 48 px; Quechua pending validation; prototype not affiliated with the municipality.
Redesign: replaces the «Almanaque» world (user request, 6-dic). Reference image: `.impeccable/reference/hoja-tecnica.png` (Impeccable gallery, Stratum run 2).

## Direction contract
THESIS: Nina Willay is documented like an electronic component's datasheet: a part number (NW-1), a schematic of what goes in and what comes out, and numbered figures and tables that prove each claim. Refuses the friendly weather-app card stack.
OWN-WORLD: White paper (#FFFFFF), a solid signal-red top band (#C9102E) that is also the danger colour, near-black ink (#111111), light grey document strip (#F3F4F1), 1 px black hairline rules, square corners, no shadows. Archivo Narrow bold for display, Archivo for reading, JetBrains Mono for codes, units, hours and captions. Figures sit on faint grid paper inside a ruled frame with a «Figura N.» caption; data sits in «Tabla N.» ruled tables.
STORY: The farmer reads one verdict and one hour window and what to do; the officer reads Table 1 of districts, edits the warning and approves it; the jury reads Figure 1 (GFS → model → fire index → warning) and the evidence table, then slides the curtain.
FIRST VIEWPORT: Red band with wordmark and nav; meta row (PROTOTIPO tag, part number, date, data origin) with the part number NW-1 large at right; grey document strip of the 3-4 views; then the page's verdict or headline in condensed bold with its key words in red, and the figure or table beside or below it.
FORM: Hoja técnica (datasheet), pinned by the user from the Stratum gallery run 2. seed: none (pinned) — user: «2 · Hoja técnica» for «Rehacer todo el prototipo».
SIGNATURE MOVE: the schematic figure: a ruled box with inputs on the left and outputs on the right, wired by arrows; every view has one Figura and one Tabla.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
