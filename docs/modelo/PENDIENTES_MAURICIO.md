# Pendientes del modelo para la entrega · Mauricio

> Escrito el 8-dic-2026, ~19:00 de Lima. **Cierre de Kaggle y del formulario: hoy, 23:59 de Lima** (04:59 UTC del 9-dic).
> El producto, el README y el reporte ya están en `main`. Lo que queda abajo es la parte del modelo, que cierras tú.
> Trabaja sobre `main` (no sobre `feat/mau-sophi` sin unirla antes; ver §5).

> **Estado al 8-dic, ~20:15 de Lima (hecho en `main`):**
> - [ ] §1 Marcar las finales **#44 y #45** en la pestaña *Submissions* de Kaggle: **lo hace Mauricio en la web** (la CLI no puede).
> - [x] §6 `feat/mau-sophi` unida a `main` (6 conflictos resueltos); pruebas rápidas 46 pasan y 1 se salta, lentas 3 pasan y 1 se salta; vistas `/`, `/parte`, `/mi-zona`, `/mapa` y `/v1/` responden; generación en vivo con GFS real.
> - [x] §2 Receta de las finales (`experiments/colas/armar_final.sh`, rearmado del #45 idéntico al enviado), recetas de los 25 miembros (`docs/modelo/RECETAS_FINAL_45.md`), filas #40–#45 en `HISTORIAL_LB.md`. Pesos: en el repo solo los del producto (decisión del 8-dic); el resto queda en las máquinas.
> - [x] §3 `train/submission_notebook.ipynb` apunta a `main` y a las finales, con salidas guardadas: entrena rht y vesp desde cero y arma #45 y #44.
> - [x] §4 Opción nueva: el producto pasa a **rht + vesp** (t3c tiene peso 0 en las finales). Autorización de los pesos preentrenados citada en el reporte.
> - [x] §5 README y reporte actualizados (sin tocar el enlace del video).

## 0. Estado de Kaggle (consultado con la CLI a las 18:57 de Lima)

| # | Qué es | LB público |
|---|---|---|
| **44** | #43 + EDSR cuerpo 0.3× lr y 40 épocas | **0.52455** (6.º de 90) |
| **43** | #42 + EDSR cuerpo 0.3× lr y 30 épocas | **0.52437** |
| 42 | #41 + EDSR 30 épocas | 0.52402 |
| 37 | #36 + ResNet-18 preentrenada | 0.52375 |
| 31 | sin modelos preentrenados | 0.52250 |

El 7.º (Los ByteChofas) tiene 0.52454: está a 0.00001.

## 1. Elegir las 2 finales en Kaggle (5 min · lo más urgente)

- [ ] Marcar las dos finales en la pestaña *Submissions*. La CLI no muestra cuáles están marcadas.
- La #44 y la #43 son casi la misma mezcla (solo cambian las épocas del EDSR). Sugerencia: **#44 + una distinta** (#37, sin EDSR; o #31, sin preentrenados), para no depender de un solo comportamiento en el privado. La decisión es tuya.

## 2. Subir al repo lo que falta del modelo

En el repo no hay nada de las submissions #40 a #44. `feat/mau-sophi` se quedó en el commit del 7-dic (#37).

- [ ] Código de los miembros nuevos (EDSR, ConvNeXt) y la receta de la mezcla final (`experiments/colas/armar_4x.sh` o equivalente).
- [ ] Pesos de la final en `models/`: **solo los pesos**, sin el estado del optimizador. Si un archivo pasa de 100 MB, súbelo a Google Drive o Hugging Face con acceso para cualquiera con el link, y pon el link en el README.
- [ ] `docs/modelo/HISTORIAL_LB.md` con las filas #40 a #44.

## 3. Notebook `train/submission_notebook.ipynb` (lo más largo)

Lo que pide la guía, y cómo está hoy:

| Requisito de la guía | Hoy |
|---|---|
| Corrido de principio a fin solo con la data oficial | ✅ en la intención, pero reproduce la **submission #9** |
| Entrena el modelo y genera el `submission.csv` de **tu submission final** | ❌ apuntarlo a la final (#44 u otra) |
| Semillas fijas y rutas relativas | ✅ semillas por miembro; lee de `/kaggle/input` |
| Debe poder correr en Kaggle o Colab | ⚠️ clona `RAMA = "feat/angelo"` → cambiar a `"main"` |
| **Dejarlo con las salidas guardadas** | ❌ las 7 celdas no tienen salidas |

- [ ] Configuración de la final: miembros, semillas y pesos de la mezcla.
- [ ] `RAMA = "main"`.
- [ ] En Kaggle, **activar Internet**: las ResNet y el EDSR descargan pesos públicos (`torch.hub` / torchvision).
- [ ] Correrlo entero con GPU y guardarlo **con las salidas**.
- [ ] Si no termina antes de ~23:00: subirlo igual con la configuración correcta y las salidas que tenga, y decir en el README cuánto tarda y dónde está registrado el resultado. Mejor un notebook correcto e incompleto que uno de la #9.

## 4. Coherencia entre notebook, pesos y producto

Las bases (7d) piden que **el producto use el mismo modelo con el que compitieron**. La guía pide que `app/` cargue **esos mismos pesos**.

- Hoy `app/nucleo.py` carga `models/f_t3c_s0..4.pt` (miembro t3c) y el notebook guarda `nb_<miembro>_s*.pt`. Con los nombres distintos no se ve la relación.
- [ ] Elegir una de dos:
  - **(a)** Poner en el producto los pesos de la final (más trabajo; hay que tocar `app/nucleo.py` y volver a correr `python -m pytest tests/ -m "not lenta"`).
  - **(b)** Mantener t3c y dejar escrito que es miembro del ensamble final (#31 → #37 → #44), qué archivo del notebook genera cada peso que carga `app/` y por qué se usa un solo miembro (latencia en CPU). Confirmar que t3c (o `t3c_lc4`) **sí** está en la final.
- La organización autorizó por escrito partir de pesos públicos preentrenados (WhatsApp, 7-dic ~18:20; registrado en `docs/modelo/registor.md` de `feat/mau-sophi`). Ponerlo en el reporte para que el jurado no lo lea como falta a la regla 7d.

## 5. Textos que cambian según la final (README y reporte)

| Archivo y línea | Hoy dice | Cambiar a |
|---|---|---|
| `REPORTE_PRODUCTO.md:15` (Arquitectura) | U-Net residual… miembro t3c del ensamble #24 | Ensamble final (U-Net, U-Net con codificador ResNet, EDSR preentrenada y núcleos lineales) + qué usa el producto |
| `REPORTE_PRODUCTO.md:16` (Parámetros / tamaño) | 3 753 358 por semilla · 5 semillas · ~72 MB | Tamaño del ensamble final y del modelo del producto |
| `REPORTE_PRODUCTO.md:17` (Score LB público) | 0.52100 para el ensamble #24 | Score de la final (0.52455 si es la #44) |
| `REPORTE_PRODUCTO.md:18` (Validación local) | t3c, una semilla: F2 0.4717, F3 0.4766 | Validación de la final (F1/F2/F3 con 24 h de separación) |
| `REPORTE_PRODUCTO.md` §1 (párrafo de arriba) | Describe solo t3c | Describir la mezcla y la autorización de pesos públicos |
| `REPORTE_PRODUCTO.md:58` (§6) | «no los 16 modelos del #24» | Según lo elegido en §4 |
| `README.md:10` | «miembro t3c del ensamble #24» | Ensamble final |
| `README.md:129` (Límites) | «El ensamble completo tiene 16 modelos…» | Según la final |
| `README.md:180` (tabla de estado) | `[POR COMPLETAR: actualizarlo a la submission final de Kaggle]` | Estado real del notebook |

Los números de línea son los de `main` al 8-dic ~19:00. Si alguien edita antes, búscalos por el texto.

No toques el `[POR COMPLETAR: enlace]` del video (`README.md:6`, `REPORTE_PRODUCTO.md:5`): lo pone el equipo cuando el video esté subido.

## 6. Si unes `feat/mau-sophi` a `main`

Simulado con `git merge-tree` (sin tocar nada): **choca en 6 archivos**:

- `.gitignore`
- `CLAUDE.md`
- `Dockerfile`
- `app/salidas/aviso_2024-07-15.json`
- `docs/producto/acceptance.md`
- `tests/test_aceptacion.py`

Tu rama también cambia `app/avisos.py`, `app/nucleo.py`, `app/producto.py`, `app/reglas.py` y agrega `app/confianza.py`. Después de unirla:

- [ ] `python -m pytest tests/ -q -m "not lenta"`: hoy pasan 28.
- [ ] Levantar el producto con el «Inicio rápido» del README (Docker o Python 3.10) y abrir `/`, `/parte`, `/mi-zona` y `/mapa`. La prueba de referencia está en `experiments/logs/entrega_clon_limpio.txt`.
- [ ] No subir `data/`, CSV, `.env`, videos ni pesos de experimentos. **Ojo:** el `.gitignore` de `main` excluye `data/` y los CSV, pero **no** los `.pt` de experimentos en `models/` ni `prototipo/pitch_final_5min.mp4` (269 MB; GitHub rechaza más de 100 MB). Nada de `git add .`: agrega los pesos de la final uno por uno.

## 7. Orden sugerido

1. Marcar las finales en Kaggle (§1).
2. Lanzar ya el notebook en Kaggle con GPU (§3): corre mientras haces lo demás.
3. Subir código, pesos y receta de la final (§2).
4. Decidir §4 y actualizar los textos (§5).
5. Unir y probar (§6) antes de las ~23:00, para dejar margen al formulario.
