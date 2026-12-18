# Preregistro: mechas y reacción intradía con velas H1 (VT Markets)

Fecha: 18-dic-2026, escrito antes de calcular nada con las velas.

Datos: velas H1 de VT Markets (zip que subió Mario). Solo son horarias de verdad desde el 16-oct-2024.
Hora del servidor: GMT+2 en invierno y GMT+3 en verano. El día del servidor va de 17:00 a 17:00 de Nueva York.
Comprobado con el NFP del 10-ene-2025 y el IPC del 15-jul-2025: la publicación de las 8:30 de Nueva York (14:30 en Madrid) cae siempre dentro de la vela de las 15:00 del servidor. La FOMC (14:00 de Nueva York) cae en la vela de las 21:00.

Eventos: IPC, NFP y FOMC desde el 16-oct-2024 hasta el 10-dic-2026.
- Sorpresa de 2024-25: la de la biblioteca.
- Sorpresa de 2026: consenso_2026.csv (búsqueda web).
- En el IPC se usa la sorpresa general; si es 0, la subyacente.
- Umbrales: NFP ±25 mil, IPC ±0,05.

Medidas:
- Riesgo: media de los rendimientos normalizados por ATR de AUDJPY, NAS100 y SP500 (positivo = on). Dólar: USDX.
- Shock: vela de la publicación (apertura a cierre).
- Reacción: apertura de la vela de publicación → cierre del día. La continuación va del cierre de la vela de publicación al cierre del día.
- Semana previa: desde 5 días del servidor antes hasta la apertura de la vela de publicación. Se mide el movimiento neto y las mechas: excursión máxima arriba y abajo frente al precio inicial, en ATR de 20 días.

Pruebas:
- T1. ¿Coincide el signo del riesgo en la reacción con el escenario de la biblioteca (si_caliente / si_frio) según la sorpresa?
- T2. ¿Anticipa la semana previa la dirección del shock? Se compara el signo del neto del USDX y el signo de la asimetría de mechas con el signo del shock del USDX.
- T3. «Ya descontado»: cuando la semana se movió más que la mediana en la misma dirección que el shock, ¿se da la vuelta o se frena la continuación más que en el resto?
- T4. ¿Anticipan las mechas de la semana el lado del riesgo del día?
- T5. Descriptivo: en cuántos días con evento hay un mechazo (excursión ≥ 1 ATR después del dato) con un cierre pequeño (< 0,3 ATR).

Criterio: hay señal si una prueba supera el 60 % con n ≥ 20 y p < 0,01 binomial (son unas 15 comparaciones). Con p < 0,05 solo cuenta como pista para el registro en vivo. La n es pequeña (unos 25 por tipo): de aquí no sale nada para producción.

## Resultado (añadido después de calcular)
- Sanidad: la vela de publicación lee bien la sorpresa. Con un dato caliente sube el dólar el 82 % de las veces (32/39).
- T1, escenario de la biblioteca: 62,5 % (15/24), no significativo.
- T2, la semana previa anticipa la dirección del dato: no (45,6 %, n=68).
- T3, «ya descontado» → se frena o se da la vuelta: no se ve (n muy pequeña).
- T4b, las mechas de la semana previa del riesgo anticipan el lado del riesgo después del dato: 67,6 % (46/68, p=0,005).
  - Por tipo: 68 % en IPC, 68 % en NFP y 67 % en FOMC.
  - Se mantiene en las dos mitades (69 % y 67 %).
  - En días sin evento da 49 % (control).
- Pasa el criterio, pero NO se puede validar fuera de muestra:
  - Con velas diarias, 2021 a oct-2024 da 44,8 % (n=116).
  - Con ventanas diarias, el mismo periodo reciente da 57 %.
  - El efecto solo aparece con el corte horario exacto, en 2 años y un solo bróker.
- Decisión: es una pista para el registro en vivo y para comprobarla con H1 más antiguos si llegan. No entra en el informe.
- T5: con el umbral de 1 ATR no hay ningún caso (umbral demasiado alto; no se reajusta a posteriori).

## Controles añadidos y consejo (18-dic-2026, noche)
- Zip completo (17 índices con VIX): las velas de USDX, SP500, NAS100 y AUDJPY son idénticas a las del primero. La H1 real empieza entre ago y oct-2024.
- Sensibilidad a la cesta: solo forex 55,9 %, solo índices 63,2 %, VIX invertido 57,4 %, cesta amplia 61,8 %. Es frágil.
- Al partir la reacción, la asimetría acierta el shock (primera hora) en 41/68 (60 %) y la continuación hasta el cierre en 36/68 (53 %): lo que queda después de la primera hora es ruido.
- Fuga: comprobado que la vela del dato es la de las 15:00 también en las semanas de cambio de hora (12-mar-2025, 7-nov-2025, 11-mar-2026). La ventana previa acaba antes de esa vela.
- Consejo (5 asesores y revisión), por unanimidad: fuera del informe.
  - No mide la hipótesis de Mario: la semana no anticipa el dato (T2 45,6 %). Lo que se ve es continuidad de la primera hora.
  - Falla fuera de muestra (44,8 %).
  - En forex no funciona.
  - No cabe en un informe del sábado: la ventana termina el mismo día del dato.
  - No pasa Bonferroni estricto.
- Decisión: descartada para el informe. Como mucho, anotarla en el registro en vivo al escribir el mapa antes de cada dato (si Mario exporta H1), sin gastar más en ella.
