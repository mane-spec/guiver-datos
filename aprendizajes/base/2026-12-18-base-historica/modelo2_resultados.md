# Búsqueda del mejor modelo (validación hacia delante, mes a mes desde ene-2025)

750 días con datos. Cada mes se predice con un modelo entrenado solo con los días anteriores.

| Modelo | Brier con laterales | Brier | RPS | Dirección con laterales | Dirección días fuertes | media on/off |
|---|---|---|---|---|---|---|
| base (frecuencia pasada) | 0.4254 | 0.4449 | 0.1215 | 142/296 (48.0 %) | 58/123 (47.2 %) | [11.0, 11.3] |
| logística 2 pasos · solo VIX | 0.3971 | 0.4212 | 0.1182 | 192/355 (54.1 %) | 70/135 (51.9 %) | [15.7, 9.2] |
| logística 2 pasos · v1 (la de antes) | 0.399 | 0.4231 | 0.118 | 196/355 (55.2 %) | 75/135 (55.6 %) | [14.9, 11.1] |
| logística 2 pasos · VIX + crédito + calendario | 0.3994 | 0.4187 | 0.1186 | 208/355 (58.6 %) | 77/135 (57.0 %) | [15.1, 9.5] |
| logística 2 pasos · todo | 0.4067 | 0.4303 | 0.1206 | 186/355 (52.4 %) | 75/135 (55.6 %) | [15.0, 11.7] |
| boosting 2 pasos · todo | 0.398 | 0.4256 | 0.1162 | 203/355 (57.2 %) | 85/135 (63.0 %) | [15.0, 11.2] |
| logística 3 clases · todo | 0.418 | 0.445 | 0.1249 | 184/355 (51.8 %) | 78/135 (57.8 %) | [13.6, 13.7] |

## Por año (Brier con laterales · dirección con laterales)

| Modelo | 2025 | 2026 |
|---|---|---|
| base (frecuencia pasada) | 0.4406 · 45.2 % | 0.4096 · 50.0 % |
| logística 2 pasos · solo VIX | 0.4058 · 56.5 % | 0.388 · 51.9 % |
| logística 2 pasos · v1 (la de antes) | 0.4075 · 56.5 % | 0.3902 · 54.1 % |
| logística 2 pasos · VIX + crédito + calendario | 0.4055 · 60.0 % | 0.3931 · 57.3 % |
| logística 2 pasos · todo | 0.4198 · 51.8 % | 0.3931 · 53.0 % |
| boosting 2 pasos · todo | 0.3994 · 58.8 % | 0.3965 · 55.7 % |
| logística 3 clases · todo | 0.4361 · 50.6 % | 0.3993 · 53.0 % |

## Mejor por Brier con laterales: logística 2 pasos · solo VIX

| Tercil de P(movimiento) | n | on % | neu % | off % |
|---|---|---|---|---|
| bajo | 163 | 4.3 | 88.3 | 7.4 |
| medio | 163 | 12.3 | 71.8 | 16.0 |
| alto | 165 | 23.6 | 57.6 | 18.8 |

| Tercil de inclinación alcista | n | suben | bajan | planos |
|---|---|---|---|---|
| bajo | 163 | 51 | 63 | 49 |
| medio | 163 | 56 | 45 | 62 |
| alto | 165 | 82 | 58 | 25 |

## Variables que más pesan (logística «todo», entrenada hasta dic-2025, estandarizadas)

| Movimiento | coef | | Lado (sube) | coef |
|---|---|---|---|---|
| vix_pctl_1a | 0.472 | | vix_log | 0.358 |
| spx_previo_abs | -0.394 | | fin_mes | -0.312 |
| spx_5d | -0.288 | | d2y_5d | -0.291 |
| d10y_5d | -0.263 | | tga_4s_bn | 0.241 |
| inicio_mes | 0.216 | | spx_5d | -0.222 |
| viernes | 0.213 | | inicio_mes | -0.222 |
| vix_term | 0.203 | | viernes | 0.197 |
| rv10 | 0.185 | | vix_5d | -0.176 |
| lunes | 0.174 | | previo_off | 0.155 |
| wti_5d | 0.16 | | wti_5d | 0.136 |
| vix_log | 0.152 | | stlfsi | 0.131 |
| previo_on | -0.12 | | spx_previo | 0.124 |
