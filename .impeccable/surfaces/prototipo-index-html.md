---
version: 1
slug: "prototipo-index-html"
primary_target: "prototipo/index.html"
related_targets: []
---

# Surface brief · Ficha NW-1 (portada del pitch)

Scope: `prototipo/index.html` (persuade, pitch cover) with `base.css` + `ficha.css`; since 6-dic the same world also governs the three working views (operate): `agricultor.html`, `municipalidad.html`, `mapa.html`, with `base.css` + `estilo.css`. In the views the world keeps their compositions and functions; each view has exactly one dark window (its map), everything else is the white page. «Hoja técnica» is retired (archived in `.impeccable/estilo-hoja-tecnica.css` and `.impeccable/index-hoja-tecnica.html`).
Audience and job: the jury must understand in seconds what Nina Willay does, believe it beats the free forecast, and open the product; the Carhuaz risk officer must see a tool they would pay for.
Proof: real 2024 model output from `prototipo/datos/semaforo.js` (map at 13 h, per-zone levels at 7/10/13/16/19 h, June 2024 metrics vs WRF). The «6 p. m.» delivery is a plan, labelled as such.
Constraints: actions and nav accents in the logo's brand red #C9102E (user, 6-dic; earlier añil, before that orange), replacing the orange at the user's request (6-dic, colorize: «sofisticado, inmersivo, colores no fuertes, moderno»); coral only for danger and measured figures; risk language, never permission; data labelled as 2024 validation, never live; colour + word for every level; targets ≥ 44 px; Spanish with accents; no invented numbers.
Redesign: replaces «Hoja técnica» on the cover (user, 6-dic: «algo más moderno y elegante… para un pitch»). The user chose the category standard in the direction round.

## Direction contract
THESIS: The category standard played straight: a modern product landing where the live product is the hero. Refuses the datasheet cover and any folkloric costume.
OWN-WORLD: Palette «Quebrada», light everywhere (user, 6-dic). Warm stone page #F4F1EB, surface #FBFAF7, ink #1C1A17. The map window is light too (surface #FBFAF7, hairline #E2DCD2, stone well #ECE7DF around the map); only the map itself and its overlay chips/pins are dark. Actions and the active nav item in the brand red of the logo #C9102E (user, 6-dic: replaced the añil); levels in muted coral #C04F47 / ochre #D6A243 / sage #579577 (map no-danger #1F3A31), always with their word. Archivo 400–800, tabular numerals; JetBrains Mono only for dates and hours inside the map window. Radius 10–14 px, soft single-layer shadow on the window only.
STORY: The visitor reads the promise, sees the free forecast flip to NW-1 on the real 29-jul-2024 map, reads the measured figures, follows the three-step flow drawn from the same day's data, sees the two screens (farmer, municipality), checks the per-zone proof, reads the problem (fires in Áncash, who it serves, what it never says), and opens «Ver el aviso de mi zona».
FIRST VIEWPORT: Stone sticky nav (symbol + wordmark, four views, red «Ver mi zona»; below 980 px the views drop to a second scrollable row). Centred headline at ~72 px over a one-line subtitle and two buttons (red primary «Ver el aviso de mi zona», ghost «Ver el parte del día»). Below, the dark product window starts above the fold at container width: map canvas left, the farmer's warning card and a 3-zone × 5-hour strip right, a Gratis | NW-1 switch in its top bar.
FORM: canon (category standard), chosen in the direction round; seed:c89fbe868f90a3cb. Craft bar set by the user: Linear / Vercel, Windy / Ventusky, Stripe, Pachama / Overstory.
SIGNATURE INTERACTION: the Gratis → NW-1 wipe: on load the map shows the free forecast (mostly green: 14 % of the domain in danger at 1 p. m.), then a vertical wipe reveals NW-1's amber and red; the switch and a draggable divider replay it; the hour strip and warning card are computed from the same day. Reduced motion: static NW-1 with the switch still working.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
