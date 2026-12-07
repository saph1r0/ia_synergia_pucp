# Abordaje del problema · usuarios · interfaces sin fricción · cómo se vende
**Producto:** «Nina Willay» (*aviso del fuego*, en quechua [POR VERIFICAR con hablantes]) · **Zona piloto:** provincia de **Carhuaz** (distrito de Marcará) + **Yungay** · **Fecha:** 5-dic-2026 · **Rama:** `feat/soph123`

> Documento base del pitch y del `docs/producto/plan.md`. Concreta lo que estaba general en `docs/producto/usuarios-incendios-beneficio.md`, `docs/producto/propuestas-producto-interfaz-incendios.md` e `docs/producto/interfaz-virtual-telefono-laptop.md`.
> **Convención:** las personas tienen nombres **ficticios** (arquetipos, no entrevistas). [SUPUESTO] = hipótesis del equipo · [POR VERIFICAR] = dato sin confirmar en la fuente primaria. Cada cifra lleva su ruta o su fuente.

**Términos usados (en una frase cada uno):**
- **GFS:** el pronóstico global gratuito de EE. UU. Da una cifra por cuadro de 27 km; es lo que usan casi todas las apps del clima.
- **WRF:** el modelo físico que calcula el clima a 3 km. Es caro de correr y es lo que nuestro modelo aprendió a imitar.
- **Nuestro modelo:** convierte el GFS en humedad, temperatura y viento **a 3 km, hora por hora**, en segundos.
- **FFWI (índice de Fosberg):** un número que junta humedad, temperatura y viento para decir qué tan fácil se propaga un fuego.
- **Semáforo:** verde < 20, ámbar 20–40, rojo ≥ 40 en el FFWI (umbrales de EE. UU., por calibrar en Perú).

---

## 1. El problema, específico

### 1.1 En una frase
> **En el Callejón de Huaylas, entre julio y octubre, el agricultor quema pasto o rastrojo para limpiar su chacra sin saber qué tarde el fuego se le va a escapar. Los avisos que existen son por región y llegan cuando el incendio ya empezó.**

### 1.2 Quién, cuándo, dónde, por qué
| Pregunta | Respuesta | Fuente |
|---|---|---|
| ¿Quién lo causa? | El **95 %** de los incendios forestales tiene causa humana; la principal es la **quema de pastos y rastrojo** para preparar la tierra | SERFOR vía Defensoría, Informe 225 (`docs/producto/analisis/producto_analisis_economico.md` §1.2); EFE y COER (`docs/producto/analisis/producto_problemas_soluciones.md` §1) |
| ¿Cuántos? | Áncash: **396 incendios en 2024** (4 muertos, 8 590 ha de cobertura natural, 57 ha de cultivos). **224 en 2026** al 20-oct (+24 % frente a todo 2025) | COER vía Andina (`producto_analisis_economico.md` §1.2) |
| ¿Dónde, en 2026? | Huaraz es la provincia con más casos (42); Carhuaz, Yungay y Sihuas tienen 11 cada una (al 12-oct) | Áncash Noticias (`producto_problemas_soluciones.md` §1) |
| ¿Cuándo, en el año? | Temporada seca, jul–oct; septiembre de 2026 fue el peor mes (65) | Mismo |
| ¿A qué hora? | La humedad cae y el viento sube al **mediodía y por la tarde**: en junio de 2024, el 64 % de las horas rojas del WRF está **entre 1 500 y 3 500 m**, la franja agrícola del valle | Medido: `experiments/logs/p2_zonas_piloto.txt` |
| ¿Qué se pierde además del monte? | **17 850 m de tubería de riego** destruidos en Áncash en 2026 (al 30-sep), 10 viviendas afectadas y queñuales del Parque Nacional Huascarán (6 incendios, ~900 ha en 2026) | COER vía prensa (`producto_analisis_economico.md` §1.2; `producto_problemas_soluciones.md` §1) |
| ¿Cuánto cuesta al país? | **US$ 57.9 M** solo en tierras agrícolas y forestales en 2024; la prevención del SERFOR se recortó de S/ 7.5 M a **S/ 2.7 M** (~80 veces menos) | Defensoría, Informe 225 (toma el monto de la prensa) |

### 1.3 La causa de fondo (lo que nosotros sí podemos cambiar)
1. **No existe en Perú un aviso de «cuándo el fuego se escapa»** por zona y hora. Todo es detección (focos de calor) y respuesta. Chile (CONAF) y Bolivia (ABT) sí tienen un calendario de quemas ligado al clima (`producto_problemas_soluciones.md` §1).
2. **El pronóstico gratuito no ve la tarde seca de la quebrada.** El GFS mezcla valle, ladera y puna en un solo cuadro de 27 km. En la zona piloto, **nunca** marca peligro (tabla §1.4).
3. **El aviso no llega en el idioma ni por el canal** del agricultor: llega como boletín técnico regional en PDF.

### 1.4 La prueba: ¿nuestro modelo realmente aporta en Carhuaz y Yungay?
Medido en **junio de 2024** contra el WRF (predicciones fuera de fold del miembro t3c; cuadros de ~13 km alrededor de cada pueblo). Script `experiments/p2_zonas_piloto.py`, log `experiments/logs/p2_zonas_piloto.txt`.

| Zona | Horas de **peligro** (ámbar + rojo) detectadas · GFS → **modelo** | Aviso de 2 niveles correcto en horas de quema (10–16 h) · GFS → **modelo** | Horas **rojas** detectadas por el modelo |
|---|---|---|---|
| **Marcará** | 0.0 % → **65.4 %** | 64.3 % → **86.2 %** | 6.2 % |
| **Carhuaz** | 0.0 % → **68.7 %** | 63.8 % → **86.3 %** | 4.4 % |
| **Yungay** | 0.0 % → **86.0 %** | 63.0 % → **87.3 %** | **49.2 %** |
| Huaraz (referencia) | 2.9 % → 50.6 % | 47.8 % → 76.4 % | 1.3 % (88 % de rojos falsos) |
| Todo el dominio | 3.5 % → 68.1 % | 73.2 % → 87.2 % | 42.6 % |

**Lo que significa (y cómo condiciona el diseño):**
- **El aporte es en «hay peligro o no».** En Carhuaz y Yungay, el GFS **nunca** avisa. Nuestro modelo detecta 2 de cada 3 horas peligrosas, y el aviso de 2 niveles acierta el **86 %** de las horas de quema, frente al 64 %.
- **El rojo extremo no es confiable en una provincia sola** (en Carhuaz y Marcará casi no se acierta). Por eso **el agricultor recibe 2 niveles** («tarde peligrosa» / «sin peligro») y la municipalidad ve los 3 colores **con su confianza al lado**.
- **Por qué Carhuaz y no Huaraz:** en Huaraz el modelo acierta menos (76 %) y sus rojos son casi todos falsos. Huaraz se usa en el pitch **como dato del problema**, no como piloto.
- **Límites honestos:** es junio, no el pico (jul–sep); es contra el WRF (una simulación), no contra incendios reales; es un solo miembro, no la mezcla #24; los umbrales son de EE. UU.; y en cada zona hay pocos casos rojos (son cifras ruidosas).
- **Temporada real (jul–ago 2024, sin WRF para medir el acierto):** el modelo marca peligro en el **46 %** de las horas de quema de Carhuaz y Marcará y en el 36 % de Yungay. El GFS, en el 1–3 % (mismo log). Es decir, **el GFS seguiría callado justo en la temporada de quema**.

---

## 2. Usuarios objetivo, específicos

### 2.1 Usuario final · agricultor o ganadero que quema · «Don Teodoro»
| Campo | Detalle |
|---|---|
| Quién | Agricultor y pequeño ganadero de **Marcará (Carhuaz)**, ~2 800–3 500 m. Papa y maíz, más pastos para sus animales [SUPUESTO: perfil típico, por validar] |
| Su momento | **Julio–septiembre**, después de la cosecha: limpia la chacra o renueva el pasto con fuego. Suele hacerlo **al mediodía**, «cuando hay tiempo» |
| Canal que ya usa | WhatsApp en un celular Android (a menudo de un hijo o hija), la radio local y el perifoneo [SUPUESTO; validar con 3–5 entrevistas] |
| Idioma | Español y quechua de Áncash; algunos leen poco → **audio** |
| Decisión que cambia | «¿Quemo mañana? ¿A qué hora?» → **termina antes de las 10 h**, o no quema esa tarde, o usa una alternativa (incorporar el rastrojo, hacer cortafuego) |
| Qué pierde hoy | Pastos, animales, tubería de riego, la casa; y una multa si el fuego se escapa (10–5 000 UIT por daño con fuego, `producto_analisis_economico.md` §1.2) |
| Qué gana | Saber **qué tarde** el fuego se escapa en **su** zona, sin instalar nada |
| ¿Paga? | **No.** Lo financia la municipalidad |

### 2.2 Cliente que paga · responsable de riesgo de la municipalidad · «Ing. Rosa»
| Campo | Detalle |
|---|---|
| Quién | Responsable de la **oficina de Gestión del Riesgo de Desastres de la Municipalidad Provincial de Carhuaz** [POR VERIFICAR el nombre exacto de la oficina y del cargo] |
| Su momento | Cada tarde de la temporada seca: decide **dónde** mandar el perifoneo, a qué brigada avisar y qué publicar |
| Dolor | Se entera cuando ya hay humo. Con pocas brigadas, poco combustible y poco perifoneo, no sabe **qué distrito ni qué día** reforzar. Tiene que **demostrar** que alertó (contraloría, prensa) |
| Canal | Laptop en la oficina; el celular en el campo |
| Decisión que cambia | Emitir el aviso **solo donde y cuando toca**, y avisar a la brigada antes de la tarde peligrosa |
| Qué gana | Su trabajo preparado (el parte y el mensaje listos), focalización y **un historial que prueba que alertó** |
| ¿Paga? | **Sí**, con presupuesto de gestión de riesgo [POR VERIFICAR la partida y el programa presupuestal] |

### 2.3 Tercer actor · brigada comunal · «Wilmer»
- Brigadista comunal capacitado por el SERFOR (95 en Áncash, `docs/producto/propuestas-producto-interfaz-incendios.md` §1).
- Recibe el aviso municipal **reenviado** y decide **qué quebrada patrullar la tarde peligrosa**.
- No paga; es parte de la propuesta de valor para la municipalidad.

### 2.4 Escala (no son el MVP)
- **Municipalidad Provincial de Yungay:** el segundo cliente. Es donde el modelo mejor detecta incluso el rojo (49 %).
- **COER Áncash (Gobierno Regional):** convenio regional; un tablero con todos los distritos del dominio.
- **Arequipa:** mercado de expansión. Necesita un WRF propio para reentrenar: **hoy el modelo no cubre Arequipa**.

### 2.5 A quién **no** apuntamos (y por qué)
- **Bomberos en pleno incendio:** el viento de la tarde es la variable más débil del modelo (peor a las 16 h de Lima) y la decisión es de vida o muerte.
- **Huaraz ciudad como piloto:** el modelo acierta menos ahí (tabla §1.4).

---

## 3. Qué nos diferencia

| Qué existe hoy | Qué da | Escala | Anticipación | Lo que le falta |
|---|---|---|---|---|
| Apps del clima (con GFS) | Temperatura y lluvia | 27 km o interpolado | Días | **Nunca marcan la tarde peligrosa** en Carhuaz (0 % de detección) |
| Boletín diario de incendios del SENAMHI | Condiciones para incendios | Nacional y regional | 1 día | No baja a la quebrada ni a la hora; PDF técnico |
| Focos de calor (SERFOR, satélite FIRMS) | Dónde **ya** hay fuego | Píxel satelital | **Ninguna** (el fuego ya existe) | Es detección, no prevención |
| SISMATE (alerta a todos los celulares) | Alerta oficial masiva | Zona amplia | Variable | Solo la activa el Estado; no se encontró su uso para incendios |
| Meteo-Huascarán (SENAMHI, 2024) | Tormentas de muy corto plazo | Parque Nacional | Horas | Otro peligro y otro usuario; no se confirmó que opere hoy |
| Calendario de quemas (CONAF Chile, ABT Bolivia) | Cuándo se puede quemar, por zona | Regional | Temporada / día | **No existe en Perú** |
| **Nina Willay** | **Tarde peligrosa sí/no por distrito y hora, con la acción** | **3 km, cada hora** | **La tarde anterior (hasta ~72 h)** | Validado contra el WRF, aún no contra incendios reales |

Fuentes de la tabla: `docs/producto/analisis/producto_problemas_soluciones.md` §1 y §7.

**Nuestros tres diferenciales, dichos en simple:**
1. **Ve lo que el pronóstico gratis no ve:** la tarde seca y ventosa de cada quebrada (medido: GFS 0 % frente a modelo 65–86 %).
2. **Habla de acción, no de clima:** «termina antes de las 10», no «humedad 18 %». Y lo dice en **quechua y en audio**.
3. **Es prevención barata que trabaja sola:** se calcula cada 6 h en segundos (no corre un WRF) y el humano solo aprueba.

---

## 4. Cómo abordamos el problema

```
GFS gratis (Open-Meteo)  →  NUESTRO MODELO  →  índice de fuego (FFWI)  →  nivel por distrito y hora  →  canal  →  decisión
 cada 6 h, 27 km             RH, T y viento        humedad + T + viento       2 niveles (agricultor)        WhatsApp     «termino antes
                             a 3 km cada hora                                 3 colores + confianza         Parte web     de las 10»
                                                                              (municipalidad)
```

**Reglas del abordaje:**
1. **Avisar la tarde anterior (18:00) y recomendar la mañana.** La quema se decide de un día para otro, y el viento del modelo es más confiable de mañana que a las 16 h.
2. **Lenguaje de riesgo, nunca de permiso.** «El fuego se escapa fácil», no «puedes quemar». Quemar recursos forestales es falta muy grave (Ley 29763), y en Arequipa hay una ordenanza sobre la prohibición [POR VERIFICAR] (`docs/producto/propuestas-incendios-arequipa.md` §2).
3. **El humano aprueba lo masivo.** La municipalidad revisa y aprueba el aviso; el sistema solo lo prepara y lo distribuye.
4. **Siempre con una alternativa.** Cada aviso de peligro trae una acción (adelantar, cortafuego, incorporar el rastrojo).
5. **Honestidad visible.** Confianza por distrito (aciertos de junio de 2024) y un aviso de «fuera de temporada» en dic–abr (el modelo se entrenó con feb–jun).
6. **La IA solo redacta y traduce.** El modelo pone los números; un LLM no puede cambiar horas ni niveles.

---

## 5. Interfaces y menos fricción, por usuario

**Principio:** el usuario rural **no instala nada ni se registra**. La institución hace **un clic**.

### 5.1 Don Teodoro (teléfono)
| Fricción de hoy | Cómo la quitamos |
|---|---|
| No sabe que el servicio existe | **QR en un afiche** (agencia agraria, municipalidad, posta, colegio, feria). El QR abre WhatsApp con `HOLA MARCARÁ` ya escrito |
| Registrarse en una app | **Sin registro:** escribir el distrito basta; la ubicación (pin de WhatsApp) es opcional |
| Leer textos técnicos | **Dos niveles** con color + palabra + ícono: 🔥 «TARDE PELIGROSA 12–17 h» o ✅ «SIN PELIGRO» |
| Leer en español | **Botón de audio en quechua** (frase grabada y validada por un hablante) |
| Recibir avisos todos los días y dejar de leerlos | **Solo escribe si mañana hay peligro** en su zona |
| No confiar | **«¿Por qué?»**: «el aire estará muy seco (18 %) y el viento subirá desde las 12» |
| Avisar a su familia | **«Compartir»**: una tarjeta-imagen para el grupo de WhatsApp de la familia o la comunidad |

**Interfaz:** el mensaje de WhatsApp (o Telegram en la demo) + un enlace a la web **«Mi zona»** (una sola pantalla, botones grandes, funciona con poca señal).
**Momento ajá:** «Mañana, en **mi** quebrada, de 12 a 17 h. Termino antes de las 10».

### 5.2 Ing. Rosa (laptop en la oficina, teléfono en el campo)
| Fricción de hoy | Cómo la quitamos |
|---|---|
| Juntar información de varias fuentes | **Parte del día listo a las 17:00**: mapa, lista de distritos con su nivel, su hora y su confianza |
| Redactar el aviso | **Mensaje propuesto y editable**, en español y quechua, y un guion de perifoneo |
| Distribuir por varios canales | **Un botón «Aprobar y enviar»** → suscriptores, grupo de brigadas, PDF |
| Probar que alertó | **Historial descargable** de cada aviso emitido (fecha, distritos, texto) |
| No estar en la oficina | Notificación en el teléfono: «tu parte de mañana está listo» → aprobar desde el celular |

**Momento ajá:** «Mañana, Marcará y Yungay en peligro de 12 a 17 h. Lo apruebo en un minuto».

### 5.3 Wilmer (teléfono)
- Recibe el aviso reenviado por la municipalidad con «quebradas en peligro + hora».
- Fricción quitada: no tiene que interpretar un mapa; recibe una **lista corta** de lugares.
- Es un P2: no entra en el prototipo de hoy.

### 5.4 El jurado y el COER (laptop)
- **«Mapa vivo»** con una **cortina antes/después**: a la izquierda el GFS (un solo color, «todo tranquilo»); a la derecha nuestro modelo (las quebradas en peligro a las 13 h).
- **Momento ajá:** «El pronóstico gratis no vio nada; el nuestro sí».

---

## 6. Cómo se vende

### 6.1 Venta económica (a la municipalidad y al GORE)
| Argumento | Cifra | Fuente |
|---|---|---|
| Costo de avisar por WhatsApp | ~**S/ 16 por persona por temporada** (120 días × US$ 0.0345) | `producto_analisis_economico.md` §4.1 (confirmar la tarifa de Meta) |
| Costo para 1 000 destinatarios | ~**S/ 15 700 por temporada** | Mismo §4.3 |
| Pérdida medible en Áncash 2024 (cota inferior) | **S/ 2.1–3.0 M** (vidas + cultivos; sin contar monte, riego ni turismo) | Mismo §4.3 |
| Punto de equilibrio | Evitar **2–3 incendios de 396** al año | Estimación propia, mismo §4.3 |
| Prevenir rinde más que apagar | Alerta temprana: **1:9** (OMM); 24 h de aviso reducen el daño en **30 %** | Global Commission on Adaptation / OMM, mismo §3 |

**Oferta propuesta [SUPUESTO, por validar con una municipalidad]:**
- **Piloto gratuito** de una temporada en un distrito (Marcará).
- **Suscripción provincial por temporada** (jul–oct), que incluye los mensajes, el parte diario y el historial.
- **Convenio regional** con el GORE/COER para todo el dominio del modelo.
- **No** se cobra al agricultor.

**Frase para la Ing. Rosa:** «Por menos de lo que cuesta un día de combate de incendio, sabes cada tarde qué distrito vigilar y tienes la prueba de que avisaste».

### 6.2 Venta social (a la comunidad, a los medios y al alcalde)
- **Vidas y casas:** 4 muertos en Áncash en 2024 (COER).
- **Agua:** 17 850 m de tubería de riego destruidos en 2026; sin riego, no hay campaña.
- **Monte y turismo:** queñuales del Parque Nacional Huascarán (~900 ha quemadas en 2026) y entre 231 000 y 273 568 visitas al año al Parque.
- **Inclusión:** el aviso habla quechua y llega en audio, a quien lee poco o tiene un celular básico.
- **No criminaliza al agricultor:** no lo multa; le dice cuándo **no** y le da una alternativa.

**Frase para el alcalde:** «Carhuaz, la provincia que avisa antes del humo».

### 6.3 Frases por actor (para el pitch)
| Actor | Frase |
|---|---|
| Agricultor | «Mañana tu chacra en Marcará: tarde peligrosa de 12 a 17. Termina antes de las 10». |
| Jefa de riesgo | «Tu parte del día ya está listo: aprueba y se envía». |
| Alcalde | «Prevenir 2 o 3 incendios al año ya paga el servicio». |
| Jurado | «Con el pronóstico gratis, Carhuaz nunca recibe un aviso de peligro. Con nuestro modelo, 2 de cada 3 tardes peligrosas se avisan, y el aviso acierta el 86 % de las horas de quema». |

---

## 7. Límites y riesgos (decirlos antes de que los pregunten)
| Riesgo | Mitigación |
|---|---|
| Validado contra el WRF, no contra incendios reales | Siguiente prueba: cruzar el semáforo de jul–ago 2024 con los incendios reportados en Carhuaz y Yungay |
| **Aviso casi diario:** con los umbrales actuales, el modelo marca ámbar a las 16 h casi todos los días de jul–ago 2024 en Marcará (46.5 % de las horas de quema; `experiments/logs/p2_zonas_piloto.txt`) | Calibrar antes de la demo en vivo: subir el umbral del aviso al agricultor o exigir ≥ 2 lecturas en peligro (ver `docs/producto/plan.md` §7b) |
| Falsas alarmas → la gente deja de creer | 2 niveles; solo escribir si hay peligro; confianza visible; calibrar los umbrales con datos locales |
| Es junio, no el pico | Mostrar también jul–ago 2024 (sin WRF) como demo de temporada |
| Leerse como «permiso para quemar» | Lenguaje de riesgo + alternativas; validar el mensaje con el SERFOR y la municipalidad |
| Quechua mal traducido | Frases fijas, validadas por un hablante antes del video |
| Diciembre está fuera de temporada | La demo usa fechas de julio de 2024; en vivo, aviso de «fuera de temporada» |
| Licencia de Open-Meteo (no comercial) | Para venta: plan comercial o el GFS directo de NOAA |
| Datos personales (teléfono, ubicación) | Pedir solo el distrito; la ubicación es opcional; no compartir con terceros |

---

## 8. Preguntas abiertas
1. ¿Nombre exacto de la oficina y del cargo en la Municipalidad Provincial de Carhuaz? ¿De qué partida sale la prevención?
2. ¿Quién valida las frases en quechua de Áncash?
3. ¿Hay fechas y lugares de incendios en Carhuaz y Yungay en jul–ago 2024 para cruzarlos con el semáforo?
4. ¿Telegram en la demo y WhatsApp como siguiente paso? (definido en `docs/producto/plan.md`)
