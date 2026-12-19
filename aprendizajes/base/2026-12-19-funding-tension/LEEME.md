# Prever la tensión de funding (19-dic-2026): punto de partida y métrica propuesta

Mario (19-dic): «el foco no está en los activos, está en el funding, la transmisión, la financiación y el repo, no en
el resultado, porque muchas veces hay tensión y no se materializa por lo que sea».

## Punto de partida (descriptivo, antes de preregistrar nada)
Día tenso según la regla del informe (P-065): SOFR − IORB ≥ +5 pb o sube ≥ +2 pb en el día.
Datos: SOFR e IORB de FRED (IORB existe desde jul-2021), subastas de fiscaldata. Periodo ene-2022 a oct-2026: 1.205 días,
164 tensos (13,6 %). Por años: 2022 5 %, 2023 4 %, 2024 10 %, 2025 31 %, 2026 21 %.

| Regla mecánica (sí/no) | Dice «tenso» | Precisión | Cobertura |
|---|---|---|---|
| Fin o inicio de mes | 116 días | 41 % | 29 % |
| Liquidación neta de cupones ≥ 20.000 M | 130 | 49 % | 39 % |
| Fin de mes o liquidación de cupones | 180 | 41 % | 45 % |
| Liquidación neta con letras ≥ 20.000 M | 275 | 32 % | 54 % |
| Ayer fue tenso | 163 | 37 % | 37 % |
| Ayer tenso, fin de mes o cupones | 299 | 38 % | 70 % |
| Día 15 (impuestos y cupones) | 118 | 21 % | 15 % |

El informe (REV de v6.9, 26 días de nov–dic 2026): precisión 7 de 11 (64 %) y cobertura 7 de 9 (78 %). Va mejor que las
reglas mecánicas, con pocos días.
A diferencia del lado de la cesta, aquí sí hay señal: un día con liquidación de cupones es tenso el 49 % de las veces,
frente al 13,6 % de un día cualquiera.

## Métrica propuesta a Mario (pendiente de su sí)
1. Día tenso: la regla del informe, sin tocar. Además un segundo escalón, «tensión fuerte» (SOFR − IORB ≥ +10 pb o uso
   del SRF), porque no es lo mismo +5 que +15.
2. La previsión se da como probabilidad de tensión de cada día y se puntúa con Brier frente a dos referencias: la
   frecuencia (13,6 %) y la regla mecánica «fin de mes o liquidación de cupones». Se mantiene la tabla de
   acierto / fallo / sorpresa / calma con precisión y cobertura.
3. La transmisión se mide aparte y solo en los días tensos: qué hizo cada canal (repo GC y tripartito, fails, crédito,
   forex, bolsa) en D, D+1 y D+2, y la causa apuntada cuando no llega (quién habló, qué se canceló).
