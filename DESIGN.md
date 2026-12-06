---
name: Nina Willay
description: Aviso del fuego para Carhuaz y Yungay, documentado como la hoja técnica de un componente (NW-1).
colors:
  papel: "#FFFFFF"
  gris: "#F3F4F1"
  gris-2: "#E6E7E3"
  rejilla: "#EDEDEA"
  tinta: "#111111"
  tinta-2: "#555753"
  rojo: "#C9102E"
  rojo-hondo: "#9E0C24"
  rojo-tinte: "#FBE7EA"
  ambar: "#8A5A00"
  ambar-relleno: "#F0B429"
  verde: "#1F6B3A"
typography:
  titular:
    fontFamily: "Archivo Narrow, Archivo, sans-serif"
    fontSize: "76px"
    fontWeight: 700
    lineHeight: 0.95
  pieza:
    fontFamily: "Archivo Narrow, Archivo, sans-serif"
    fontSize: "56px"
    fontWeight: 700
    lineHeight: 1
  ventana:
    fontFamily: "Archivo Narrow, Archivo, sans-serif"
    fontSize: "64px"
    fontWeight: 700
    lineHeight: 1
  zona:
    fontFamily: "Archivo Narrow, Archivo, sans-serif"
    fontSize: "44px"
    fontWeight: 700
    lineHeight: 1
  veredicto:
    fontFamily: "Archivo Narrow, Archivo, sans-serif"
    fontSize: "30px"
    fontWeight: 700
    lineHeight: 1
  seccion:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 600
    lineHeight: 1.3
  cuerpo:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.45
  pie:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  nota:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
  codigo:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1.3
rounded:
  ninguno: "0px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "32px"
  s7: "48px"
  s8: "64px"
components:
  boton:
    backgroundColor: "{colors.papel}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.ninguno}"
    height: "52px"
  boton-hover:
    backgroundColor: "{colors.gris}"
  boton-principal:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.papel}"
    rounded: "{rounded.ninguno}"
    height: "52px"
  boton-irreversible:
    backgroundColor: "{colors.rojo}"
    textColor: "{colors.papel}"
    rounded: "{rounded.ninguno}"
    height: "52px"
  banda:
    backgroundColor: "{colors.rojo}"
    textColor: "{colors.papel}"
    height: "56px"
  tira:
    backgroundColor: "{colors.gris}"
    textColor: "{colors.tinta}"
    height: "48px"
  selector:
    backgroundColor: "{colors.papel}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.ninguno}"
    height: "52px"
---

# Design System: Nina Willay

> **Estado al 6-dic-2026:** el usuario eligió `output/diseno/v2/exploracion-ihc.html` como diseño institucional y pidió conservar su mapa refinado. La vista del usuario final está pendiente. Este documento conserva el sistema visual anterior de Sophia como referencia histórica; los criterios vigentes están en `output/diseno/v2/ESTADO_DISENO.md`.

## Overview
Nina Willay se documenta como la **hoja técnica de un componente electrónico**: un número de pieza (NW-1), un esquema de lo que entra y lo que sale, y figuras y tablas numeradas que prueban cada afirmación. Rechaza el apilado de tarjetas amables de las apps del clima. La referencia elegida por el equipo (6-dic) es la tirada 2 de «Stratum» en la galería de Impeccable (`.impeccable/reference/hoja-tecnica.png`); de ella se toma el lenguaje, no el contenido.

Escena física: un agricultor bajo el sol fuerte de la sierra, en un celular compartido; una oficina municipal con una laptop; un jurado frente a un proyector. Por eso el fondo es blanco, la tinta casi negra y el único color fuerte es el rojo del peligro.

## Colors
### Primary
- **Rojo señal** `#C9102E`: la franja superior, el peligro, los números de figura y tabla, y la acción irreversible. La franja hace que el rojo sea la marca del producto **y** el color del riesgo: no se usa como adorno dentro del contenido.
### Neutral
- **Papel** `#FFFFFF`; **gris de documento** `#F3F4F1` para la tira de vistas y las cabeceras de tabla; **rejilla** `#EDEDEA` para el papel cuadriculado de las figuras.
- **Tinta** `#111111` para el texto y las reglas; **tinta secundaria** `#555753` para notas y pies.
### Estado
- Rojo (relleno) y ámbar `#F0B429` (relleno, con texto `#8A5A00`) para los niveles de peligro; verde `#1F6B3A` para «sin peligro». En los mapas, el verde es papel blanco: el riesgo se imprime, la calma es papel.
### Named Rules
- **Color con palabra y marca.** Un estado nunca va solo en color: lleva su palabra (Rojo, Ámbar, Verde, TARDE PELIGROSA) y su marca (● llena = peligro, ○ hueca = sin peligro; cuadro lleno o hueco en las tablas).

## Typography
- **Archivo Narrow 700** para titulares, número de pieza, horas del aviso y nombres de zona: la letra condensada de los títulos de hoja técnica.
- **Archivo** 400/600 para todo lo que se lee; el texto base es de 18 px.
- **JetBrains Mono** 400/600 para códigos, unidades, horas de la franja, cabeceras de tabla y rótulos de figura.
### Hierarchy
Titular 76 px (clamp desde 44) → pieza 56 → ventana de horas 64 → zona 44 → veredicto 30 → sección 22 → cuerpo 18 → pie 15 → nota 14 → código 12 en mayúsculas espaciadas. El rango se marca por escala y peso; el rojo solo marca peligro o el número de una figura/tabla.

## Layout
Cabecera común a todas las vistas (`NW.cabecera()` en `prototipo/comun.js`): franja roja de 56 px con la marca y la navegación → ficha del documento (etiqueta PROTOTIPO, número de pieza, origen de los datos, «no afiliado») con **NW-1** grande a la derecha → tira gris de vistas con ícono rojo. Contenido en 1160 px máximo. La portada es 5/6 columnas (texto | Figura 1); «Parte del día» es figura (mapa) + hoja (tablas, mensaje, historial); «Mi zona» es una columna de 520 px. Bajo 900 px todo pasa a una columna y la hoja va primero. Ritmo 4/8/12/16/24/32/48/64.

## Elevation & Depth
Sin sombras. La profundidad la dan las reglas: 1 px fina, 2 px para cajas principales y la regla superior de cada tabla.

## Shapes
Esquinas rectas en todo (0 px).

## Components
### Figura
Caja con regla de 1 px sobre papel cuadriculado de 16 px, rótulos de esquina en mono (ENTRADAS / SALIDAS, NORTE ↑ / hora) y un pie «**Figura N.** texto» con el número en rojo. Cada vista tiene una figura y al menos una tabla.
### Esquema (gesto propio)
En la portada: entradas a la izquierda (GFS, ventana t−2…t+2, DEM, hora), la caja NW-1 con sus etapas (clima 3 km → índice FFWI → nivel, en rojo) y salidas a la derecha; un bus rojo reparte a las zonas piloto (Huaraz con borde punteado: referencia).
### Tabla numerada
«**Tabla N.** título», regla superior de 2 px, cabecera gris en mono y mayúsculas, filas con regla de 1 px; las cifras del modelo en rojo.
### Veredicto (Mi zona)
Caja de 2 px con una franja lateral de 16 px (roja o verde), la palabra con ícono, la ventana de horas en 64 px y una frase corta. Debajo, la franja de 5 lecturas (7, 10, 13, 16, 19 h) con ● / ○ y tinte rosado en las de peligro.
### Buttons
Rectángulos de 52 px con regla de 2 px, ícono SVG de trazo 2.2 px + palabra. Principal en tinta; irreversible («Aprobar y enviar») en rojo, separado por una regla y con confirmación.
### Marca (símbolo y logotipo)
El símbolo es un **medidor de peligro** de 2 segmentos, como el letrero de peligro de incendio de parques y carreteras: segmento izquierdo hueco = sin peligro, derecho lleno = tarde peligrosa, y una aguja que apunta al peligro. Repite los 2 niveles del agricultor. Se dibuja en un solo color (`currentColor`): rojo sobre blanco, blanco sobre la franja roja, negro para fotocopias. Archivos en `prototipo/marca/` (`simbolo.svg`, `simbolo-blanco.svg`, `simbolo-negro.svg`, `icono-app.svg`, que también es el favicon). Logotipo: «NINA WILLAY» en Archivo Narrow 700 en mayúsculas + la línea en mono «aviso de quema · Carhuaz · Yungay» (cambia según la zona; se oculta bajo 520 px). Arquitectura: **SynergIA** (fabricante, al pie) → **Nina Willay** (marca pública) → **NW-1** (código del modelo, solo en la ficha técnica). El chip queda como ícono de la ficha NW-1, nunca como logo.
### Sello
«APROBADO · ENVÍO SIMULADO» en mono, regla roja de 3 px, girado −2°.

## Do's and Don'ts
### Do:
- Decir siempre de dónde vienen los datos: la ficha del documento lo repite en cada vista.
- Usar lenguaje de riesgo con una acción («hazlo temprano»), nunca «puedes quemar».
- Numerar figuras y tablas y citar la ruta del log en el pie.
- Mantener los objetivos táctiles ≥ 48 px y el texto base ≥ 16 px.
### Don't:
- No usar el rojo como adorno dentro del contenido.
- No usar sombras, degradados ni esquinas redondeadas.
- No usar emoji como íconos: son SVG dibujados en `prototipo/comun.js`.
- No poner una etiqueta pequeña en mayúsculas encima de los titulares.
