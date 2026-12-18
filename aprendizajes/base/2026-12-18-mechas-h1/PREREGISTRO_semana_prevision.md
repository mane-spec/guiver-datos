# Preregistro 2: la semana del dato, desde que se conoce la previsión (aclaración de Mario, 18-dic-2026 22:08)

Mario: «hablo de la misma semana, una vez sale la previsión». El consenso está en el calendario desde el fin de semana anterior. Por eso la ventana va desde la apertura del lunes de la semana del dato (00:00 del servidor) hasta la apertura de la vela del dato (15:00 del servidor). Si el dato cae en lunes, se toma desde el viernes anterior.

Eventos: IPC y NFP, del 16-oct-2024 al 10-dic-2026, con H1. La FOMC aparte, solo descriptiva (su consenso se conoce semanas antes).

Previsión esperada:
- Consenso menos el dato anterior del mismo tipo. En NFP «más alto» si la diferencia es ≥ 25 mil; en IPC si es ≥ 0,05.
- Se espera más caliente → se espera que el USD suba. Más frío → que baje.

Medidas, en ATR de 20 días:
- Asimetría de mechas: excursión máxima arriba menos excursión máxima abajo desde la apertura del lunes. También el neto.
- Shock: la vela del dato.
- Continuación: del cierre de esa vela al cierre del día.
- Riesgo: AUDJPY+NAS100+SP500. Dólar: USDX.

Pruebas:
- P1. ¿La asimetría del USDX en la semana va en la dirección del shock del USD? Es decir, ¿la semana anticipa el dato?
- P2. ¿La asimetría del riesgo en la semana va en la dirección del lado del riesgo tras el dato? Se mide en la reacción total y en la continuación.
- P3. ¿La semana se mueve hacia la previsión? Signo de la asimetría del USDX frente a la dirección esperada.
- P4. «Ya descontado»: si el USDX se estiró hacia la previsión más que la mediana, ¿el shock va en contra (vender la noticia)? Se compara con el resto.
- P5. Lo mismo con velas diarias de 2021 a oct-2024 (del lunes a la apertura del día del dato, frente al día entero) para P1 y P3.

Criterio: hay señal si supera el 60 % con n ≥ 20 y p < 0,01. Pista si p < 0,05. Si falla en P5, no entra en el informe.

## Preregistro 2b (escrito después de ver P1 en H1 y antes de mirar 2006–2020)
- Hipótesis fija, en sentido CONTRARIO: si el dólar subió en la semana del NFP antes del dato, el día del NFP baja, y al revés.
- Datos: índice amplio del dólar de la Fed (DTWEXBGS, fijación de las 12:00 de Nueva York, es decir, cierres sin mechas). NFP de ene-2006 a ene-2021, sin solaparse con lo ya visto.
- Medida previa: del viernes anterior al jueves previo al dato, de fijación a fijación. Reacción: del jueves al día del NFP.
- Control: la misma medida en viernes sin NFP.
- Criterio:
  - En contra en más del 55 %, con p < 0,05 unilateral.
  - Y por encima del control con Fisher p < 0,05.
  - Si no pasa, se descarta la regla y no se vuelve a ajustar.

## Resultados
- H1 (oct-2024 a dic-2026):
  - La semana no se mueve hacia la previsión (P3: 45 %).
  - El riesgo no da lado (56 %).
  - En el IPC no hay nada.
  - NFP: el dólar va EN CONTRA del estiramiento de la semana el 84 % en la vela del dato (21/25) y el 80 % al cierre. En viernes normales, 55 %.
- P5 diario 2021–24: NFP 64 % en contra (p=0,07).
- Consejo 18 (5 asesores):
  - Hay efecto, pero no es «descuenta la previsión».
  - El sentido salió de mirar los datos.
  - No va al producto: el informe del sábado no puede llevarlo y faltan costes.
  - Propuso preregistrar el sentido contrario y probarlo en 2006–2020.
- 2b (2006–2020, DTWEXBGS, 180 NFP): 43 % en contra, frente a 49 % en el control. **NO PASA.** La regla queda descartada y no se reajusta.
  - Salvedad: es una medida de cierres sin mechas. Solo velas H1 antiguas de otro bróker podrían reabrirla.
- Revisión anónima omitida: el resultado fuera de muestra la deja sin objeto.

## Preregistro 3: día a día de la semana del dato (Mario, 22:20: «todos los días de esa semana»)
- Para cada día previo de la misma semana (lunes a jueves) y para la mañana del día del dato (00:00 a 14:00 del servidor): asimetría de mechas de ESE día = (máximo − apertura) − (apertura − mínimo), en ATR de 20 días. Se agrupa por días antes del dato (D-1 a D-4) y por día de la semana.
- Se compara con dos cosas:
  - El shock del USD en la vela del dato (USDX).
  - El lado del riesgo del dato al cierre (AUDJPY+NAS100+SP500).
- Velas H1 desde oct-2024. Velas diarias de VT de 2021 a oct-2024 como comprobación; en diario, el «shock» es el día entero del dato.
- Criterio: una casilla vale si en H1 da más del 60 % o menos del 40 % con p < 0,01, y en diario 2021–24 va en el mismo sentido con p < 0,05. Son unas 40 casillas; sin las dos condiciones es ruido.
- Resultado del preregistro 3: ninguna de las unas 40 casillas pasa. Lo más fuerte en H1 era el lunes de la semana del NFP: el USD va en contra el 76 % (p=0,015). En diario 2021–24 ese lunes da 46,5 %: no se repite. La mañana del dato frente al lado del riesgo da 60 % (p=0,20).
