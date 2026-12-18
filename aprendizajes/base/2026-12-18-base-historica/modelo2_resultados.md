# Búsqueda del mejor modelo (validación hacia delante, mes a mes desde ene-2025)

750 días con datos. Cada mes se predice con un modelo entrenado solo con los días anteriores.

| Modelo | Brier con laterales | Brier | RPS | Dirección con laterales | Dirección días fuertes | media on/off |
|---|---|---|---|---|---|---|
| base (frecuencia pasada) | 0.4254 | 0.4449 | 0.1215 | 142/296 (48.0 %) | 58/123 (47.2 %) | [11.0, 11.3] |
| logística 2 pasos · solo VIX | 0.3957 | 0.4208 | 0.1179 | 196/355 (55.2 %) | 69/135 (51.1 %) | [15.9, 9.3] |
| logística 2 pasos · v1 (la de antes) | 0.399 | 0.4231 | 0.118 | 196/355 (55.2 %) | 75/135 (55.6 %) | [14.9, 11.1] |
| logística 2 pasos · VIX + crédito + calendario | 0.3982 | 0.419 | 0.1184 | 208/355 (58.6 %) | 75/135 (55.6 %) | [15.4, 9.7] |
| logística 2 pasos · todo | 0.3986 | 0.4284 | 0.1191 | 188/355 (53.0 %) | 76/135 (56.3 %) | [15.5, 12.2] |
| boosting 2 pasos · todo | 0.4047 | 0.4326 | 0.1178 | 190/355 (53.5 %) | 75/135 (55.6 %) | [14.7, 11.1] |
| logística 3 clases · todo | 0.4112 | 0.4454 | 0.1239 | 194/355 (54.6 %) | 82/135 (60.7 %) | [15.8, 12.8] |

## Por año (Brier con laterales · dirección con laterales)

| Modelo | 2025 | 2026 |
|---|---|---|
| base (frecuencia pasada) | 0.4406 · 45.2 % | 0.4096 · 50.0 % |
| logística 2 pasos · solo VIX | 0.4034 · 55.9 % | 0.3876 · 54.6 % |
| logística 2 pasos · v1 (la de antes) | 0.4075 · 56.5 % | 0.3902 · 54.1 % |
| logística 2 pasos · VIX + crédito + calendario | 0.4034 · 58.8 % | 0.3929 · 58.4 % |
| logística 2 pasos · todo | 0.4098 · 52.4 % | 0.3869 · 53.5 % |
| boosting 2 pasos · todo | 0.4083 · 55.9 % | 0.4011 · 51.4 % |
| logística 3 clases · todo | 0.4251 · 51.2 % | 0.3967 · 57.8 % |

## Mejor por Brier con laterales: logística 2 pasos · solo VIX

| Tercil de P(movimiento) | n | on % | neu % | off % |
|---|---|---|---|---|
| bajo | 163 | 4.3 | 88.3 | 7.4 |
| medio | 163 | 12.9 | 71.2 | 16.0 |
| alto | 165 | 23.0 | 58.2 | 18.8 |

| Tercil de inclinación alcista | n | suben | bajan | planos |
|---|---|---|---|---|
| bajo | 163 | 50 | 60 | 53 |
| medio | 163 | 57 | 48 | 58 |
| alto | 165 | 82 | 58 | 25 |

## Variables que más pesan (logística «todo», entrenada hasta dic-2025, estandarizadas)

| Movimiento | coef | | Lado (sube) | coef |
|---|---|---|---|---|
| vix_pctl_1a | 0.5 | | vix_log | 0.393 |
| spx_previo_abs | -0.392 | | fin_mes | -0.31 |
| spx_5d | -0.263 | | d2y_5d | -0.24 |
| vix_log | 0.251 | | spx_5d | -0.222 |
| inicio_mes | 0.246 | | tga_4s_bn | 0.221 |
| viernes | 0.21 | | inicio_mes | -0.216 |
| rrp_log | -0.188 | | viernes | 0.187 |
| lunes | 0.162 | | vix_5d | -0.179 |
| tga_4s_bn | -0.149 | | hy_oas_5d | -0.169 |
| sofr_iorb_pb | -0.145 | | previo_off | 0.165 |
| rv10 | 0.139 | | spx_previo | 0.122 |
| hy_oas_5d | 0.121 | | sofr_iorb_pb | -0.116 |
