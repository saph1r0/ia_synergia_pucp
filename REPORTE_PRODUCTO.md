# Reporte del producto · SynergIA · Qasa (nombre provisional)

> **Borrador de trabajo, 3 de diciembre de 2026.** No es una entrega final: falta
> conectar el modelo ejecutable, calibrar decisiones y validar con usuarios.

**Integrantes:** pendientes de confirmar nombres completos del equipo.
**Producto:** prototipo local; instrucciones en `app/README.md`.
**Video pitch:** pendiente de grabación y enlace público.

---

## 1. ¿Qué modelo o arquitectura usaron?

La base prevista es la submission con mayor score público confirmado en el registro
del equipo: #17 (0.51503). Combina seis miembros U-Net y tres FNO con mezcla por
variable; aprende correcciones sobre GFS o ridge y usa relieve y contexto temporal.
La referencia de aprendizaje y evaluación es WRF, no observaciones en escuelas.
El #18 figura preparado sin envío confirmado; se actualizará la selección si el
equipo aporta evidencia de un modelo superior y su receta completa.

El prototipo actual consulta mapas históricos WRF oficiales para verificar el flujo
escolar. Aún no ejecuta el #17. La integración exigirá reproducir su CSV antes de
presentarlo como núcleo operativo del producto.

| | |
|---|---|
| Arquitectura prevista | Ensamble de U-Net y FNO; 75 checkpoints según receta #17 |
| Parámetros / tamaño de los pesos | Por verificar sobre el paquete entregado |
| Score en el leaderboard público | 0.51503, registrado para #17; no consulta en vivo |
| Score en tu validación local | 0.5048 reproducido con las predicciones fuera de muestra guardadas |
| Tiempo de inferencia (24 horas de pronóstico) y hardware | Pendiente de medir con GFS y los checkpoints del ensamble |

## 2. ¿Para quién es y qué problema le resuelve?

El usuario principal propuesto es el director de una escuela rural altoandina; la
UGEL dispone de una vista conjunta. La decisión que buscamos apoyar es si mantener
o retrasar el ingreso ante frío matinal, dentro del rango que autorice la directiva
aplicable. Falta verificar esa directiva en Áncash y contrastar el flujo con un director.

## 3. ¿Cuál es la propuesta de valor del producto?

Convertir mapas horarios en una consulta entendible por escuela, con condiciones
de 06 a 08 h y un mensaje listo para compartir. El prototipo permite explorar 26
escuelas de Huaraz, Recuay y Carhuaz en 122 mañanas históricas completas.
Los minutos de clase recuperados y la exposición al frío evitada son métricas
propuestas, todavía no medidas; no se atribuyen beneficios demostrados.

## 4. ¿Por qué tu producto es diferente a algo usual?

El enfoque es una decisión escolar concreta, con consulta por local y entorno,
vista UGEL y mensaje que conserva fecha y procedencia. Las ubicaciones provienen
del padrón oficial MINEDU del 25-11-2026; se seleccionaron servicios públicos,
rurales y activos dentro del dominio. El esquema espacial muestra ubicaciones,
sin representar caminos ni ofrecer detalle inferior a la grilla.
La adopción y la disposición institucional a pagar son hipótesis pendientes.

## 5. ¿Cómo usa el producto la salida de tu modelo?

Flujo objetivo: GFS actual de Open-Meteo con caché → modelo final de Kaggle con
idéntico preprocesamiento y pesos → mapas RH/T/U/V de 3 km → consulta de escuela y
entorno → decisión calibrada → mensaje en español y tablero UGEL.

Implementado hoy: selección de escuela/fecha sobre WRF histórico, condiciones por
hora, gráfico, resumen de escuelas, copia del mensaje, descarga JSON, vista
imprimible y observaciones voluntarias locales. Estas observaciones no se emplean
para entrenar. Las decisiones, la confianza calibrada y el pronóstico actual
siguen pendientes; los datos históricos se identifican visiblemente como tales.

## 6. Limitaciones y próximos pasos

El modelo emula WRF, tiene un dominio fijo y no aporta lluvia, nubosidad ni
observaciones en el aula. La altura real de las escuelas no está en el padrón
descargado: se mantiene nula y no se aplica corrección de altura. Falta verificar
coordenadas y ruta con la comunidad. El viento y la operación fuera de la estación
de entrenamiento requieren evaluación específica.

Próximos pasos: integrar y verificar el modelo ejecutable, probar GFS actual,
obtener predicciones fuera de muestra horarias para calibrar 06/07/08 h, medir
eficacia frente a un horario fijo y validar con usuarios. Quechua requiere revisión
de un hablante. El módulo de quemas solo se considerará si el núcleo escolar está
listo; no se presenta como una función implementada ni como autorización de quema.
