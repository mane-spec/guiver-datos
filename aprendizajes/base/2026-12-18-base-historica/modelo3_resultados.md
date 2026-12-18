# Calendario de eventos y modelo combinado (validación hacia delante, mes a mes desde ene-2025)

128 días con subasta de 10Y/20Y/30Y

## Días con evento (todo el periodo)

| Evento | n | on % | neu % | off % | suben | bajan | planos |
|---|---|---|---|---|---|---|---|
| FOMC | 24 | 4.2 | 87.5 | 8.3 | 7 | 6 | 11 |
| CPI | 33 | 15.2 | 78.8 | 6.1 | 17 | 7 | 9 |
| Empleo (NFP) | 33 | 24.2 | 48.5 | 27.3 | 12 | 13 | 8 |
| Subasta 10Y/20Y/30Y | 126 | 14.3 | 76.2 | 9.5 | 55 | 46 | 25 |
| Sin evento | 553 | 10.3 | 77.4 | 12.3 | 199 | 170 | 184 |
| Todos | 750 | 11.5 | 76.3 | 12.3 | 282 | 236 | 232 |

## Modelos

| Modelo | Brier con laterales | Brier | RPS | Dirección con laterales | Dirección días fuertes |
|---|---|---|---|---|---|
| base (frecuencia pasada) | 0.4254 | 0.4449 | 0.1215 | 142/296 (48.0 %) | 58/123 (47.2 %) |
| VIX + crédito + calendario (modelo2) | 0.3994 | 0.4187 | 0.1186 | 208/355 (58.6 %) | 77/135 (57.0 %) |
| boosting con todo (modelo2) | 0.398 | 0.4256 | 0.1162 | 203/355 (57.2 %) | 85/135 (63.0 %) |
| VIX + crédito + calendario + eventos | 0.3992 | 0.4186 | 0.119 | 208/355 (58.6 %) | 76/135 (56.3 %) |
| boosting con todo + eventos | 0.3965 | 0.4248 | 0.116 | 203/355 (57.2 %) | 85/135 (63.0 %) |
| combinado (media de los dos sin eventos) | 0.3905 | 0.4139 | 0.1151 | 203/355 (57.2 %) | 82/135 (60.7 %) |
| combinado + eventos | 0.3882 | 0.412 | 0.1149 | 202/355 (56.9 %) | 82/135 (60.7 %) |

## Por año (Brier con laterales · RPS · dirección con laterales)

| Modelo | 2025 | 2026 |
|---|---|---|
| base (frecuencia pasada) | 0.4406 · 0.1244 · 45.2 % | 0.4096 · 0.1184 · 50.0 % |
| VIX + crédito + calendario (modelo2) | 0.4055 · 0.1207 · 60.0 % | 0.3931 · 0.1164 · 57.3 % |
| boosting con todo (modelo2) | 0.3994 · 0.1163 · 58.8 % | 0.3965 · 0.1161 · 55.7 % |
| VIX + crédito + calendario + eventos | 0.4045 · 0.1208 · 57.6 % | 0.3937 · 0.1171 · 59.5 % |
| boosting con todo + eventos | 0.3991 · 0.1162 · 58.8 % | 0.3939 · 0.1157 · 55.7 % |
| combinado (media de los dos sin eventos) | 0.3912 · 0.1153 · 60.6 % | 0.3898 · 0.1149 · 54.1 % |
| combinado + eventos | 0.3885 · 0.115 · 59.4 % | 0.3878 · 0.1149 · 54.6 % |

## Mejor en conjunto: combinado + eventos

| Tercil de P(movimiento) | n | on % | neu % | off % |
|---|---|---|---|---|
| bajo | 163 | 4.9 | 89.6 | 5.5 |
| medio | 163 | 14.1 | 69.3 | 16.6 |
| alto | 165 | 21.2 | 58.8 | 20.0 |

| Tercil de inclinación alcista | n | suben | bajan | planos |
|---|---|---|---|---|
| bajo | 163 | 51 | 59 | 53 |
| medio | 163 | 56 | 56 | 51 |
| alto | 165 | 82 | 51 | 32 |

Calibración de P(movimiento) por quintiles (prevista → real, %): 7.9 → 9.2; 14.2 → 16.3; 21.0 → 31.6; 32.2 → 32.7; 52.5 → 47.5
