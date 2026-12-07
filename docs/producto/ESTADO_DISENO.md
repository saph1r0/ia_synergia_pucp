# Diseño elegido · Exploración IHC

> **Actualización del 7 de diciembre de 2026 (unión con `feat/angelo-prototipo`).** Para el pitch, el front es `prototipo/` (Ficha, Mi zona, Parte del día y Mapa vivo) sobre el backend de esta rama (`app/`, sin cambios de lógica: solo `api.py` apunta a `prototipo/` y `nucleo.py` desactiva TF32). Motivo: `prototipo/` ya lee la inferencia real (`/api/aviso`), tiene la vista del agricultor construida y cumple 32 de 33 casos de `acceptance.md` §7 (falta E1, que requiere personas). Esta maqueta no se borra: la API la sirve en `http://127.0.0.1:8000/diseno/exploracion-ihc.html` como vista institucional alternativa. Lo que sigue abajo es la decisión del 6-dic, sin cambios.

**Decisión del usuario, 6 de diciembre de 2026:** conservar `exploracion-ihc.html` y su mapa refinado; eliminar las demás propuestas generadas.

## Abrir

Abrir `exploracion-ihc.html` por doble clic y conservar `assets/` junto al archivo. No requiere servidor, instalación ni llamadas a servicios. El código original en `app/` y el prototipo histórico de Sophia en `prototipo/` permanecen como antecedentes.

## Estado

| Parte | Estado |
|---|---|
| Vista institucional | Elegida como base; sigue siendo una simulación |
| Mapa refinado | Conservado: relieve, provincias, zonas, leyenda, zoom y comparación GFS/t3c |
| Selección y revisión | Fecha, zona, lecturas, borrador editable, aprobación y guardados locales |
| Vista del usuario final | **Pendiente de diseñar y validar**; acceso «Mi zona» desactivado |
| Inferencia real | Pendiente; la maqueta consulta resultados históricos de t3c |
| Calibración y distribución | Pendientes; no se programan ni envían mensajes |

Consulta guiada fue descartada. La próxima etapa de interfaz es definir la experiencia del agricultor/ganadero con las tareas del plan y el mapa aprobado, sin dar por aceptado ningún diseño rural anterior.

## Criterios

Fuentes: `docs/producto/plan.md`, `docs/producto/abordaje-problema-friccion-venta.md`, `docs/producto/PRODUCT.md` y los datos/prototipo de Sophia en `918439a`. Se aplicaron la guía aportada, `synergia-diseno-interfaces`, `frontend-design` y el flujo local de Sites.

Del proyecto IHC de análisis de artículos se adaptan selección a la izquierda, espacio central de exploración, inspector contextual, zoom visible, consultas guardadas y detalle progresivo. No se trasladan sus usuarios, docs/referencias/papers ficticios ni una IA simulada como servicio real.

El operador explora las condiciones de una zona antes de preparar un aviso. Resultado meteorológico, indicador y revisión humana permanecen separados. Etiquetas y formas acompañan el color; hay controles manuales, foco visible, parámetros conservados y revisión antes de confirmar.

## Datos y atribución

Los mapas de `prototipo/datos/semaforo.json` corresponden al miembro t3c, umbrales experimentales y las 13 h de Perú. Las lecturas locales de 7/10/13/16/19 h se distinguen de la hora fija del mapa. La comparación mantiene día, hora, encuadre y leyenda.

`assets/relieve.png` y las curvas derivadas conservan la visualización del DEM. No se incluye su matriz oficial original ni datos de entrenamiento. El suavizado no aumenta la resolución física de 3 km.

Cartografía provincial: IGN/OCHA ROLAC, vía geoBoundaries gbOpen PER ADM2, CC BY 3.0 IGO. No son límites distritales; las zonas piloto usan coordenadas aproximadas. Atribuciones y licencias de cartografía, D3 y fuentes: `assets/fuentes.json` y `assets/licencias/`.

Las métricas de junio frente a WRF son evaluación histórica frente a una simulación; no probabilidades de incendio ni confianza de un aviso individual. Julio/agosto no tiene WRF para medir acierto. Una aprobación local no acredita envío o recepción.

## Verificación para el commit

Revisar recursos locales, mapa/relieve, fecha/zona, comparación, zoom, borrador, guardados y evidencia. Comprobar que la vista de usuario queda marcada pendiente. Esta revisión técnica no sustituye validación de uso con personas.
