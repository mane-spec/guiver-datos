# ¿Sirve el domingo la tensión prevista para elegir pares? (22-dic-2026)
Semana de lunes a viernes, 11 pares de riesgo (kiwi y aussie con yen, dólar y franco, entre otros). `semanas.py` (usa la salida de sorpresas-funding y las velas H1 de Mario).

Desde el 15-dic-2025 (53 semanas), semanas en que el grupo de riesgo subió:
| Tensión prevista ≥ 50 % algún día | MOVE del viernes sobre su mediana | Sube | Encogido |
|---|---|---|---|
| sí | sí | 3 de 11 (27 %) | 41 % |
| sí | no | 9 de 15 (60 %) | 59 % |
| no | sí | 7 de 14 (50 %) | 53 % |
| no | no | 11 de 13 (85 %) | 73 % |

- **Ninguna de las 5 pruebas aprueba** (corte p < 0,01). La confirmación con MOVE: p 0,10; la tensión prevista sola: 46 % frente a 67 %, p 0,18.
- La casilla «no / no» se vio después de calcular: no estaba en el preregistro.
- Con la tensión real en vez de la prevista sale parecido (50 % frente a 64 %): prever mejor la tensión no mejora la transmisión; lo que separa es la confirmación.
- El MOVE alto solo separa desde dic-2025 (40 % frente a 71 %). En 2022–2024 (58 % frente a 53 %) y 2025 (50 % frente a 60 %) no. En 2025 no hubo ninguna semana con las dos cosas.
- Movimiento medio pequeño: NZDJPY −0,35 % frente a +0,18 %; NZDUSD −0,43 % frente a +0,06 %. AUDNZD y EURGBP, sin diferencia. El tamaño del movimiento no separa pares de riesgo de flojos.
