# Preregistro: capas que faltaban (banca, XEURBI, MOVE) y si mejoran las probabilidades (20-dic-2026, antes de calcular)

Mario: «¿Has medido todas estas y ver si mejoran las probs? Si no lo has hecho hazlo». Las de «Fuera» ya están medidas (columna de mejora fuera de muestra de filtro.py). Faltan Banca, XEURBI y MOVE: no hay dato oficial gratis del índice original (ICE y CME no se usan desde aquí), así que se miden con sustitutos de fuente oficial y se dice que son sustitutos.

- Mismo objetivo, muestra, controles y tres comprobaciones que PREREGISTRO.md. Benjamini-Hochberg al 10 % sobre las 24 variables anteriores más las nuevas.
- MOVE (sustitutos): volatilidad realizada del 10 años (desviación de los cambios diarios en 20 sesiones, en logaritmo, D−1; FRED DGS10) y subíndice Volatility del OFR FSI (nivel, D−1; según la metodología del OFR incluye volatilidad implícita de tipos).
- XEURBI (sustituto): subíndice Funding del OFR FSI, nivel y cambio en 5 sesiones (D−1; según la metodología del OFR incluye diferenciales de base de divisas). No es el XEURBI.
- Banca (sustitutos): préstamos de la ventanilla de descuento (FRED WLCFLPCL, logaritmo, con 2 días), depósitos de los bancos comerciales (H.8, cambio en 4 semanas, con 10 días), préstamos tomados por los bancos (H.8, cambio en 4 semanas, con 10 días) e índice de bancos del Nasdaq frente al S&P 500 en 20 sesiones (D−1), si FRED lo sirve.
- Si una serie no baja, se declara sin medir; no se cambia por otra después de ver resultados.
- Descriptivo añadido: Brier fuera de muestra 2024–26 de (a) solo persistencia, (b) persistencia + regla mecánica, (c) persistencia + las cinco que se quedan, (d) c + todas las «dudosas» y «fuera» juntas. Sirve para decir cuánto mejoran las probabilidades con lo que se queda y si añadir el resto las empeora.
