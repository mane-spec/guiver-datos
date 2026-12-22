# Candidata de probabilidades v6.10 (22-dic-2026)
Días publicados del 2-nov al 11-dic (26 con lado, 28 con resultado de 3 clases). Resultado conocido antes: no es prueba limpia.

| | Brier de lado | Aciertos de lado | Brier 3 clases |
|---|---|---|---|
| v6.9.1 publicada | 0,273 | 14/25 | 0,649 |
| Estudio preregistrado (C1) | 0,256 | 10/23 | 0,570 |
| **Versión del motor (v6.10)** | **0,244** | 15/25 | **0,568** |
| Moneda | 0,250 | – | – |

- **C1 no pasaba** el criterio (quedaba peor que la moneda por 0,006). La versión del motor sí. La diferencia: C1 marcaba los días con el calendario histórico de cupones y el motor usa la liquidación neta real del informe (`datos2`), que es lo que habrá en vivo. Se midió después de ver C1.
- **Mejora en 3 clases:** 0,081, intervalo del 90 % por semanas 0,035–0,124; mejora en 5 de 6 semanas. Buena parte viene de no exagerar el off: medio 27 % en vez de 35 %, con un 14 % real de días off fuertes.
- **Lado:** con 26 días no se demuestra ventaja. La v6.10 solo da 8 puntos o más de diferencia en 3 de los 25 días (3 aciertos).
- **Contagio medido** del 11-dic-2025 al 23-oct-2026: 53 % off en 51 días frente al 45 % en 163. De 2023 a dic-2025, 46 % frente a 43 %. Con SRF ≥ 5 bn: solo 3 y 8 casos.
- `candidata.py` = estudio; `implementada.py` = motor real. Los datos de REPORTES POR PARTES no se suben.
