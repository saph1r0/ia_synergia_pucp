# docs/producto/plan.md · Nina Willay · hoja de ruta del producto
**Equipo SynergIA · Hackathon IA PUCP 2026 · Cierre: 8-dic-2026, 23:59 (Lima)** · Última actualización: 5-dic-2026

> Qué hace la app, quién la usa y qué funciones tiene. **Sin detalle técnico prematuro.**
> El porqué (problema, usuarios, evidencia, venta) está en `docs/producto/abordaje-problema-friccion-venta.md`.
> Flujo de trabajo: **plan → prototipo → `docs/producto/acceptance.md` → backend → construcción → despliegue**. **Fase actual: prototipo.**

### Estado de diseño · 6-dic-2026

El usuario eligió [Exploración IHC](output/diseno/v2/exploracion-ihc.html) como base de la interfaz institucional, con su mapa refinado. Se eliminaron las demás propuestas generadas. **Falta diseñar y validar la vista del usuario final** (agricultor/ganadero); «Mi zona» queda desactivada en la maqueta elegida. La inferencia real, calibración y distribución siguen pendientes. [Estado y alcance del diseño](docs/producto/ESTADO_DISENO.md). El prototipo de Sophia descrito más abajo se conserva como antecedente.

---

## 1. Qué es, en una frase
**Nina Willay avisa, la tarde anterior, qué distritos de Carhuaz y Yungay tendrán una tarde en la que un fuego de quema se escapa fácil, y le prepara a la municipalidad el aviso listo para aprobar y enviar.**

El núcleo es **el mismo modelo de Kaggle** (GFS → humedad, temperatura y viento a 3 km por hora), alimentado con el GFS de Open-Meteo (`app/gfs_forecast.py`), que se usa solo como entrada.

## 2. Para quién
| Usuario | Rol | Pantalla principal | Dispositivo |
|---|---|---|---|
| Agricultor o ganadero de Marcará/Yungay («Don Teodoro») | Recibe el aviso y decide | **Mi zona** | Teléfono |
| Responsable de riesgo de la Municipalidad Provincial de Carhuaz («Ing. Rosa») | **Paga**, revisa y aprueba | **Parte del día** | Laptop (y teléfono para aprobar) |
| Jurado, COER, prensa | Ve por qué el modelo importa | **Mapa vivo** | Laptop |
| Brigada comunal («Wilmer») | Recibe el aviso reenviado | (después del MVP) | Teléfono |

## 3. Zona y alcance geográfico
- **Piloto:** provincia de **Carhuaz** (distrito de **Marcará** como historia) + **Yungay**.
- **Referencia del problema:** Huaraz (42 incendios en 2026), **no** como piloto (ahí el modelo acierta menos).
- **Expansión:** el resto del Callejón (dentro del dominio) → COER Áncash → Arequipa (necesita un WRF propio).
- **Evidencia:** `experiments/logs/p2_zonas_piloto.txt` (generado por `experiments/p2_zonas_piloto.py`).

## 4. Funciones principales (MVP)

### F1 · «Mi zona» (agricultor, teléfono)
- Elegir el distrito (lista) o usar la ubicación; **sin registro**.
- Una tarjeta con **2 niveles**: 🔥 «TARDE PELIGROSA, de HH a HH h» o ✅ «SIN PELIGRO».
- La acción: «si vas a trabajar tu terreno, termina antes de las 10» + una alternativa a la quema.
- Barra de horas del día (de la mañana a la tarde) con el nivel por hora.
- Botones: **¿Por qué?** (humedad, viento y temperatura en palabras simples) · **Escuchar** (audio en quechua) · **Compartir** (tarjeta para WhatsApp).

### F2 · «Parte del día» (municipalidad, laptop)
- Mapa de los distritos con su nivel en **3 colores** y la **confianza** de cada distrito.
- Lista: distrito · nivel · horario de peligro · confianza.
- **Confianza (definida el 6-dic, caso A8):** cuánto coinciden las 5 semillas del modelo sobre el FFWI en cada lectura
  (`app/confianza.py`). Dos clases: **alta** y **media**. Al lado, el acierto que tuvo cada clase en junio de 2024 contra
  el WRF: lectura alta 90.7 % (n = 86) y media 80.6 % (n = 175). Se rotula como acierto histórico, no como probabilidad
  (E7). Cortes y cifras: `app/confianza_cortes.json`, de `experiments/p7_confianza_cortes.py`. Usa los mismos pesos y
  ningún dato externo.
- **Mensaje propuesto, editable**, en español y quechua.
- Botón **«Aprobar y enviar»** (en el MVP, el envío es simulado o por Telegram) e **historial** descargable de los avisos emitidos.

### F3 · «Mapa vivo» (jurado y COER, laptop)
- **Cortina antes/después:** GFS 27 km frente a nuestro modelo 3 km, a las 13 h de Lima.
- Selector de día y la cifra medida: «peligro detectado: GFS 0 % · modelo 65–86 %».

### F4 · Mensaje diario (canal)
- A las 18:00, **solo si** mañana hay peligro en el distrito: el texto del aviso + el enlace a «Mi zona».
- **Demo:** bot de Telegram. **Siguiente paso:** WhatsApp Cloud API.
- **Decisión del 7-dic (equipo):** el aviso le llega al agricultor por **tres canales a la vez: la app, SMS y WhatsApp**. Cuando la municipalidad firma el parte, sale por los tres; la brigada y el perifoneo se suman si los marca. El SMS lleva su propio texto corto (sin tildes, para caber en 160 caracteres del alfabeto GSM). En el front (`front/src/paginas/Parte.jsx`) el envío por los tres canales es **simulado**: falta un proveedor de SMS y una cuenta de WhatsApp Business (con plantilla aprobada por Meta) [POR CONTRATAR].
- **Decisión del 8-dic:** el canal real de la demo **sigue siendo Telegram** (gratis y ya programado; falta el token). WhatsApp y SMS no son gratis para este uso: el aviso de las 18:00 sale sin que el agricultor haya escrito antes, y eso exige en WhatsApp una plantilla que Meta cobra por mensaje; ningún proveedor de SMS ofrece envío gratuito permanente a Perú, solo créditos de prueba. Detalle y fuentes en `docs/producto/plan_integracion_react.md` §2.

### Reglas que valen para todas las funciones
- Color + palabra + ícono (nunca solo color); botones ≥ 48 px; texto ≥ 16 px.
- **Lenguaje de riesgo, nunca de permiso.**
- Siempre visible de dónde vienen los datos: «Pronóstico del [fecha] · actualizado hace X h» o «Datos de validación de 2024».
- Aviso de **fuera de temporada** (dic–abr: el modelo se entrenó con feb–jun).
- La IA (si se usa) solo redacta y traduce; **no cambia números**.

## 5. Navegación
```
Inicio «¿Quién eres?»
 ├─ Vivo en la zona → Mi zona (elige distrito) → ¿Por qué? / Escuchar / Compartir
 ├─ Municipalidad   → Parte del día → editar mensaje → Aprobar y enviar → Historial
 └─ Ver la evidencia → Mapa vivo (cortina GFS | modelo, selector de día)
Telegram (18:00) ──enlace──▶ Mi zona
```

## 6. Fuera de alcance (no se hace antes del 8-dic)
Cuentas e inicio de sesión reales · WhatsApp real · reportes «hay fuego» con foto · tablero del COER · «caja negra» para seguros · nota de voz → texto · patrulla de brigadas · Arequipa.

## 7. Fases y criterio para pasar a la siguiente
| Fase | Qué sale | Criterio para avanzar | Cuándo |
|---|---|---|---|
| **0 · Plan** ✅ | Este archivo + `docs/producto/abordaje-problema-friccion-venta.md` + `CLAUDE.md` | El equipo aprueba el usuario, la zona y las funciones | 5-dic |
| **1 · Prototipo** ✅ construido el 6-dic | `prototipo/` en HTML clicable (Mi zona, Parte del día, Mapa vivo) con **datos reales del modelo de 2024** (`prototipo/datos/semaforo.json`) | El equipo recorre los 3 flujos en el teléfono y la laptop sin explicaciones | 5–6 dic |
| 2 · Aceptación | `docs/producto/acceptance.md` con los casos críticos (ver §8) | Lista aprobada | 6-dic |
| 3 · Núcleo real | `predecir()` con **los mismos pesos** de Kaggle + GFS de Open-Meteo + caché + latencia en CPU medida | Una corrida de punta a punta produce el semáforo de hoy | 6–7 dic |
| 4 · Construcción | El prototipo lee la salida real; bot de Telegram; aviso de temporada | Pasa `docs/producto/acceptance.md` | 7-dic |
| 5 · Despliegue y entrega | Web pública o README para correrla en local; video; `REPORTE_PRODUCTO.md` | Los 4 entregables, antes de las 23:59 del 8-dic | 8-dic |

## 7b. Cómo abrir el prototipo
Doble clic en `prototipo/index.html` (funciona sin servidor: lee `prototipo/datos/semaforo.js`). Para regenerar los datos: `python experiments/p2_zonas_piloto.py | tee experiments/logs/p2_zonas_piloto.txt`. Diseño: «Hoja técnica» NW-1 (rediseño del 6-dic sobre la referencia Stratum de la galería de Impeccable; `docs/producto/DESIGN.md`, `.impeccable/surfaces/prototipo-index-html.md`).

**Hallazgo del prototipo (riesgo a resolver en la fase 3):** con los umbrales actuales, el modelo marca peligro (ámbar) a las 16 h casi todos los días de jul–ago 2024 en Marcará: 46.5 % de las horas de quema, frente al 3 % del GFS (`experiments/logs/p2_zonas_piloto.txt`). Si no se calibran los umbrales, «avisar solo si hay peligro» se vuelve un aviso diario y la gente deja de creerle. Opciones: subir el umbral del aviso al agricultor, avisar solo con rojo o con ámbar en ≥ 2 lecturas, o calibrar con los incendios reportados.

## 8. Borrador de casos de aceptación (se detallan en la fase 2)
1. Con el GFS de una fecha de julio de 2024, la app muestra el nivel de Marcará **calculado por el modelo**, no inventado.
2. Si mañana no hay peligro en un distrito, **no** se envía mensaje a ese distrito.
3. Ningún texto dice «puedes quemar».
4. «Mi zona» se entiende en un teléfono de 375 px sin hacer zoom.
5. «Aprobar y enviar» deja un registro en el historial con la fecha, los distritos y el texto.
6. En diciembre aparece el aviso «fuera de temporada».
7. El producto usa los mismos pesos que la submission de Kaggle (`models/`).

## 9. Preguntas abiertas
1. Nombre exacto de la oficina y del cargo de riesgo en la Municipalidad Provincial de Carhuaz [POR VERIFICAR].
2. Quién valida el quechua (texto y audio).
3. Qué pesos van al producto: la mezcla #24 completa o un miembro más liviano, según la latencia en CPU.
4. Dónde se despliega (servidor gratuito o solo local con README).
