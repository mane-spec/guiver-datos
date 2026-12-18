# Motor en dos pasos y HY en cuatro casos

Entrena 2023-12-27→2025-12-31 (505 días); mide 2026-01-02→2026-12-16 (241 días, fuera de muestra). Base del entrenamiento [11.3, 77.6, 11.1].

## HY en cuatro casos (5 sesiones hasta la víspera; todo el periodo)

| Caso | n | on % | neu % | off % | días que suben | bajan | planos |
|---|---|---|---|---|---|---|---|
| ampliación mala | 84 | 23.8 | 57.1 | 19.0 | 38 | 32 | 14 |
| ampliación benigna | 6 | 16.7 | 50.0 | 33.3 | 3 | 3 | 0 |
| estrechamiento bueno | 140 | 9.3 | 84.3 | 6.4 | 48 | 37 | 55 |
| estrechamiento malo | 16 | 6.2 | 68.8 | 25.0 | 8 | 7 | 1 |
| sin cambio claro | 500 | 10.2 | 77.6 | 12.2 | 183 | 156 | 161 |

## 2026 fuera de muestra (más bajo = mejor en Brier y RPS)

| Modelo | Brier con laterales | RPS | Dirección con laterales | Dirección días fuertes |
|---|---|---|---|---|
| dos_pasos | 0.3936 | 0.1167 | 101/185 (54.6 %) | 35/65 (53.8 %) |
| base_fija_train | 0.4122 | 0.1188 | 94/185 (50.8 %) | 29/65 (44.6 %) |
| motor_aprox | 0.4085 | 0.1182 | 46/90 (51.1 %) | 17/35 (48.6 %) |
| uniforme | 0.4799 | 0.1301 | 0/0 (None %) | 0/0 (None %) |

## ¿Distingue? 2026 por terciles

| Tercil de P(movimiento) | n | on % | neu % | off % |
|---|---|---|---|---|
| bajo | 80 | 5.0 | 87.5 | 7.5 |
| medio | 80 | 11.2 | 66.2 | 22.5 |
| alto | 81 | 19.8 | 65.4 | 14.8 |

| Tercil de P(sube) | n | días que suben | bajan | planos |
|---|---|---|---|---|
| más bajista | 80 | 25 | 33 | 22 |
| medio | 80 | 28 | 33 | 19 |
| más alcista | 81 | 41 | 25 | 15 |

## Coeficientes (variables estandarizadas)

| Variable | movimiento | lado (sube) |
|---|---|---|
| const | -1.421 | 0.208 |
| vix_log | 0.838 | 0.315 |
| vix_5d | 0.08 | -0.072 |
| hy_amp_mala | 0.139 | -0.056 |
| hy_amp_benigna | 0.048 | -0.103 |
| hy_est_bueno | -0.19 | -0.025 |
| hy_est_malo | 0.038 | 0.119 |
| sofr_iorb_pb | -0.149 | -0.124 |
| d2y_5d_pb | -0.138 | -0.199 |
| spx_previo | 0.044 | 0.125 |
| spx_previo_abs | -0.38 | -0.151 |
| previo_on | -0.069 | 0.119 |
| previo_off | -0.016 | 0.187 |
| viernes | 0.217 | 0.192 |
| lunes | 0.159 | 0.008 |
| inicio_mes | 0.228 | -0.215 |
| fin_mes | -0.004 | -0.311 |
