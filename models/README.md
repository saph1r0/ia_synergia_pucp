# models/

Pesos del modelo vigente: los mismos que generaron la submission de Kaggle y que carga el producto.
Solo pesos (`state_dict`), sin estado del optimizador.

## Submission #3 · LB público 0.48164 (modelo vigente)

| Archivo | Contenido |
|---|---|
| `t3a_final_s0.pt` … `t3a_final_s4.pt` | U-Net residual, 5 semillas (0–4), 12.8 MB cada una (64 MB en total) |

- **Qué predice:** corrección sobre el GFS(t) interpolado a 3 km (`--sobre gfs`); la predicción final es el
  promedio de las 5 semillas, con recorte físico.
- **Entradas:** GFS t−2..t+2, altura, sen/cos de la hora, 8 descriptores del DEM, viento–relieve, abrigo,
  coordenadas, predicción del ridge con recencia (vida media 30 días) y mapa aprendido de 8 canales.
- **Entrenamiento:** todo el train (18 feb – 30 jun 2024, 24 horas por día), EMA 0.999, 30 épocas, AdamW.
- **Validación (F2 y F3, 5 semillas):** 0.4802 y 0.4742.
- **Cómo regenerarlos:**
  ```bash
  python experiments/m2_ridge_oof.py --todas-horas --vida-media 30
  python experiments/m7_unet_residual.py --sobre gfs --static 8 --ridge-in --ridge oof/ridge_M1w_24h.npz \
      --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 30 \
      --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo \
      --folds "" --final --semillas 0,1,2,3,4 --nombre t3a_final
  ```

Detalle de experimentos y decisiones: `experiments/registor.md`.
