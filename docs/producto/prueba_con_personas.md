# Prueba con personas · Mi zona y Parte del día

**Para qué:** cerrar los casos que una prueba de software no puede cerrar: **A4** (un agricultor entiende la consulta en el teléfono) y **E1** (primera consulta rural), y confirmar **E12** (entiende «lecturas», no «todo el día»). Lo pide `criterios-aceptacion.md` de Sophia: *«Las pruebas de software comprueban comportamiento; la comprensión requiere personas»*.

**Duración:** 5 minutos por persona. **Mínimo:** 3 personas de la zona de uso, o 5 personas sin formación técnica si no se llega a la zona antes del 8-dic (en ese caso se anota como **proxy** y A4/E1 quedan **Parcial**).

## Preparación

- Un teléfono (o el navegador a 375 px) con `python -m uvicorn app.api:app --port 8000` corriendo y `http://<IP de la laptop>:8000/agricultor.html?elegir` abierto. Para la municipalidad: `municipalidad.html`.
- No explicar qué es Nina Willay, el modelo, ni los colores. Solo leer la tarea.
- Anotar sin corregir. Si la persona se traba más de 60 s, se pasa a la siguiente tarea y se anota «no lo logró».

## Tareas · usuario final (agricultor o ganadero)

| # | Lo que se dice | Éxito si… | Se anota |
|---|---|---|---|
| T1 | «Su chacra está en Marcará. Busque el aviso.» | Llega al aviso de Marcará | Segundos hasta llegar · ¿eligió bien la zona? |
| T2 | «¿Para qué día es este aviso?» | Dice la fecha de la pantalla (no «mañana» ni «hoy») | Respuesta literal · ¿confundió la fecha? |
| T3 | «¿Ese día es peligroso hacer fuego? ¿A qué horas?» | Dice que sí y nombra las horas marcadas (p. ej. «13 y 16») | Segundos · ¿dijo «todo el día» o «de 13 a 16»? (E12) |
| T4 | «¿Qué haría usted ese día?» | Nombra una acción del aviso (no quemar en esas horas, incorporar el rastrojo, cortafuego) | Respuesta literal · ¿entendió que el aviso **no** da permiso? |
| T5 | «¿De dónde sale este aviso?» | Menciona el pronóstico o el modelo (no hace falta que diga GFS) | Respuesta literal |
| T6 | Cambiar a un día **sin señal** (si lo hay) o leer el texto bajo: «¿Qué quiere decir esto?» | Entiende que **no** promete ausencia de peligro | Respuesta literal (decisión D1) |
| T7 | «Su chacra está en Caraz/Arequipa. Busque su aviso.» | Entiende que esa zona aún no está cubierta y vuelve a Marcará | ¿Encontró «Volver al aviso de…»? (E5) |

## Tareas · municipalidad (Ing. de Gestión del Riesgo o perfil parecido)

| # | Lo que se dice | Éxito si… | Se anota |
|---|---|---|---|
| M1 | «¿Qué distritos tienen peligro el 29 de julio y a qué hora?» | Nombra los distritos y las lecturas | Segundos |
| M2 | «¿Qué tan confiable es este aviso?» | Distingue «acierto histórico (jun 2024 contra el WRF)» de una probabilidad del día (E7) | Respuesta literal |
| M3 | «Prepare y apruebe el aviso de ese día.» | Revisa, aprueba y ve «simulado, no enviado» (A5, E8, E9) | ¿Creyó que se envió de verdad? |

## Hoja de registro (una fila por persona)

| Persona (sin nombre) | Perfil | Proxy | T1 s | T2 | T3 s / horas dichas | T4 | T5 | T6 | T7 | Comentario literal |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | | sí / no | | | | | | | | |

## Cómo se marca (umbrales propuestos [SUPUESTO]: los decide el equipo)

- **A4 Cumple** si al menos 2 de cada 3 personas de la zona logran T1–T4 sin ayuda, en 375 px.
- **E1 Cumple** si logran T1, T2, T3 y T5 sin preguntar qué es FFWI, U/V o un término técnico.
- **E12 Cumple (personas)** si nadie dice «de 13 a 16» o «todo el día» en T3.
- Los resultados van a `experiments/logs/prueba_personas_<fecha>.txt` (sin nombres ni datos personales) y a `acceptance.md` §7.
- **Quechua:** no se traduce sin validar (E13). Si una persona hablante revisa el texto, se anota su versión y quién validó (cargo, no nombre) antes de mostrarla.
