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

## Primer resultado (19-dic, 12:40), con las 25 posiciones de las capturas del móvil (solo hora de cierre)
La suma cuadra con el beneficio de MT5 (1.922,60). Ideas = posiciones abiertas juntas y cerradas a la vez (16).
- Posiciones: 20 de 25 ganadoras (80 %); esperanza 76,9 USD, IC 90 % [31; 122]; factor de beneficio 5,28;
  ganancia media 118,6, pérdida media −89,8.
- Ideas: 11 de 16 (69 %); esperanza 120 USD, IC 90 % [25; 219], p ≈ 0,02.
- Lado: casi todo risk-off (8 cortos en US2000, corto US100, cortos en petróleo, largo USDCAD, largo GBPNZD) más EURGBP corto.
- Falta la prueba que decide (entradas al azar), que necesita la hora de apertura (pestaña Transacciones).

## Anexo (consejo 26, 19-dic, 13:05; antes de tener horas de apertura ni velas)
- Referencia añadida: «siempre en el mismo sentido en ese símbolo» durante el mismo periodo y con la misma exposición
  (corto todo el periodo en US2000, etc.), para separar su acierto de la tendencia de esas semanas.
- Las réplicas al azar mantienen su duración, su tamaño y su salida (cierre a la misma distancia temporal); se sortea
  solo la hora de entrada (a) o el sentido (b). Se añade (c): mismas entradas, salida al azar entre 1 h y el doble de
  su duración, para ver si la ventaja está en la gestión de la salida.
- Unidad de análisis: la idea (posiciones abiertas juntas), no la posición; episodios en el mismo símbolo y tramo se
  agrupan para el bootstrap.
- Se pedirán todas las cuentas (también la del 94 % y las cerradas), no solo esta.
- Potencia baja (~16 ideas en un régimen): un «no pasa» no descarta la ventaja; desde ya, cada operación nueva con hora
  cuenta como previsión registrada hacia delante.
