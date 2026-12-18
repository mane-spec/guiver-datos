PREGUNTA (neutra): Con los datos de abajo, ¿hay una señal utilizable en «hasta dónde se estiró el dólar en la semana del dato, desde que se conoce la previsión» para anticipar la reacción del USD al NFP? Evalúalo. Responde también qué hacer: meterlo en el producto (por ejemplo, un aviso antes del NFP), dejarlo en registro en vivo o descartarlo.

CONTEXTO
- Un trader de forex (8 divisas principales) e índices recibe un informe semanal el sábado con probabilidades de risk-on/off por día.
- Hipótesis del trader: «en la misma semana, una vez sale la previsión, el mercado descuenta el dato antes, y eso se ve en hasta dónde llegan las mechas».
- Criterio para pasar a producción: n ≥ 40, más del 54 % con p < 0,05, validado fuera de muestra y el «sí» del usuario.

MÉTODO (preregistrado antes de calcular)
- Velas H1 de un bróker. Son horarias de verdad desde oct-2024.
- Ventana: desde la apertura del lunes de la semana del dato hasta la apertura de la vela de publicación (14:30 de Madrid).
- Asimetría de mechas del USDX = (máximo − apertura del lunes) − (apertura del lunes − mínimo), en ATR de 20 días.
- Shock: la vela del dato. Reacción: del dato al cierre del día.
- Umbral de señal: más del 60 %, n ≥ 20 y p < 0,01. Unas 30 comparaciones en total.
- Prueba fuera de muestra preregistrada: velas diarias de 2021 a oct-2024, del lunes a la apertura del día del dato, frente al día entero.

RESULTADOS
- P1, «la semana anticipa la dirección del dato» (asimetría del USD = signo del shock del USD):
  - IPC: 48 % (12/25). Nada.
  - NFP: 16 % (4/25), p=0,0009. Es decir, el **contrario**: si el dólar se estiró arriba en la semana, el NFP lo baja, y al revés.
  - El sentido «contrario» no estaba preregistrado. Se preregistró la prueba bilateral, con la anticipación como hipótesis.
- NFP, reacción del USD al cierre del día en contra del estiramiento: 20/25 (80 %).
  - La continuación después de la primera hora sola: 12/25. El efecto está en la hora del dato y se mantiene al cierre.
  - Con asimetría mayor de 0,5 ATR: 19/22.
  - El lado del riesgo (AUDJPY+índices) no se ve afectado: 11/25.
- Fuera de muestra, velas diarias de 2021 a oct-2024:
  - NFP: 35,6 % (16/45), p=0,07, mismo sentido contrario.
  - IPC: 43 %.
  - Combinando NFP en H1 y diario: 20/70 = 28,6 %, p≈0,0004.
- Control en viernes sin NFP (la misma medida a las 15:00): 44,7 % H1 (n=85) y 44,8 % diario (n=143). Hay una ligera vuelta general de los viernes.
  - NFP 4/25 frente a viernes normales 38/85: Fisher una cola p=0,007.
  - En días que no son viernes: 51 %.
- P3, «la semana se mueve hacia la previsión» (consenso frente al dato anterior): 45 % H1 y 49 % diario. Nada.
- P4, «si se estiró hacia la previsión, el shock va en contra»: 76 % (13/17), p=0,049. Resto 43 %. Es una pista.
- Riesgo: la asimetría de la semana frente al lado del riesgo tras el dato da 56 % (nada).
- Estudios anteriores: la deriva de cierres de 4 sesiones (2Y, Nasdaq), con datos de 2006–2026, no anticipa la sorpresa. En otro estudio, «las mechas de 5 días predicen el riesgo» falló fuera de muestra.
- Fechas de NFP de 2025–26 con días raros por cierres del gobierno (jueves, martes, miércoles).
