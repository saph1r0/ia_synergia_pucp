# models/

Pesos que usa el producto y otros pesos del equipo.

**Usa el producto (no mover):**
- `f_t3c_s0.pt` … `f_t3c_s4.pt`: miembro t3c del ensamble #24, 5 semillas (~14 MB cada una). Los carga `app/nucleo.py`.
- `t3c_contexto.npz`: medias, desviaciones y límites del train, sin filas de entrenamiento (0.01 MB). Lo genera `app/congelar_contexto.py`.

**Otros pesos del equipo (no usados por el producto):**
- `f_rht_s0..4.pt`, `f_vesp_s0..4.pt`, `t3a_final_s0..4.pt`: otros miembros de las submissions. Suman ~205 MB. Su historia está en `docs/modelo/`.

Los pesos pesan más de 100 MB en total. Para subirlos a GitHub hay que usar un Release o Hugging Face con enlace (CLAUDE.md §4). Ver `docs/modelo/plan_sub7.md` (sección de poda).
