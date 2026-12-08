# Principios aplicables y fuentes

Guía aportada: `C:/Users/jalfa/Downloads/Guía de Reglas de Diseño de Interfaces (1).pdf`, 19 páginas, revisada íntegramente. Las páginas 1–6 analizan tesistas y tareas académicas: se reutiliza el método, no esas personas ni funciones. Las páginas 7–14 desarrollan ocho grupos de reglas; 15–19 muestran ejemplos de otra aplicación. No son encargos para SynergIA.

Versión en el repositorio (8-dic-2026): `docs/producto/reglas-diseno/`, nueve fichas con los mismos grupos de reglas y la revisión del front en React. Usarla cuando el PDF no esté disponible.

## Traducción de la guía a decisiones

| Grupo y páginas | Aplicación funcional | Matiz necesario |
|---|---|---|
| Consistencia y marcos mentales, 7 | Posición y significado estables de volver, consultar, revisar y confirmar | Respetar convenciones conocidas; no copiar un asistente si no hay pasos dependientes |
| Gestalt, 7–9 | Agrupar zona/fecha; acercar etiquetas, lecturas y unidades; alinear comparaciones | Proximidad y semejanza antes que cajas repetidas; simetría no sustituye jerarquía |
| Jerarquía y segmentación, 9–10 | Decisión y procedencia visibles; detalles del indicador bajo demanda | Mantener los identificadores íntegros aunque se formateen; elegir controles según el dato |
| Tipografía y lectura, 10–11 | Texto breve en español, párrafos a la izquierda, fondos tranquilos | Recortar texto no justifica quitar límites relevantes o instrucciones de recuperación |
| Color, 11–12 | Nivel con palabra e icono; leyenda legible; significado estable | Colores primarios saturados no son obligatorios; comprobar contraste real y deficiencias de visión |
| Alertas y atención, 12–13 | Error cerca de su origen, aviso persistente si afecta la decisión | Evitar vibraciones y modales rutinarios; movimiento reducido y anuncios accesibles |
| Memoria y navegación, 13 | Conservar zona/fecha; revelar detalle progresivamente; acción dominante reconocible | «4 ± 1» es una heurística, no un límite de opciones ni una norma; no ocultar distritos para cumplirla |
| Ejecutar y evaluar, 13–14 | Diferenciar borrador/aprobado/enviado/fallido; confirmar el resultado | Un botón pulsado no prueba envío ni recepción; mostrar progreso solo si hay un proceso real |

Cierre, continuidad y movimiento común son recursos condicionales: úsalos cuando ayuden a reconocer colecciones, escalas o selección agrupada. No añadas animación decorativa para demostrar que se cubrió la guía. Los breadcrumbs ayudan cuando existe una jerarquía real; no son obligatorios por contar pantallas.

## Complementos contrastados en fuentes primarias (6-dic-2026)

- [WCAG 2.2, W3C](https://www.w3.org/TR/WCAG22/): objetivo AA. Contraste textual 4.5:1; texto grande 3:1 según definición del estándar; información no textual relevante 3:1. Teclado, foco visible y no tapado, encabezados, etiquetas, errores identificables y cambios de estado accesibles. No depender solo de color, hover o arrastrar. Permitir ampliación de texto y no bloquear orientación. Esto es una selección de criterios: no certifica conformidad completa.
- [Tamaño de objetivo, W3C](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html): AA exige 24 × 24 píxeles CSS o condiciones de espaciado/excepciones previstas. En este contexto rural, preferir objetivos táctiles de 48 px como criterio del producto, no atribuirlo al mínimo AA.
- [Reflow, W3C](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html): contenido usable a 320 px CSS de ancho, sin pérdida ni desplazamiento en dos ejes, con excepciones para contenido esencialmente bidimensional. Una tabla o mapa no justifica que toda la página desborde; ofrecer alternativas de lectura.
- [Heurísticas de Nielsen, NN/g](https://www.nngroup.com/articles/ten-usability-heuristics/): estado visible, lenguaje del dominio, control del usuario, consistencia, prevención y recuperación, reconocimiento, eficiencia y ayuda contextual. Son criterios de evaluación y no garantías automáticas. En SynergIA: conservar parámetros, permitir corregir un borrador y explicar errores con acciones concretas.
- [Revisar respuestas, GOV.UK](https://design-system.service.gov.uk/patterns/check-answers/): permitir verificar y corregir información antes de confirmar. Para avisos: zona, fecha válida, canal, texto y carácter simulado deben poder revisarse juntos.
- [Mensajes de error, GOV.UK](https://design-system.service.gov.uk/components/error-message/): explicar el problema y cómo recuperarse; asociarlo al campo. Para fallos generales, conservar el borrador y permitir reintentar sin duplicar el aviso.
- [Interacción humano–IA, Microsoft HAX](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/): aclarar capacidad y límites, presentar información relevante y permitir corrección/control cuando el sistema falla. Para SynergIA: separar resultado del modelo, regla de indicador, mensaje redactado y aprobación humana. Un LLM puede explicar o proponer texto; no alterar cifras o niveles.
- [Pruebas moderadas, GOV.UK](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing): observar tareas con participantes representativos, sin conducirlos hacia la respuesta. Evaluar comprensión, errores y recuperación con datos de prueba. Validar también con tecnologías de asistencia y sin conexión; no confundir gusto visual con éxito de la tarea.
- [Web Vitals, Google](https://web.dev/articles/vitals): para una implementación futura, medir carga, interacción y estabilidad. Objetivos recomendados: LCP ≤ 2.5 s, INP ≤ 200 ms y CLS ≤ 0.1 en percentil 75. No son mediciones de las maquetas ni sustituyen ensayos en dispositivos y redes rurales.

Recomendaciones contextuales del equipo de diseño: español como contenido inicial, nombres y horas locales explícitas, texto base de 16 px o más para usuarios rurales, tipografía legible, detalle técnico progresivo, render útil sin mapa remoto y estado de caché visible. Deben validarse con usuarios; no fijar una paleta, familia tipográfica o framework antes de elegir una propuesta.
