# X1 · Explicabilidad del modelo

## 1. Ridge: cuánto confía en el GFS
Mapa `figs/x1/ridge_confianza_gfs.png`. Valor ≈ 1: el WRF sigue al GFS de la misma variable; ≈ 0: el GFS propio no explica el píxel y pesan otras variables/lags o la media local (relieve).

|            |   cresta |   ladera |   valle |
|:-----------|---------:|---------:|--------:|
| (9, 'RH')  |    0.517 |    0.506 |   0.482 |
| (9, 'T')   |    0.721 |    0.738 |   0.722 |
| (9, 'U')   |    0.353 |    0.382 |   0.192 |
| (9, 'V')   |    0.227 |    0.254 |   0.149 |
| (21, 'RH') |    0.809 |    0.811 |   0.839 |
| (21, 'T')  |    0.692 |    0.648 |   0.56  |
| (21, 'U')  |    0.421 |    0.471 |   0.357 |
| (21, 'V')  |    0.216 |    0.262 |   0.183 |
