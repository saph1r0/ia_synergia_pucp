# Qasa | Propuesta de producto para el hackathon

## Resumen ejecutivo

La propuesta elegida es Qasa, un servicio de pronóstico local para escuelas rurales de Áncash. La tarde anterior a una mañana fría, la directora necesita decidir si mantiene el horario de ingreso y avisar a las familias antes de que los estudiantes salgan de casa. La UGEL puede usar la misma información para priorizar a qué escuelas llamar.

Qasa propone transformar el pronóstico regional GFS de unos 27 km en estimaciones de unos 3 km mediante el modelo del hackathon. La directora consultaría la temperatura estimada alrededor de su escuela a las 6, 7 y 8 de la mañana, revisaría la incertidumbre disponible y decidiría el horario según el protocolo local. Podría copiar el mensaje en español y compartirlo por WhatsApp. Al día siguiente registraría si observó escarcha y qué horario aplicó.

La demostración comparará dos escuelas reales que compartan una celda del pronóstico regional y seguirá una decisión hasta el mensaje para las familias. En un piloto mediremos cuántas familias reciben el aviso antes de salir y si la información ayuda a la directora a decidir. El aviso preventivo de incendios queda como ampliación opcional una vez que funcione el flujo escolar.

## Estado y siguiente hito

El prototipo permite consultar 26 escuelas con datos históricos WRF, revisar el panorama de la UGEL, copiar mensajes y registrar observaciones. El siguiente hito es verificar el paquete ejecutable del modelo #17, que tiene el mayor puntaje público confirmado por el equipo (0.51503), y conectarlo al pronóstico GFS. Quedan pendientes la calibración de la incertidumbre y la validación del flujo de decisión con una directora y su protocolo local.
