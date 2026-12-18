PREGUNTA (neutra): Con los datos de abajo, ¿hay que tratar la «asimetría de mechas de la semana previa» como una señal del lado risk-on/off del día de un dato macro de EE. UU.? Evalúalo. Responde también qué hacer con ella: meterla en el informe semanal, dejarla en registro en vivo o descartarla.

CONTEXTO
- Un informe semanal da probabilidades por día de risk-on/off. Lo usa un trader de forex (8 divisas principales) e índices.
- Lo que quiere el usuario: saber qué días es probable on u off.
- Criterio fijado antes para pasar a producción: n ≥ 40, más del 54 % con p < 0,05, validación fuera de muestra y el «sí» del usuario.
- Hipótesis del usuario: «la semana descuenta el dato antes», visible en hasta dónde llegaron las mechas.

DATOS
- Velas H1 de un bróker (VT Markets). Solo son horarias de verdad desde oct-2024; antes son diarias.
- Eventos: 68 (25 IPC, 25 NFP, 18 FOMC) entre oct-2024 y dic-2026.
- Riesgo: media de AUDJPY, NAS100 y SP500, normalizada por ATR de 20 días.

PREREGISTRO (umbral de señal: más del 60 %, n ≥ 20, p < 0,01 por unas 15 comparaciones)
- Comprobación de que la vela lee bien la sorpresa: con un dato caliente sube el dólar en la vela de publicación el 82 % (32/39).
- T1, escenario cualitativo de la biblioteca (lado si caliente / si frío) frente a la reacción: 62,5 % (15/24), p=0,31.
- T2, el movimiento o las mechas de la semana anticipan la dirección del dato (shock del USD): 45,6 % (n=68).
- T3, «ya descontado → se frena»: n demasiado pequeña, nada.
- T4b, asimetría de mechas de la semana previa del riesgo (excursión máxima arriba menos abajo, 5 días hasta la vela del dato) frente al signo de la reacción del riesgo (del dato al cierre del día): 67,6 % (46/68), p=0,005.
  - Por tipo: 68 % en IPC, 68 % en NFP y 67 % en FOMC.
  - Mitades temporales: 69 % y 67 %.
  - Mismo cálculo en 477 días sin evento: 49 %. Tasa base de reacción positiva: 51 %.
  - Movimiento neto previo (T4a): 64,7 %, p=0,02.

CONTROLES POSTERIORES (no preregistrados)
- Fuera de muestra con velas diarias, 2021 a oct-2024: semana previa hasta la apertura del día frente al día entero (apertura a cierre). 44,8 % (n=116); IPC 37 %, NFP 48 %, FOMC 52 %.
  - El mismo cálculo diario en el periodo reciente da 57 % (n=68, p=0,27). La versión diaria no es idéntica a la horaria.
- Sensibilidad a la cesta, mismos 68 eventos:
  - Solo forex (AUDJPY, NZDJPY, AUDUSD): 55,9 %.
  - Solo índices (NAS, SPX, RUT, Nikkei, DAX): 63,2 % (p=0,04).
  - VIX invertido: 57,4 %.
  - Cesta amplia de 9: 61,8 % (p=0,07).
- Antes se había probado, con datos diarios de 2006–2026, que la deriva previa de 4 sesiones (2Y y Nasdaq) no anticipa ni la sorpresa ni el lado.
