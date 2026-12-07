---
name: Nina Willay
description: Aviso del fuego para Carhuaz y Yungay. Un solo mundo visual, «Ficha NW-1» con la paleta «Quebrada», para la portada del pitch y las tres vistas de trabajo.
colors:
  fondo: "#F4F1EB"
  fondo-2: "#ECE7DF"
  superficie: "#FBFAF7"
  linea: "#E2DCD2"
  linea-2: "#D2CABD"
  tinta: "#1C1A17"
  tinta-2: "#4D4842"
  tinta-3: "#6B655C"
  sobre-tinta: "#F7F4EE"
  accion: "#C9102E"
  accion-hover: "#AE0D27"
  accion-hondo: "#A50D26"
  accion-tinte: "#F9E3E6"
  sobre-accion: "#FFFFFF"
  rojo: "#C04F47"
  rojo-texto: "#A13A31"
  rojo-tinte: "#F5E2DE"
  rojo-tinte-2: "#F0D5D0"
  sobre-rojo: "#FFFFFF"
  ambar: "#D6A243"
  ambar-texto: "#77541A"
  ambar-tinte: "#F4EAD5"
  sobre-ambar: "#2A1D06"
  sobre-ambar-2: "#4A3812"
  verde: "#579577"
  verde-texto: "#2E6A4F"
  verde-tinte: "#E0ECE4"
  verde-tinte-2: "#D3E5DA"
  verde-borde: "#C3D9CB"
  noche: "#FBFAF7"
  noche-2: "#F4F1EB"
  noche-linea: "#E2DCD2"
  noche-borde: "#E2DCD2"
  noche-texto: "#1C1A17"
  noche-texto-2: "#6B655C"
  sobre-mapa: "#ECE8E1"
  sobre-mapa-2: "#A5ABAE"
  mapa-fondo: "#ECE7DF"
  mapa-sin: "#1F3A31"
  mapa-sin-ley: "#2F5546"
  velo: "rgba(15,19,22,.9)"
  nav-fondo: "rgba(244,241,235,.94)"
typography:
  display:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(40px, 4.6vw, 66px)"
    fontWeight: 780
    lineHeight: 1.03
    letterSpacing: "-0.035em"
  headline:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(34px, 4.2vw, 54px)"
    fontWeight: 780
    lineHeight: 1.04
    letterSpacing: "-0.035em"
  headline-seccion:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(30px, 3.6vw, 46px)"
    fontWeight: 760
    lineHeight: 1.08
    letterSpacing: "-0.03em"
  cifra:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "52px"
    fontWeight: 760
    lineHeight: 1
    letterSpacing: "-0.03em"
    fontFeature: "tnum, lnum"
  title:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-0.015em"
  caption:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.4
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "13.5px"
    fontWeight: 650
    lineHeight: 1.3
  label-nivel:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "11.5px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.01em"
  mono:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "12.5px"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  etiqueta: "6px"
  celda: "7px"
  lienzo: "8px"
  s: "10px"
  r: "14px"
  lugar: "16px"
  veredicto: "20px"
  pildora: "999px"
spacing:
  xs: "6px"
  s: "10px"
  m: "14px"
  l: "22px"
  xl: "28px"
  bloque: "44px"
  grupo: "56px"
  seccion: "112px"
  ancho: "1200px"
components:
  button-primary:
    backgroundColor: "{colors.accion}"
    textColor: "{colors.sobre-accion}"
    typography: "{typography.label}"
    rounded: "{rounded.pildora}"
    padding: "0 20px"
    height: "46px"
  button-primary-hover:
    backgroundColor: "{colors.accion-hover}"
    textColor: "{colors.sobre-accion}"
  button-secondary:
    backgroundColor: "{colors.superficie}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.pildora}"
    padding: "0 20px"
    height: "46px"
  button-secondary-hover:
    backgroundColor: "{colors.fondo-2}"
  button-pressed:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.sobre-tinta}"
    rounded: "{rounded.pildora}"
  link-action:
    textColor: "{colors.accion-hondo}"
    height: "44px"
  nav-link:
    textColor: "{colors.tinta-2}"
    rounded: "{rounded.s}"
    padding: "9px 12px"
  nav-link-active:
    textColor: "{colors.tinta}"
  nivel-sin:
    backgroundColor: "{colors.verde-tinte}"
    textColor: "{colors.verde-texto}"
    typography: "{typography.label}"
    rounded: "{rounded.pildora}"
    padding: "3px 10px 3px 8px"
  nivel-ambar:
    backgroundColor: "{colors.ambar-tinte}"
    textColor: "{colors.ambar-texto}"
    rounded: "{rounded.pildora}"
  nivel-rojo:
    backgroundColor: "{colors.rojo-tinte}"
    textColor: "{colors.rojo-texto}"
    rounded: "{rounded.pildora}"
  celda-sin:
    backgroundColor: "{colors.verde-tinte}"
    textColor: "{colors.verde-texto}"
    typography: "{typography.label-nivel}"
    rounded: "{rounded.celda}"
    height: "28px"
  celda-ambar:
    backgroundColor: "{colors.ambar}"
    textColor: "{colors.sobre-ambar}"
    rounded: "{rounded.celda}"
    height: "28px"
  celda-rojo:
    backgroundColor: "{colors.rojo}"
    textColor: "{colors.sobre-rojo}"
    rounded: "{rounded.celda}"
    height: "28px"
  ventana-mapa:
    backgroundColor: "{colors.noche}"
    textColor: "{colors.noche-texto}"
    rounded: "{rounded.r}"
    padding: "18px"
  selector:
    backgroundColor: "{colors.superficie}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.pildora}"
    padding: "0 40px 0 18px"
    height: "46px"
  campo-busqueda:
    backgroundColor: "{colors.superficie}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.r}"
    padding: "0 16px"
    height: "56px"
---

# Design System: Nina Willay

> **Estado al 6-dic-2026:** el usuario eligió `output/diseno/v2/exploracion-ihc.html` como diseño institucional y pidió conservar su mapa refinado. La vista del usuario final está pendiente. Este documento conserva el sistema visual anterior de Sophia como referencia histórica; los criterios vigentes están en `docs/producto/ESTADO_DISENO.md`.

## Overview

**Creative North Star: "La ventana sobre la quebrada"**

Nina Willay se ve como un producto moderno de su categoría jugado sin disfraz: sofisticado, inmersivo y de colores no fuertes. Cada página tiene una sola ventana de mapa donde vive la salida real del modelo; todo lo que se lee está en la página, todo lo que se mide y se dibuja sobre el territorio está en la ventana. El mismo mundo, «Ficha NW-1» con la paleta «Quebrada», gobierna las cuatro páginas de `prototipo/`: la portada del pitch (`index.html`, persuadir) y las tres vistas de trabajo (`agricultor.html` «Mi zona», teléfono primero; `municipalidad.html` «Parte del día»; `mapa.html` «Mapa vivo»), que sirven para operar.

Las cuatro páginas usan la versión clara de la paleta: piedra cálida, porque el agricultor lee Mi zona en el teléfono y al sol, la municipalidad lee el Parte del día en la laptop de la oficina, y el jurado, el COER y la prensa ven el Mapa vivo en una laptop o un proyector. La ventana del mapa también es clara; lo único oscuro es el mapa mismo y lo que se dibuja encima. El color se gana. El rojo de la marca, el carmesí del logo, solo empuja a la acción; el coral, el ocre y la salvia solo dicen peligro, y nunca aparecen sin su palabra. Los números de la página se escriben en Archivo con cifras tabulares; la letra monoespaciada queda encerrada en la ventana (fechas y horas) y en las rutas de código. Los datos son salidas reales de validación de 2024 (`prototipo/datos/semaforo.js`), siempre con su procedencia a la vista. El lenguaje es de riesgo, nunca de permiso.

La densidad cambia según la tarea sin cambiar de mundo: la portada respira con secciones de 112 px y titulares grandes; las vistas de trabajo son compactas, con tablas de filetes, celdas de nivel y una columna de mapa fija. Se rechazan la portada tipo hoja de datos y cualquier disfraz folclórico.

**Key Characteristics:**
- Paleta «Quebrada» en su versión clara en las cuatro páginas: piedra cálida y filetes de 1 px.
- Una sola ventana de mapa por página, clara como la página; lo único oscuro es el mapa y sus rótulos.
- Rojo de la marca (#C9102E) solo en acciones, foco, selección y vista activa; coral (#C04F47), ocre y salvia solo para niveles, siempre con su palabra.
- Archivo para todo el texto; JetBrains Mono solo dentro de la ventana y en rutas de código.
- Pastillas redondas para acciones y niveles; esquinas de 14 px para la ventana y los paneles.
- Procedencia de los datos visible en cada vista.

## Colors

Piedra cálida en todas las páginas, incluida la ventana del mapa; el rojo carmesí de la marca, escaso, para actuar; una tríada de peligro apagada (coral, ocre, salvia) reservada para los niveles; y lo oscuro solo en el mapa y en los rótulos que flotan sobre él.

### Primary
- **Rojo de la marca** (accion, #C9102E): el carmesí del logo. Botones principales («Ver mi zona», «Ver el aviso de mi zona», «Ver el día», «Aprobar y enviar», «Escuchar»), el subrayado de 2 px de la vista activa en la navegación, el anillo de foco (también el del lienzo de la portada y su manija), el contorno de la etiqueta de zona abierta, el filete de 2 px del campo de búsqueda y del mensaje enfocados, y el color de acento de los controles nativos. Lleva texto blanco (sobre-accion, 5.8:1). Al pasar el cursor va a accion-hover (#AE0D27, 7.3:1 con blanco).
- **Rojo de la marca hondo** (accion-hondo, #A50D26): enlaces de acción en texto («Abrir Mi zona», «Abrir el parte del día», «Cambiar»); 6.9:1 sobre piedra.
- **Tinte de la marca** (accion-tinte, #F9E3E6): el fondo de la selección de texto, con texto en tinta. En la portada, una bruma carmesí al 5 % detrás de la ventana, sobre un degradado de piedra a piedra 2, es la única luz ambiental del sistema.
- **Rojo de la marca frente a coral.** Son dos rojos con dos trabajos. El carmesí de la marca (#C9102E) es saturado y solo marca lo que se pulsa, lo enfocado, lo seleccionado y la vista activa; nunca va sin texto de acción ni junto a un dato. El coral apagado (#C04F47) es solo el nivel de peligro y siempre va con su palabra («Rojo», «Tarde peligrosa»).

### Secondary
- **Coral** (rojo) con **texto sobre coral** (sobre-rojo, blanco, 4.7:1): relleno de la celda «Rojo», del cuadro de marca, de la etiqueta de zona en rojo sobre el mapa y de los rieles de NW-1; píxeles rojos del mapa.
- **Coral texto** (rojo-texto): la palabra de peligro y las cifras medidas de NW-1 (69 %, 86 de 100, 1434), la frase de riesgo de los titulares («el fuego se escapa fácil»).
- **Tintes coral** (rojo-tinte, rojo-tinte-2): fondo del veredicto «TARDE PELIGROSA», de la píldora «Rojo» y de los días peligrosos de la semana.
- **Ocre** (ambar) con **texto sobre ocre** (sobre-ambar, 7.1:1; sobre-ambar-2 para la línea secundaria de la etiqueta): celda y etiqueta «Ámbar», píxeles ámbar del mapa. **Ocre texto** (ambar-texto) y **tinte ocre** (ambar-tinte): la píldora «Ámbar» y el resumen del pico en ámbar.
- **Salvia** (verde), **salvia texto** (verde-texto), **tintes salvia** (verde-tinte, verde-tinte-2) y **borde salvia** (verde-borde): «Sin peligro» en la página (celdas con filete salvia, píldoras, horas y días sin peligro, veredicto seguro). En la tira de la ventana de la portada, la celda «Sin» usa el mismo tinte salvia.
- **Sin peligro del mapa** (mapa-sin) y **su cuadro de leyenda** (mapa-sin-ley): el verde hondo del lienzo dentro de la ventana y su cuadro en la leyenda, un poco más claro para que se distinga del fondo. El lienzo de las tres páginas con mapa pinta solo tres colores: mapa-sin, ambar y rojo.

### Neutral
- **Piedra** (fondo), **piedra 2** (fondo-2), **superficie** (superficie): el fondo de página; las bandas alternas de la portada, los paneles («Redacción», pantallas, estado vacío), el hover de botones secundarios y de la navegación, el código en línea; y la cara de botones secundarios, campos, selector, diálogo y maquetas.
- **Filete** (linea) y **filete marcado** (linea-2): separadores de tablas y secciones, bordes interiores de paneles y botones secundarios, rieles vacíos.
- **Tinta** (tinta), **tinta 2** (tinta-2), **tinta 3** (tinta-3, 5.1:1 sobre piedra): texto principal, bajadas y párrafos, notas, fuentes, cabeceras de tabla. La tinta también rellena el estado pulsado de un botón (con sobre-tinta) y la columna de la hora activa.
- **Ventana** (noche #FBFAF7, noche-2 #F4F1EB, noche-borde y noche-linea #E2DCD2): la ventana del mapa, su barra superior, su borde y sus separadores. Conservan el nombre «noche» pero hoy llevan valores claros: superficie, piedra y filete. **Fondo del lienzo** (mapa-fondo, #ECE7DF): el pozo de piedra 2 detrás del lienzo y de los controles segmentados.
- **Texto de la ventana** (noche-texto, tinta #1C1A17; noche-texto-2, tinta 3 #6B655C): textos y leyendas dentro de la ventana; noche-texto también rellena el segmento activo de un control (con texto noche) y el acento del deslizador.
- **Sobre el mapa** (sobre-mapa #ECE8E1, sobre-mapa-2 #A5ABAE): lo claro que se dibuja sobre el lienzo oscuro: pines, la línea y la manija de la cortina o del divisor, el texto de los rótulos y etiquetas sobre velo (sobre-mapa-2 para su línea secundaria y el contorno de la zona de referencia).
- **Velo** (velo): fondo oscuro de rótulos, etiquetas de zona y avisos que flotan sobre el lienzo; también el anillo de 2 px que separa una etiqueta rellena de nivel del mapa. **Barra de navegación** (nav-fondo): la barra pegajosa translúcida.

### Named Rules
**The Rojo De Marca Que Empuja Rule.** El rojo carmesí de la marca (#C9102E, el del logo) se usa solo en acciones, en el foco, en la selección y en el subrayado de la vista activa, siempre con texto blanco cuando rellena. Nunca colorea un dato, un nivel ni un titular. No se confunde con el coral apagado del peligro (#C04F47): el carmesí dice «pulsa aquí»; el coral dice «peligro» y siempre lleva su palabra.

**The Color Con Palabra Rule.** Coral, ocre y salvia solo existen para los niveles de peligro y para las cifras medidas de NW-1. Cada color de nivel lleva siempre su palabra, en la página y en la ventana: «Sin / Ámbar / Rojo» en las celdas, «Tarde peligrosa / Sin peligro» en el veredicto, la palabra junto al cuadro en leyendas y etiquetas del mapa.

**The Gratis en Gris Rule.** El pronóstico gratis se dibuja en gris y tinta (rieles linea-2, cifras en tinta); solo NW-1 lleva coral en sus cifras. La comparación se lee sin leyenda.

**The Piedra En Todas Rule.** Las cuatro páginas usan la versión clara de la paleta; no hay tema oscuro de página. La pantalla se lee al sol en el teléfono (Mi zona), en la laptop de la oficina (Parte del día) y en la laptop o el proyector del jurado, el COER y la prensa (Mapa vivo): en los tres casos un fondo claro se lee mejor. La ventana del mapa también es clara: los tokens noche son valores de piedra, superficie y tinta. Lo único oscuro de cualquier página es el lienzo del mapa y lo que flota sobre él (regla Una Sola Noche).

## Typography

**Display Font:** Archivo (con system-ui, sans-serif), servida localmente en `prototipo/fuentes/`.
**Body Font:** Archivo.
**Label/Mono Font:** JetBrains Mono (con ui-monospace), solo en los casos de la regla Mono Encerrado.

**Character:** una grotesca de peso variable, apretada y firme en los titulares (780 con −0.035em) y tranquila en el cuerpo (400 a 17 px). Los pesos intermedios (550, 650, 760) dan la jerarquía sin cambiar de familia.

### Hierarchy
- **Display** (780, clamp 40–66 px, 1.03): el titular centrado de la portada; equilibrado con `text-wrap: balance`. El cierre de la portada usa la misma voz (clamp 34–58 px).
- **Headline** (780, clamp 34–54 px, 1.04): el titular de cada vista de trabajo. «Mi zona» usa su propio titular de zona (780, 44 px; 38 px en móvil).
- **Headline de sección** (760, clamp 30–46 px, 1.08): títulos de sección de la portada, con bajada de 19 px en tinta-2 (máx. 60ch).
- **Cifra** (760, 52 px, 1, tabulares): las cifras grandes de comparación (0 % frente a 69 %); 42 px en móvil. En la portada, 30 px dentro de las barras.
- **Title** (700, 20 px): subtítulos de bloque en las vistas.
- **Caption** (700, 17 px): rótulo encima de tablas y figuras. Solo se numera («Figura 1.», «Tabla 1.») cuando otro rótulo remite a él.
- **Body** (400, 17 px, 1.5; 16 px en móvil): párrafos, con 36–60ch según el bloque.
- **Label** (650, 13.5–15 px): navegación, botones, píldoras de nivel, cabeceras de tabla (600, 13 px, tinta-3).
- **Label de nivel** (700, 11.5 px, +0.01em): la palabra dentro de la celda de nivel.
- **Mono** (400, 12–12.5 px): fechas y horas dentro de la ventana y rutas de código.

### Named Rules
**The Mono Encerrado Rule.** JetBrains Mono solo vive dentro de la ventana del mapa (fecha de la barra, esquina «Norte arriba · 29 jul 2024 · 13 h», horas de la tira) y en las rutas de código en línea (`experiments/logs/p2_zonas_piloto.txt`). En la página, los números se escriben en Archivo con cifras tabulares.

**The Cifra Tabular Rule.** Toda cifra que se compara o se alinea (horas, porcentajes, días de la semana, tablas) usa `tabular-nums lining-nums`.

## Layout

Contenedor centrado de 1200 px con 28 px de margen lateral (18 px bajo 640 px). La navegación es una barra pegajosa de 68 px, translúcida en el color de la página (nav-fondo), con filete inferior y desenfoque.

- **Portada:** columna centrada; la ventana del producto arranca sobre el pliegue a ancho de contenedor, con el mapa a la izquierda (300–420 px) y la lectura a la derecha. Secciones de 112 px (80 px en móvil), alternando fondo y fondo-2. Comparaciones y pasos en tres columnas separadas por filetes verticales; «Dos pantallas» en 5:7; el problema en 7:5.
- **Mi zona:** teléfono primero; una sola columna de 540 px máximo, incluso en escritorio. Objetivos táctiles de 44 px o más (lugares de 80 px, botones de 50–52 px).
- **Parte del día:** mapa fijo a la izquierda (280–360 px, pegajoso a 92 px del borde) y la hoja de trabajo a la derecha, con 40 px de separación.
- **Mapa vivo:** ventana a la izquierda (hasta 480 px) y tablas a la derecha, con 44 px de separación.

**Responsivo.** Bajo 980 px las vistas de la navegación bajan a una segunda fila con desplazamiento horizontal, y todas las rejillas de dos columnas pasan a una (en Parte del día la hoja va antes del mapa). Bajo 640 px la tabla de distritos de Parte del día se vuelve filas apiladas que conservan nivel, horas y confianza; las celdas de la tira cambian «Sin peligro» por «Sin»; los botones de la portada ocupan todo el ancho.

## Elevation & Depth

Plano por defecto: la profundidad se marca con tono (piedra, piedra 2, superficie) y con filetes interiores de 1 px. Hay pocas sombras, suaves, de tinta cálida y de una función.

### Shadow Vocabulary
- **Ventana** (`box-shadow: 0 24px 60px -18px rgba(28,26,23,.32), 0 2px 6px rgba(28,26,23,.06)`): solo la ventana del mapa.
- **Botón principal** (`box-shadow: 0 1px 2px rgba(28,26,23,.14), 0 4px 12px -4px rgba(28,26,23,.18)`): el botón rojo de la marca, que además sube 1 px al pasar el cursor.
- **Maqueta** (`box-shadow: 0 0 0 1px #E2DCD2, 0 30px 60px -24px rgba(28,26,23,.3)` para el escritorio; `0 0 0 8px #1C2125, 0 30px 60px -20px rgba(28,26,23,.4)` para el teléfono, con su marco; `0 0 0 1px #E2DCD2, 0 12px 28px -14px rgba(28,26,23,.25)` para el mini aviso): despega las maquetas de la portada sobre la piedra. El aviso dentro de la ventana de la portada usa `0 0 0 1px #E2DCD2, 0 12px 28px -16px rgba(28,26,23,.28)` para despegarse de la ventana clara.
- **Diálogo** (`box-shadow: 0 30px 80px -20px rgba(28,26,23,.45)`): la confirmación «¿Aprobar y enviar este aviso?», sobre un velo `rgba(15,19,22,.55)`.
- **Lugar al pasar** (`box-shadow: inset 0 0 0 1px #D2CABD, 0 8px 20px -12px rgba(28,26,23,.3)`): las tarjetas de lugar de Mi zona, solo en hover.
- **Manija** (`box-shadow: 0 4px 14px rgba(0,0,0,.4)`): la manija clara de la cortina sobre el mapa.

### Named Rules
**The Una Sola Noche Rule.** Cada página tiene exactamente una ventana de mapa, y es clara: superficie, barra de piedra, filete y texto en tinta (tokens noche), con el pozo del lienzo en piedra 2 (mapa-fondo). La única zona oscura de la página es el mapa mismo (el lienzo pixelado con su verde hondo) y lo que flota sobre él: rótulos y etiquetas sobre velo, pines, línea y manija en sobre-mapa. Ningún panel, banda ni maqueta usa el velo ni los tokens sobre-mapa fuera del lienzo. Dentro de la ventana no hay tarjetas: solo el lienzo, controles segmentados, etiquetas de zona, leyenda y una zona de lectura plana separada por un filete. La excepción es la ventana de la portada, que muestra la maqueta clara del aviso del agricultor.

**The Sin Brillo Rule.** No hay sombras de resplandor ni sombras duras desplazadas; una sombra existe para despegar la ventana, el botón principal, una maqueta o un diálogo.

## Shapes

Geometría suave y consistente: pastillas completas (999 px) para todo lo que se pulsa o marca nivel (botones, píldoras, selector, control segmentado de horas, interruptor Gratis | NW-1); 14 px para la ventana, los paneles y los resúmenes; 10 px para elementos medianos; 7 px para la celda de nivel; 8 px para el lienzo del mapa; 6 px para etiquetas de procedencia y código. Las superficies emocionales de Mi zona son más redondas (lugares 16 px, veredicto 20 px). El cuadro de marca de nivel es un cuadrado de 9–10 px con 2–3 px de radio; los pines del mapa son círculos claros de 12 px. Los mapas se pintan con píxeles nítidos (`image-rendering: pixelated`): la celda de 3 km se ve como celda.

## Components

### Buttons
Pastillas firmes y directas.
- **Shape:** pastilla completa (999 px), 46 px de alto (40 px en la navegación, 50–52 px en Mi zona).
- **Primary:** rojo de la marca con texto blanco; 650, 16 px, padding 0 20 px, ícono de trazo a la izquierda; sombra de botón principal.
- **Hover / Focus:** accion-hover y subida de 1 px; foco con anillo rojo de la marca de 3 px a 3 px de distancia.
- **Secondary:** superficie con filete interior linea-2 y texto en tinta; hover en fondo-2.
- **Pressed / expanded:** relleno de tinta con texto sobre-tinta. Dentro de la ventana, el segmento activo es noche-texto con texto noche.
- **Enlace de acción:** texto accion-hondo, 650, 44 px de alto mínimo, flecha que avanza 3 px al pasar.

### Chips (niveles)
- **Píldora de nivel:** fondo tinte del nivel, texto del nivel, cuadro de color y palabra («Rojo», «Ámbar», «Verde»), 650, 13.5 px. Para la municipalidad va con la confianza: tres barras de 6 × 14 px, llenas en tinta.
- **Celda de nivel:** 28 px de alto y 46 px mínimo de ancho, palabra corta («Sin», «Ámbar», «Rojo»). «Sin» lleva tinte salvia con filete verde-borde; «Ámbar» (sobre-ambar) y «Rojo» (sobre-rojo) van rellenos. La hora activa se marca con un anillo de tinta de 2 px; en la tira de la portada, con un anillo noche-texto.

### Cards / Containers
- **Paneles de la página:** fondo-2 con filete interior linea, radio 14 px, padding 20–24 px (redacción del mensaje, estado vacío).
- **Veredicto de Mi zona:** tinte coral o salvia, radio 20 px, palabra en mayúsculas con ícono de fuego o de visto bueno, franja horaria a 58 px (48 px en móvil) en tinta.
- **Fichas de hora y de semana:** tintes del nivel con la palabra del nivel bajo la hora o el día; el día actual con anillo de tinta.

### Inputs / Fields
- **Selector de día:** pastilla de superficie de 46 px con filete linea-2 y flecha dibujada; hover fondo-2.
- **Búsqueda de zona:** caja de superficie de 56 px, radio 14 px, ícono de lupa; al enfocar, filete interior rojo de la marca de 2 px.
- **Texto del mensaje:** área de superficie de radio 12 px con filete linea-2, 17 px; foco con filete rojo de la marca de 2 px. Los controles nativos usan el rojo de la marca como color de acento (las casillas de canales, en tinta).

### Navigation
Barra pegajosa translúcida (nav-fondo: piedra al 94 %) con filete inferior: símbolo y nombre «Nina Willay» con etiqueta «NW-1», las cuatro vistas (Ficha, Mi zona, Parte del día, Mapa vivo) en 15 px, 550, tinta-2, y a la derecha la acción en rojo de la marca «Ver mi zona» (no aparece en Mi zona). La vista activa pasa a tinta con un subrayado rojo de la marca de 2 px; hover en fondo-2. Bajo 980 px las vistas bajan a una segunda fila desplazable.

### La ventana del mapa (signature)
La pieza que define el mundo. La ventana es clara: fondo noche (superficie), barra noche-2 (piedra), borde y separadores en filete, texto en tinta. Radio 14 px, sombra de ventana. En la portada, la barra lleva el símbolo de la marca (`marca/simbolo.svg`, 24 × 15 px) junto al título «Mapa vivo» y la fecha en mono. En las vistas, arriba, una esquina en mono (norte, fecha, hora). Dentro: el lienzo pixelado de 70 × 35 celdas en sin peligro del mapa, ocre y coral sobre el pozo mapa-fondo, lo único oscuro de la página; controles segmentados en pastilla sobre mapa-fondo (horas con íconos de mañana, tarde y noche; interruptor Gratis | NW-1) con un cursor en tinta que se desliza (0.45 s, curva de salida); la **cortina** que compara el pronóstico gratis y NW-1 con una línea sobre-mapa de 2 px y manija, y rótulos sobre velo «Gratis · 27 km» / «NW-1 · 3 km» en las esquinas. Los pines son círculos sobre-mapa con anillo oscuro. Las etiquetas de zona miden 44 px de alto, se colocan junto al pin con una guía y nunca lo tapan; van sobre velo con texto sobre-mapa, o se rellenan del color del nivel y repiten su palabra; abiertas, llevan contorno rojo de la marca. Debajo, la lectura plana separada por un filete y la leyenda con palabra y explicación. En la portada, al cargar, la cortina barre de gratis a NW-1; con movimiento reducido se muestra NW-1 quieto y el interruptor sigue funcionando.

### Procedencia
Cada vista abre con una línea de procedencia bajo el titular: etiqueta «Prototipo» con borde de tinta, «NW-1» en fondo-2, «Datos de validación de julio y agosto de 2024» y «No afiliado a ninguna institución». Las fuentes de las cifras van en 13.5 px tinta-3 con la ruta del archivo en código.

## Do's and Don'ts

### Do:
- **Do** usar el rojo de la marca (#C9102E) solo en botones de acción, enlaces de acción (accion-hondo), el subrayado de la vista activa, el foco y la selección; y el coral (#C04F47) solo para el nivel de peligro, con su palabra.
- **Do** usar la versión clara de la paleta en todas las páginas, también en la ventana del mapa; lo oscuro (velo, tokens sobre-mapa) solo sobre el lienzo.
- **Do** acompañar cada color de nivel con su palabra: «Sin / Ámbar / Rojo», «Tarde peligrosa / Sin peligro», o la palabra junto al cuadro en leyendas y etiquetas.
- **Do** poner exactamente una ventana de mapa por página.
- **Do** escribir los números de la página en Archivo con cifras tabulares, y reservar JetBrains Mono para fechas y horas dentro de la ventana y para rutas de código.
- **Do** dibujar el pronóstico gratis en gris y tinta, y las cifras medidas de NW-1 en coral texto.
- **Do** mostrar la procedencia en cada vista y citar la ruta del archivo junto a cada cifra (`prototipo/datos/semaforo.js`, `experiments/logs/p2_zonas_piloto.txt`).
- **Do** hablar de riesgo y ofrecer una alternativa («Termina tu quema antes de las 10 a. m.»).
- **Do** mantener objetivos táctiles de 44 px o más y, bajo 640 px, apilar las tablas sin perder el nivel ni la confianza.

### Don't:
- **Don't** usar lenguaje de permiso («puedes quemar») en ningún texto.
- **Don't** usar coral, ocre o salvia para decorar, para acciones o para titulares que no hablen de peligro.
- **Don't** poner tarjetas dentro de la ventana del mapa ni abrir una segunda ventana de mapa en la misma página.
- **Don't** usar letra monoespaciada en la página fuera del código en línea.
- **Don't** poner antetítulos (eyebrows o kickers) sobre los titulares.
- **Don't** usar franjas laterales de color como acento de tarjetas o avisos.
- **Don't** usar sombras de resplandor ni sombras duras desplazadas.
- **Don't** numerar rótulos («Tabla N.», «Figura N.») salvo que otro rótulo remita a ellos, como en Parte del día: Figura 1 → Tabla 1.
- **Don't** inventar cifras: toda pantalla muestra salidas reales de validación de 2024 con su origen.
