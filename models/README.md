# models/

Pesos que usa el producto y otros pesos del equipo.

**Usa el producto (no mover):**
- `f_rht_s0.pt` … `f_rht_s4.pt`: miembro **rht** (U-Net, RH y T) de las finales #44 y #45, 5 semillas (~15 MB cada una).
- `f_vesp_s0.pt` … `f_vesp_s4.pt`: miembro **vesp** (U-Net, U y V) de las finales #44 y #45, 5 semillas.
- `t3c_contexto.npz`: medias, desviaciones y límites del train, sin filas de entrenamiento (0.01 MB). Sirve para t3c, rht y vesp (misma receta). Lo genera `app/congelar_contexto.py`.

Los carga `app/nucleo.py`. Son de una corrida con la misma receta, data y semillas que los miembros de la mezcla, no los mismos bits: ver `experiments/logs/nucleo_verificar_final_rht_vesp.txt`. Para reentrenarlos: `train/submission_notebook.ipynb`, paso 3.

**Otros pesos del equipo:**
- `f_t3c_s0..4.pt`: t3c (peso 0 en las finales). Queda como referencia de la puerta de equivalencia (`python app/nucleo.py --verificar`).
- `t3a_final_s0..4.pt`: otro miembro de submissions anteriores.

Los pesos de los demás miembros de la final suman varios GB y no se versionan (`.gitignore`: `models/*`). Su receta está en `docs/modelo/RECETAS_FINAL_45.md`.
