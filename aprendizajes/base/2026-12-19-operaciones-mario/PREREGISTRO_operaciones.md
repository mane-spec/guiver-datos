# Operaciones reales de Mario — criterios fijados antes de ver la lista de operaciones (19-dic-2026, 12:35 Madrid)

Paso del consejo 24: medir la ventaja real en vez de buscar otra señal. Mario opera swing (cuenta de evaluación, demo).

## Lo que ya se ve en el resumen de MetaTrader (sin lista de operaciones)
Periodo ~13-oct a 19-dic-2026 (unas 10 semanas), depósito 50.000 USD, resultado +1.866,69 (+3,73 %), beneficio bruto
2.371,63, pérdida bruta −449,03, swaps −34,95, comisiones −20,96. Factor de beneficio 5,28, caída máxima 0,814 %,
Sharpe 0,54, factor de recuperación 5,77, carga máxima del depósito 11,31 %, ~2 operaciones por semana, duración media
1 d 9 h. Balance = equity al cierre (sin flotante abierto). El % de operaciones ganadoras no sale en este resumen.

## Qué hace falta
La lista de posiciones (símbolo, sentido, volumen, apertura y cierre con fecha y hora, precios, beneficio y, si sale,
excursión adversa), exportada de MT5: Historial → clic derecho → Informe (HTML o Excel), o «Posiciones» copiadas.

## Criterios (por operación, en dinero y en R si hay stop)
1. Esperanza por operación con IC 90 % por bootstrap de operaciones; ventaja si el IC excluye 0.
2. Factor de beneficio, % de ganadoras, ganancia media / pérdida media, caída máxima de equity.
3. Entradas al azar (la prueba que decide): para cada operación, 2.000 réplicas con el mismo símbolo, la misma
   duración y el mismo tamaño, con la hora de entrada al azar dentro de la misma semana (velas H1 de VT Markets).
   a) mismo sentido, hora al azar → ¿aporta el momento de entrada?
   b) misma hora, sentido al azar → ¿aporta la dirección?
   Ventaja si el resultado total de Mario está por encima del percentil 95 de las réplicas.
4. Cruce (descriptivo, pocas operaciones): lado risk-on/off de cada operación (largo AUD/NZD/índices o corto JPY/CHF =
   on) frente al lado de la cesta v2.1 en la duración de la operación; días con catalizador (empleo, IPC, FOMC, fin de
   mes); probabilidad de día fuerte del motor 7 en esos días.
Con ~20 operaciones la potencia es baja: un resultado sin ventaja demostrada no quiere decir que no la haya.
