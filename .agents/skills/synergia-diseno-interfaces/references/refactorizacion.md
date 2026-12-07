# Refactorizar el diseño elegido

Aplicar solo cuando el usuario solicite modificar código. Las maquetas comparativas no constituyen esa solicitud.

Recupera la alternativa y los requisitos elegidos, inspecciona el código afectado y el contrato de datos. Si falta una elección que cambie sustancialmente el resultado, solicita esa decisión mientras avanzas con el inventario independiente.

Antes de editar, registra comportamientos que deben sobrevivir: zona/fecha, unidades, cálculo del indicador, manejo de datos ausentes, texto del aviso, revisión humana, estados del canal, fuente, accesibilidad y adaptación. Distingue refactorización interna de un cambio de producto; cambiar umbrales, modelo, agregación espacial o política de envío requiere un encargo que lo incluya.

Implementa de manera incremental. Separa adaptación de datos, reglas de producto, estado de interacción y presentación cuando reduzca acoplamiento real. No rehagas toda la arquitectura ni introduzcas un framework solo para acomodar el diseño.

Verifica los recorridos que el cambio afecta con entradas representativas, incluidos valores ausentes, fechas, teclado, pantalla estrecha y preservación del borrador. Si cambia la lógica, compara salidas con la referencia antes/después. No ejecutes entrenamientos ni cambies pesos para hacer pasar una revisión visual.

Entrega qué cambió, requisitos conservados, verificaciones y límites. El cierre de una refactorización visual no prueba calibración, inferencia operativa o entrega de mensajes. Publicar, desplegar o hacer push depende de la autorización vigente del usuario.
