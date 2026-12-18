# Prueba por horizonte (protocolo fijado antes; datos del domingo)

747 pares (domingo → día objetivo). Validación hacia delante por mes desde ene-2025.

## Global

| Modelo | Brier con laterales | RPS | Dirección con laterales | Dirección días fuertes |
|---|---|---|---|---|
| base | 0.4247 | 0.1214 | 142/296 (48.0 %) | 58/123 (47.2 %) |
| referencia VIX + calendario | 0.4054 | 0.1189 | 192/355 (54.1 %) | 66/135 (48.9 %) |
| logística VIX + crédito + calendario | 0.4169 | 0.1212 | 192/355 (54.1 %) | 65/135 (48.1 %) |
| boosting con todo | 0.4014 | 0.1173 | 187/355 (52.7 %) | 75/135 (55.6 %) |
| combinado | 0.4002 | 0.1172 | 186/355 (52.4 %) | 67/135 (49.6 %) |

## Por horizonte (RPS · dirección con laterales)

| Modelo | h1 (lunes) | h2 | h3 | h4 | h5 |
|---|---|---|---|---|---|
| base | 0.1369 · 50.0 % | 0.1136 · 46.7 % | 0.0901 · 41.7 % | 0.125 · 51.6 % | 0.1465 · 50.0 % |
| referencia VIX + calendario | 0.1251 · 56.4 % | 0.1168 · 47.2 % | 0.0846 · 69.0 % | 0.1326 · 37.8 % | 0.1401 · 61.7 % |
| logística VIX + crédito + calendario | 0.1237 · 64.1 % | 0.121 · 51.4 % | 0.0866 · 62.0 % | 0.1343 · 36.5 % | 0.1459 · 56.7 % |
| boosting con todo | 0.1251 · 53.8 % | 0.1117 · 38.9 % | 0.0906 · 62.0 % | 0.1244 · 51.4 % | 0.139 · 58.3 % |
| combinado | 0.1226 · 57.7 % | 0.1144 · 38.9 % | 0.087 · 62.0 % | 0.1273 · 40.5 % | 0.1394 · 65.0 % |

## Bootstrap por semanas (diferencia media e IC 90 %; negativo = mejor que la referencia VIX + calendario)

| Modelo | RPS − ref | Brier lat − ref | aporta (global) | aporta por h (1–5) |
|---|---|---|---|---|
| base | 0.0024 [-0.0001, 0.005] | 0.0192 [0.0055, 0.0341] | no | no no no sí no |
| logística VIX + crédito + calendario | 0.0023 [0.0004, 0.0042] | 0.0115 [0.0022, 0.0222] | no | no no no no no |
| boosting con todo | -0.0017 [-0.0047, 0.0012] | -0.0041 [-0.0151, 0.0073] | no | no no no sí no |
| combinado | -0.0017 [-0.0038, 0.0002] | -0.0053 [-0.013, 0.0023] | no | no no no sí no |

## Lado: dirección − «siempre sube» (IC 90 %, por semanas)

| Modelo | diferencia | ¿aporta? |
|---|---|---|
| referencia VIX + calendario | 0.0085 [-0.038, 0.0531] | no |
| logística VIX + crédito + calendario | 0.0085 [-0.0441, 0.0585] | no |
| boosting con todo | -0.0056 [-0.0639, 0.0444] | no |
| combinado | -0.0085 [-0.0583, 0.0384] | no |

| Lado por h (combinado) | h1 | h2 | h3 | h4 | h5 |
|---|---|---|---|---|---|
| diferencia [IC] | 0.0641 [-0.0519, 0.1875] | -0.1111 [-0.2572, 0.0286] | -0.0423 [-0.0845, -0.0127] | -0.0405 [-0.1843, 0.0964] | 0.1 [0.0, 0.1887] |
| referencia [IC] | 0.0513 [-0.039, 0.1447] | -0.0278 [-0.1507, 0.0921] | 0.0282 [0.0, 0.0625] | -0.0676 [-0.1806, 0.0405] | 0.0667 [-0.0175, 0.1552] |
