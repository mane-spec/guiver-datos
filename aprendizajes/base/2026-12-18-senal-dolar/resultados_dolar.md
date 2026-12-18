# Señal propia del dólar (paso 9) — resultados

Generado por senal_dolar.py (protocolo y criterio en su docstring). Clases: USD fuerte / lateral USD / plano / lateral contra USD / USD débil.
Descarga: {"DGS2": 5493, "DEXUSEU": 5498, "DEXUSUK": 5498, "DFEDTARU": 6576, "DFEDTAR": 1445, "ECBDFR": 8021, "DE2Y_bundesbank": 5582, "EA2Y_bce": 5613, "BOE_bank_rate": 5550, "UK2Y_boe": 12124, "descargado_utc": "2026-12-18T16:01:50"}

## corte jueves

- EURUSD: U = 1.3, 4996 días (2007-01-02 → 2026-12-11), reparto 2007–2015 [10.7, 27.4, 22.5, 30.1, 9.4]
- GBPUSD: U = 1.259, 4996 días (2007-01-02 → 2026-12-11), reparto 2007–2015 [11.1, 27.6, 21.7, 30.6, 8.9]

**Principal 1 (día, B, reentreno anual, dos pares, frente a la frecuencia por día de la semana):** RPS 0.16024 frente a 0.15978 (0.29 %), Δ IC 95 % [0.00046, 9e-05, 0.00084] → **NO VALE (la mejora plausible es menor que el mínimo útil)**
**Principal 2 (semana viernes→viernes, B, reentreno anual, dos pares):** acierto 50.1 % en 1145 semanas, Δ frente al 50 % IC 95 % [0.1, -2.8, 3.3] pts → **NO CONCLUYENTE** (inercia de la semana previa 47.5 %, carry 50.5 %)

| variante (reentreno anual) | Δ RPS [IC 90 %] | Δ % | Δ Brier día fuerte | signo diario | lado días fuertes − 50 | semana acierto | semana − 50 [IC 90] | EURUSD Δ RPS | GBPUSD Δ RPS | sin extremos |
|---|---|---|---|---|---|---|---|---|---|---|
| A_tipos | [0.00024, 6e-05, 0.00043] | 0.15 | [-0.00011, -0.0007, 0.00042] | 49.9 | 52.8 → [2.8, -0.1, 5.7] | 49.7 | [-0.3, -3.1, 2.4] | [0.0002, -6e-05, 0.00048] | [0.00028, 5e-05, 0.00056] | [0.00022, 4e-05, 0.00041] |
| B_tipos_bancos | [0.00046, 0.00015, 0.00077] | 0.29 | [-3e-05, -0.00077, 0.00068] | 50.5 | 51.2 → [1.2, -1.2, 3.7] | 50.1 | [0.1, -2.4, 2.8] | [0.0005, 5e-05, 0.00097] | [0.00041, 0.00014, 0.00071] | [0.00044, 0.00013, 0.00075] |
| C_B_inercia | [0.00046, 0.0001, 0.00084] | 0.29 | [-0.00049, -0.00159, 0.0006] | 50.6 | 51.7 → [1.7, -0.8, 4.4] | 52.1 | [2.1, 0.1, 4.1] | [0.00053, 0.0, 0.00109] | [0.0004, 9e-05, 0.00074] | [0.00045, 9e-05, 0.00082] |
| solo_inercia | [7e-05, -2e-05, 0.00017] | 0.05 | [-0.00026, -0.00067, 0.00013] | 49.7 | 51.5 → [1.5, -1.6, 4.5] | 49.3 | [-0.7, -3.0, 1.7] | [8e-05, -3e-05, 0.0002] | [6e-05, -5e-05, 0.00017] | [8e-05, -1e-05, 0.00017] |

B por tramos (Δ RPS): {'2016-2019': [0.00067, 3e-05, 0.00141], '2020-2022': [0.00059, 6e-05, 0.00112], '2023-2026': [0.00014, -0.00018, 0.00048]}
B calibración P(USD fuerte) prevista→real por quintiles: [[6.9, 8.5], [8.4, 9.1], [9.3, 9.0], [10.5, 9.7], [12.4, 10.5]]
B calibración P(USD débil): [[6.0, 7.2], [7.4, 8.9], [8.4, 8.3], [9.6, 8.9], [12.2, 10.5]]
B congelado 2007–2015 → 2016–2026: {'dRPS_IC90': [0.00059, 0.0002, 0.00102], 'coef_USD_debil_menos_USD_fuerte': {'spread_z1a': 0.128, 'd5': 0.03, 'd20': -0.29, 'd60': -0.01, 'oficial_dif': 0.077, 'ciclo_rel': -0.076, 'camino_rel': -0.023}}
Coeficientes semanales (P(par sube), estandarizados): {'spread_z1a': 0.072, 'd5': -0.061, 'd20': -0.017, 'd60': -0.033, 'oficial_dif': 0.049, 'ciclo_rel': -0.07, 'camino_rel': -0.073}
Clases por quintil de d20 (q1 = el diferencial a favor de EE. UU. cae más): {'2007-2015': {'q1': [10.6, 27.0, 21.2, 29.0, 12.3], 'q2': [10.1, 26.4, 21.9, 33.2, 8.4], 'q3': [9.1, 26.9, 24.7, 30.9, 8.3], 'q4': [11.3, 29.9, 19.5, 29.7, 9.6], 'q5': [13.3, 27.3, 23.4, 28.9, 7.1]}, '2016-2026': {'q1': [10.5, 30.0, 21.2, 27.8, 10.5], 'q2': [9.4, 29.7, 23.3, 29.8, 7.8], 'q3': [7.6, 28.7, 23.2, 31.9, 8.6], 'q4': [9.7, 28.4, 22.7, 30.9, 8.3], 'q5': [9.7, 30.0, 23.4, 28.2, 8.6]}}

## corte viernes

- EURUSD: U = 1.3, 4996 días (2007-01-02 → 2026-12-11), reparto 2007–2015 [10.7, 27.4, 22.5, 30.1, 9.4]
- GBPUSD: U = 1.259, 4996 días (2007-01-02 → 2026-12-11), reparto 2007–2015 [11.1, 27.6, 21.7, 30.6, 8.9]

**Principal 1 (día, B, reentreno anual, dos pares, frente a la frecuencia por día de la semana):** RPS 0.16019 frente a 0.15978 (0.26 %), Δ IC 95 % [0.00041, 2e-05, 0.00085] → **NO VALE (la mejora plausible es menor que el mínimo útil)**
**Principal 2 (semana viernes→viernes, B, reentreno anual, dos pares):** acierto 50.2 % en 1145 semanas, Δ frente al 50 % IC 95 % [0.2, -2.1, 2.7] pts → **NO VALE (la mejora plausible es menor que el mínimo útil)** (inercia de la semana previa 47.5 %, carry 50.4 %)

| variante (reentreno anual) | Δ RPS [IC 90 %] | Δ % | Δ Brier día fuerte | signo diario | lado días fuertes − 50 | semana acierto | semana − 50 [IC 90] | EURUSD Δ RPS | GBPUSD Δ RPS | sin extremos |
|---|---|---|---|---|---|---|---|---|---|---|
| A_tipos | [0.00015, -2e-05, 0.00033] | 0.09 | [-4e-05, -0.00068, 0.00058] | 50.4 | 53.2 → [3.2, 0.4, 6.0] | 49.8 | [-0.2, -2.7, 2.1] | [0.00012, -9e-05, 0.00034] | [0.00018, -7e-05, 0.00047] | [0.00014, -3e-05, 0.00032] |
| B_tipos_bancos | [0.00041, 8e-05, 0.00079] | 0.26 | [9e-05, -0.00073, 0.0009] | 50.4 | 52.1 → [2.1, -0.6, 5.0] | 50.2 | [0.2, -1.8, 2.2] | [0.00047, 5e-05, 0.00096] | [0.00035, 4e-05, 0.00071] | [0.0004, 7e-05, 0.00076] |
| C_B_inercia | [0.00041, 3e-05, 0.00084] | 0.26 | [-0.00032, -0.00152, 0.00089] | 50.6 | 52.0 → [2.0, -0.6, 4.8] | 52.3 | [2.3, -0.1, 4.8] | [0.00048, -2e-05, 0.00106] | [0.00035, -2e-05, 0.00074] | [0.0004, 1e-05, 0.00083] |
| solo_inercia | [7e-05, -2e-05, 0.00017] | 0.05 | [-0.00026, -0.00067, 0.00013] | 49.7 | 51.5 → [1.5, -1.6, 4.5] | 49.3 | [-0.7, -3.0, 1.7] | [8e-05, -3e-05, 0.0002] | [6e-05, -5e-05, 0.00017] | [8e-05, -1e-05, 0.00017] |

B por tramos (Δ RPS): {'2016-2019': [0.00069, -9e-05, 0.00156], '2020-2022': [0.00048, -3e-05, 0.00097], '2023-2026': [9e-05, -0.0002, 0.00039]}
B calibración P(USD fuerte) prevista→real por quintiles: [[6.9, 8.6], [8.3, 9.7], [9.2, 8.3], [10.4, 9.0], [12.1, 11.2]]
B calibración P(USD débil): [[6.0, 7.5], [7.5, 9.2], [8.5, 7.5], [9.7, 8.4], [12.2, 11.1]]
B congelado 2007–2015 → 2016–2026: {'dRPS_IC90': [0.00059, 0.00017, 0.00108], 'coef_USD_debil_menos_USD_fuerte': {'spread_z1a': 0.068, 'd5': 0.047, 'd20': -0.209, 'd60': -0.023, 'oficial_dif': 0.103, 'ciclo_rel': -0.06, 'camino_rel': -0.008}}
Coeficientes semanales (P(par sube), estandarizados): {'spread_z1a': 0.05, 'd5': -0.025, 'd20': -0.072, 'd60': -0.013, 'oficial_dif': 0.046, 'ciclo_rel': -0.059, 'camino_rel': -0.065}
Clases por quintil de d20 (q1 = el diferencial a favor de EE. UU. cae más): {'2007-2015': {'q1': [10.2, 25.2, 22.6, 29.5, 12.4], 'q2': [9.5, 28.2, 21.3, 31.6, 9.3], 'q3': [11.0, 26.3, 21.2, 33.3, 8.2], 'q4': [10.7, 29.3, 22.5, 29.5, 8.0], 'q5': [12.9, 28.5, 23.1, 27.7, 7.8]}, '2016-2026': {'q1': [9.8, 29.6, 21.8, 28.3, 10.5], 'q2': [9.6, 28.4, 22.3, 31.0, 8.7], 'q3': [7.5, 28.1, 23.1, 32.1, 9.2], 'q4': [10.3, 30.6, 21.8, 30.3, 7.0], 'q5': [9.6, 30.1, 24.9, 27.0, 8.4]}}

## corte jueves · BCE AAA en vez del Bund

- EURUSD: U = 1.3, 4996 días (2007-01-02 → 2026-12-11), reparto 2007–2015 [10.7, 27.4, 22.5, 30.1, 9.4]
- GBPUSD: U = 1.259, 4996 días (2007-01-02 → 2026-12-11), reparto 2007–2015 [11.1, 27.6, 21.7, 30.6, 8.9]

**Principal 1 (día, B, reentreno anual, dos pares, frente a la frecuencia por día de la semana):** RPS 0.16019 frente a 0.15978 (0.26 %), Δ IC 95 % [0.00041, 4e-05, 0.00082] → **NO VALE (la mejora plausible es menor que el mínimo útil)**
**Principal 2 (semana viernes→viernes, B, reentreno anual, dos pares):** acierto 50.0 % en 1145 semanas, Δ frente al 50 % IC 95 % [0.0, -2.8, 3.0] pts → **NO CONCLUYENTE** (inercia de la semana previa 47.5 %, carry 50.5 %)

| variante (reentreno anual) | Δ RPS [IC 90 %] | Δ % | Δ Brier día fuerte | signo diario | lado días fuertes − 50 | semana acierto | semana − 50 [IC 90] | EURUSD Δ RPS | GBPUSD Δ RPS | sin extremos |
|---|---|---|---|---|---|---|---|---|---|---|
| A_tipos | [0.00017, 2e-05, 0.00035] | 0.11 | [-0.00017, -0.0009, 0.00046] | 49.8 | 53.6 → [3.6, 0.3, 6.9] | 50.5 | [0.5, -2.0, 2.9] | [0.00013, -0.0001, 0.00038] | [0.00022, 4e-05, 0.00044] | [0.00016, 0.0, 0.00033] |
| B_tipos_bancos | [0.00041, 0.0001, 0.00074] | 0.26 | [-0.0001, -0.00094, 0.0007] | 50.3 | 51.6 → [1.6, -1.1, 4.5] | 50.0 | [0.0, -2.4, 2.5] | [0.00045, -1e-05, 0.00092] | [0.00037, 0.0001, 0.00065] | [0.00039, 7e-05, 0.00072] |
| C_B_inercia | [0.00041, 4e-05, 0.0008] | 0.26 | [-0.00055, -0.00175, 0.00064] | 50.1 | 51.8 → [1.8, -0.8, 4.5] | 52.0 | [2.0, -0.1, 4.1] | [0.00047, -6e-05, 0.00102] | [0.00036, 6e-05, 0.00068] | [0.0004, 3e-05, 0.00079] |
| solo_inercia | [7e-05, -2e-05, 0.00017] | 0.05 | [-0.00026, -0.00067, 0.00013] | 49.7 | 51.5 → [1.5, -1.6, 4.5] | 49.3 | [-0.7, -3.0, 1.7] | [8e-05, -3e-05, 0.0002] | [6e-05, -5e-05, 0.00017] | [8e-05, -1e-05, 0.00017] |

B por tramos (Δ RPS): {'2016-2019': [0.00067, -3e-05, 0.00146], '2020-2022': [0.00046, -3e-05, 0.00097], '2023-2026': [0.0001, -0.00018, 0.00041]}
B calibración P(USD fuerte) prevista→real por quintiles: [[7.0, 8.2], [8.4, 9.0], [9.3, 9.8], [10.5, 8.5], [12.4, 11.3]]
B calibración P(USD débil): [[6.0, 7.0], [7.5, 9.3], [8.5, 7.9], [9.7, 8.6], [12.3, 11.0]]
B congelado 2007–2015 → 2016–2026: {'dRPS_IC90': [0.00055, 0.00016, 0.001], 'coef_USD_debil_menos_USD_fuerte': {'spread_z1a': 0.112, 'd5': 0.015, 'd20': -0.256, 'd60': -0.011, 'oficial_dif': 0.086, 'ciclo_rel': -0.068, 'camino_rel': -0.026}}
Coeficientes semanales (P(par sube), estandarizados): {'spread_z1a': 0.059, 'd5': -0.066, 'd20': -0.009, 'd60': -0.026, 'oficial_dif': 0.052, 'ciclo_rel': -0.067, 'camino_rel': -0.073}
Clases por quintil de d20 (q1 = el diferencial a favor de EE. UU. cae más): {'2007-2015': {'q1': [10.6, 27.5, 21.4, 28.3, 12.2], 'q2': [11.3, 24.9, 23.0, 31.8, 9.0], 'q3': [9.0, 28.6, 23.2, 30.6, 8.6], 'q4': [10.4, 28.7, 20.3, 31.8, 8.8], 'q5': [13.1, 27.8, 22.8, 29.2, 7.1]}, '2016-2026': {'q1': [10.4, 29.7, 21.4, 28.0, 10.4], 'q2': [9.3, 30.0, 23.3, 29.6, 7.8], 'q3': [8.1, 28.1, 24.3, 30.5, 9.1], 'q4': [9.3, 29.0, 20.9, 33.2, 7.6], 'q5': [9.7, 30.0, 23.9, 27.4, 9.0]}}
