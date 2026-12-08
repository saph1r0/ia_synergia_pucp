# docs/producto/quechua_pendiente.md · Nina Willay · el quechua de Áncash, para quien siga

> Estado al 8-dic-2026: **el mecanismo está hecho y probado; faltan las frases y los audios de un hablante.**
> El equipo lo deja para después del cierre: la prioridad del 8-dic es terminar el front, el back y el despliegue.
> Prioridad de idioma decidida por el equipo: **primero los hablantes de castellano**. El quechua no se descuida, pero
> va debajo y solo si la persona lo pide.

## 1. Lo que ya existe

| Pieza | Dónde | Qué hace |
|---|---|---|
| Plantillas | `app/plantillas/runasimi.json` | 18 frases fijas en castellano, cada una con una nota para el traductor y un campo `qu` vacío (`null`) |
| Lógica del servidor | `app/runasimi.py` | `estado()` dice si está completo; `guardar()` rechaza claves desconocidas y traducciones que pierden `{zona}`, `{dia}` o `{horas}` |
| API | `app/api.py` | `GET /api/runasimi` lee las plantillas. `PUT /api/runasimi` las guarda **solo desde la computadora del servidor** (o con `NINA_EDITAR_QUECHUA=1`), para que en un sitio público nadie cambie el quechua |
| Armado en el front | `front/src/lib/runasimi.js` | `avisoQu()` completa el distrito, el día y las horas (agrupadas: «10 de la mañana, 1 y 4 de la tarde») con las palabras del hablante |
| Mi zona | `front/src/paginas/MiZona.jsx` (`Carta`) | Botones «Escuchar el aviso» (castellano, primero) y «Quechua» (al lado, con borde). El quechua aparece **debajo** del castellano, más chico. La elección se recuerda en el teléfono y viaja en el enlace (`&idioma=qu`) |
| Parte del día | `front/src/paginas/Parte.jsx` (`QuechuaParte`, `ReglasQuechua`) | Pestaña «Quechua» de **solo lectura** y botón **«Reglas del quechua»**: las reglas de diseño que aplican y un formulario con las 18 frases para el hablante |
| Prueba | `tests/test_aceptacion.py` (`test_quechua_solo_se_muestra_completo_y_validado`) | Sin todas las frases o sin el nombre de quien validó, `completo = false` |
| Evidencia | `experiments/logs/auto_whatsapp_sms_prueba.txt` §6 | Estado «pronto» y estado completo (este, con una copia de la plantilla llena de textos «[prueba]», que no son quechua) |

**Regla de oro:** el quechua se muestra solo cuando **las 18 frases** están traducidas **y** hay un nombre en `validado_por`. Mientras tanto, la app dice «Quechua de Áncash: pronto». Nunca se muestra a medias.

## 2. Qué tiene que hacer la siguiente persona

### Paso 1 · Conseguir al hablante
- Una persona que hable **quechua de Áncash (Huaylas)**, no el del sur (Cusco, Ayacucho): las palabras cambian. Por ejemplo, en Áncash creo que se dice «shimi» y no «simi» [POR VERIFICAR con el hablante].
- Dónde buscar [POR VERIFICAR cada contacto]: compañeros de la PUCP de la zona, docentes de educación intercultural bilingüe de Áncash, o el registro de intérpretes y traductores de lenguas indígenas del Ministerio de Cultura.
- **Nada de traducción automática.** Los traductores automáticos suelen usar el quechua del sur [POR VERIFICAR], y una frase mal traducida puede sonar a permiso para quemar (regla A3).

### Paso 2 · Que traduzca las frases
1. Levantar el servidor en la computadora del equipo: `python -m uvicorn app.api:app --port 8000`.
2. Abrir `http://127.0.0.1:8000/parte`, ir a la pestaña **Quechua** y pulsar **«Reglas del quechua»**.
3. El hablante lee las reglas y llena cada frase. Las notas grises explican cada una.
4. Escribir su nombre en «Lo tradujo y validó» y pulsar **«Guardar la traducción»**.
5. Revisar en `http://127.0.0.1:8000/mi-zona?zona=Marcará&idioma=qu` que se lea bien, en un día con peligro y en uno sin peligro.
6. Hacer commit de `app/plantillas/runasimi.json`. En el Space no se puede editar: el disco se borra al reiniciar y el `PUT` está bloqueado.

Las 18 frases:

| Clave | Castellano | Cuidado |
|---|---|---|
| `boton` | Leer en quechua | Es la etiqueta del botón, escrita en quechua para que un hablante la reconozca sin leer castellano. Verificar «runa shimi» o «runasimi» |
| `nivel_peligro` | Tarde peligrosa | |
| `nivel_sin` | No vemos peligro | **No debe sonar a permiso** |
| `frase_peligro` | {zona}, {dia}: a las {horas}, un fuego se escapa fácil. | Dejar `{zona}`, `{dia}` y `{horas}` tal cual. Su orden sí puede cambiar |
| `frase_sin` | {zona}, {dia}: a las {horas} no vemos peligro. Igual, el fuego siempre puede escaparse. | Igual. Debe quedar claro que no es un permiso |
| `evitar` | Evita hacer fuego a esas horas. | |
| `alternativa` | Mejor: incorpora el rastrojo a la tierra o limpia un cortafuego. | La alternativa siempre acompaña al aviso |
| `nunca_solo` | Nunca dejes un fuego solo. | |
| `y` | y | Une horas o distritos: «1 y 4», «Marcará y Yungay» |
| `manana`, `tarde` | de la mañana, de la tarde | Van después de las horas |
| `lunes` … `domingo` | Los 7 días | |

### Paso 3 · Grabar los audios (opcional, después del paso 2)
- El mismo hablante graba con el celular, en un lugar callado: las frases fijas, los 3 distritos, los 7 días y las horas que usa el aviso (7, 10, 1, 4 y 7). Son unos 30 clips cortos [SUPUESTO].
- Falta el código que los une: guardarlos en `front/public/audio/qu/<clave>.mp3` y, en `MiZona.jsx` (`escuchar`), reproducirlos en orden cuando el quechua esté activo. Hoy el botón de audio siempre lee en castellano, con la voz del teléfono.

### Paso 4 · Encender lo que depende de las frases
Todo esto se hace después del paso 2. Cada punto es poco código:

| Qué | Dónde | Idea |
|---|---|---|
| Mensaje bilingüe en Telegram y WhatsApp | `app/canal_telegram.py` (`mensaje`) | Si `runasimi.estado()["completo"]`, agregar la frase en quechua al mensaje firmado, debajo del castellano. Para eso hay que pasar a Python el armado de `avisoQu()` (distrito, día y horas) |
| Enlace en quechua | Mismo archivo | Agregar `&idioma=qu` a una segunda línea de enlaces, para quien lee en quechua |
| Nota de voz para el grupo | `Parte.jsx`, en la firma | Botón «Descargar audio en quechua», para mandarlo al grupo de WhatsApp como nota de voz (cuando existan los audios) |
| Guion de perifoneo en quechua | Pestaña Perifoneo del Parte | Mostrar debajo la versión en quechua, de solo lectura |
| Probarlo con personas | `docs/producto/prueba_con_personas.md` (E1) | Preguntar: ¿encuentras el botón de tu idioma?, ¿qué te dice el aviso? y ¿cómo dirías la hora, «1 p. m.» o «mediodía»? |

## 3. Reglas de diseño que guían el quechua

Las muestra el botón «Reglas del quechua». Las fichas completas están en `docs/producto/reglas-diseno/`.

1. **El castellano va primero.** El quechua va debajo y solo si la persona lo pide; la acción principal sigue siendo una sola (ficha 07).
2. **Solo lo importante:** el nivel, las horas, la frase de riesgo y la alternativa (ficha 06).
3. **Frases cortas y palabras de todos los días**, sin «lectura», «señal» ni «modelo» (ficha 06).
4. **Riesgo, nunca permiso**, y siempre una alternativa (regla A3).
5. **Mismo lugar, mismo estilo:** el botón de quechua siempre al lado del audio (ficha 01).
6. **Nunca solo el color:** cada nivel lleva palabra e ícono, también en quechua (ficha 04).
7. **El audio suena solo al tocarlo**, nunca solo (ficha 05).
8. **Lo valida un hablante de Áncash.** Sin todas las frases y sin el nombre de quien validó, la app dice «pronto» (cero datos inventados).

**Lo que no se hace:** banderas como ícono de idioma (una bandera es un país, no una lengua), audio que suene solo, animaciones que se repiten, ventanas emergentes ni traducción automática.
