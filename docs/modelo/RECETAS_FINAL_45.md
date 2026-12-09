# Recetas de los miembros de la submission #45

Generado con `python experiments/recetas_final.py 45`. Pesos: mezcla global por variable (`submissions/sub_45_mezcla_global.json`, CV 0.5128). Argumentos: diferencias con la receta de t3c (`--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo`), leídas del log de entrenamiento del miembro. Todos se entrenan con `experiments/m7_unet_residual.py --final` salvo los núcleos lineales `nh24*` (`experiments/m12_nucleo_horas24.py`, CPU).

| Miembro | RH | T | U | V | Test | Log | Diferencias con t3c |
|---|---|---|---|---|---|---|---|
| `t3c` | · | · | · | · | `oof/t3c_10s_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `b3` | 0.010 | · | · | · | `oof/b3_10s_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `u3` | · | · | · | · | `oof/u3_10s_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `u2` | · | · | · | · | `oof/u2_10s_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `vesp` | · | · | 0.200 | 0.092 | `oof/vesp_10s_uv_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `rht` | 0.267 | 0.099 | · | · | `oof/rht_10s_only_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `fno` | · | · | · | 0.004 | `oof/fno_v1_10s_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `fno_u2` | · | · | · | · | `oof/fno_u2_10s_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `fno_u2w` | 0.094 | 0.096 | · | · | `oof/fno_u2w_10s_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `fno_an` | · | · | 0.016 | · | `oof/fno_an_fin_test.npz` | `fno_an_fin_log.txt` | feats=gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo, ridge_in=True, epocas=30, sobre=ridge, static=0, gfs17=0, fno=32,12,10,4 |
| `lc4` | 0.118 | 0.097 | · | · | `oof/t3c_lc4_fin_test.npz` | `t3c_lc4_fin_s59_log.txt` | feats=gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo, lc=4 |
| `vesp_lc4` | · | · | 0.069 | · | `oof/vesp_lc4_fin_test_m.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `an_lc4` | · | 0.040 | · | · | `oof/an_lc4_fin_test.npz` | `an_lc4_fin_log.txt` | feats=gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo, ridge_in=True, sobre=ridge, lc=4 |
| `nh24w` | · | · | · | · | `oof/nh24w25_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `nh24vw` | · | · | 0.112 | 0.168 | `oof/nh24vw_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `nh24k6w` | 0.072 | 0.006 | 0.133 | 0.068 | `oof/nh24k6w_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `nhw_lc4_sn` | 0.044 | 0.168 | · | · | `oof/nhw_lc4_sn_fin_test.npz` | `nhw_lc4_sn_fin_s59_log.txt` | feats=gfs_ventana,hora, ridge_in=True, coords=False, sobre=ridge, static=0, lc=4 |
| `t3sn` | 0.159 | · | · | · | `oof/t3sn_10s_fin_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `rn34` | · | 0.125 | 0.114 | 0.010 | `oof/k_rn34_sn_fin_test.npz` | `—` | sin log de m7 (ver `docs/modelo/registor.md`) |
| `rn18` | 0.227 | · | · | 0.185 | `oof/rn18_sn_fin_test.npz` | `rn18_sn_fin_log.txt` | feats=gfs_ventana,hora, coords=False, resnet=18, static=0 |
| `sr_edsr` | · | · | · | · | `oof/sr_edsr_fin_test.npz` | `sr_edsr_fin_s0_log.txt` | feats=gfs_ventana,hora, coords=False, sr=edsr, static=0 |
| `sr_edsr30` | · | · | 0.020 | 0.012 | `oof/sr_edsr30_fin_test.npz` | `sr_edsr30_fin_s0_log.txt` | feats=gfs_ventana,hora, coords=False, epocas=30, sr=edsr, static=0 |
| `sr_le330` | · | · | 0.088 | 0.092 | `oof/sr_le330_fin_test.npz` | `sr_le330_fin_s0_log.txt` | feats=gfs_ventana,hora, coords=False, epocas=30, sr=edsr, lr_enc=0.3, static=0 |
| `sr_le340` | · | 0.241 | 0.089 | 0.138 | `oof/sr_le340_fin_test.npz` | `sr_le340_fin_s0_log.txt` | feats=gfs_ventana,hora, coords=False, epocas=40, sr=edsr, lr_enc=0.3, static=0 |
| `sr_le330dem` | 0.009 | 0.127 | 0.159 | 0.232 | `oof/sr_le330dem_fin_test.npz` | `sr_le330dem_fin_s0_log.txt` | feats=gfs_ventana,dem,hora, coords=False, epocas=30, sr=edsr, lr_enc=0.3, static=0 |
