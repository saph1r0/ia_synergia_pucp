# Mapas y referencia de interacción de IHC

El usuario rechazó las propuestas iniciales porque omitían el mapa. Para la propuesta territorial vigente, exige mapa geográfico visible al abrir, zonas seleccionables, leyenda textual, fuente/fecha/hora y comparación GFS/modelo. No basta una tabla con nombres de zonas o un mapa prometido para después. La implementación sigue siendo una maqueta local salvo nuevo encargo.

La referencia solicitada es el proyecto de análisis de artículos localizado en `C:/Users/jalfa/OneDrive/Documentos/...Uni/.Interacción humano computador/newtesis-ia-exploracion/tesis-ia-exploracion`. Leer solo lo necesario de `index.html`, `css/styles.css`, `README.md` y las capturas de `docs/mejoras-aplicadas/`. Se usan como referencia visual/de interacción; no se editan ni se trasladan personas o cifras académicas a SynergIA.

Patrones que sí se adaptan: categorías/selección a la izquierda, espacio de exploración central, inspector contextual a la derecha, controles de zoom visibles, guardados recuperables, detalles progresivos y acciones sobre la selección. En Nina Willay se convierten en zonas/capas, mapa, condiciones/aviso y consultas guardadas. El inspector no debe fingir un servicio de IA real. Una consulta rural requiere una presentación más sencilla que el espacio institucional, especialmente en móvil.

Los datos de Sophia contienen mapas solo a las 13 h locales. Las series por zona contienen lecturas separadas. Mantener ambas horas explícitas y no inventar campos espaciales para otras horas. Cambiar entre GFS y modelo debe conservar encuadre, fecha, variable y leyenda.

Usar cartografía publicada y coordenadas de fuente conocida. El DEM oficial puede aportar relieve; interpolarlo para dibujar no mejora su resolución. Los límites provinciales de geoBoundaries no son distritales. Las cajas de aproximadamente 13 km del script del equipo son zonas experimentales, no límites oficiales. No dibujar contornos administrativos inventados ni presentar una celda como parcela observada.

Comprobar que el mapa renderiza, el norte y el orden de filas son correctos, las etiquetas se mantienen legibles en móvil y los controles tienen alternativa de teclado/manual. Registrar autoría/licencia de cartografía y librerías y conservar una alternativa textual para los datos seleccionados.
