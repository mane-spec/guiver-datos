# Preregistro (18-dic-2026, antes de mirar los datos): escenarios por contexto y aviso de las 16:00

Aprobado por el consejo (consejos 10 y 11). Un intento por prueba; sin añadir ejes ni umbrales después de ver resultados.

## A. Escenarios condicionales en días de evento (idea del usuario: el contexto decide si un dato es on u off)
- Eventos: CPI, Employment Situation (BLS) y FOMC programados (calendario oficial del hilo de datos), 2007–2026.
- Resultado: lado amplio del día con la etiqueta v2.1 (alcista = on + lateral alcista; bajista = off + lateral bajista; los planos se excluyen).
- Sorpresa (solo para validar el mapa, no se conoce antes): cambio del 2Y (DGS2) del día del evento; sube = «caliente/halcón».
- Ejes de contexto, medidos con datos hasta la víspera:
  1. Quién manda: correlación a 63 sesiones entre el rendimiento del S&P 500 y el cambio del 10Y (DGS10). Negativa = bolsa y bonos van juntos = manda la inflación; positiva = manda el crecimiento.
  2. Liquidez neta: WALCL − RRPONTSYD − WTREGEN (último dato conocido), cambio a 4 semanas: sube / baja.
- Mapa: para cada tipo de evento y cada casilla (eje 1 × eje 2 × signo de la sorpresa = 8 casillas) se aprende el lado mayoritario con 2007–2017. Se prueba en 2018–2026.
- Criterio: acierto en la prueba ≥ 62 % y binomial unilateral p < 0,05 frente a la proporción alcista de la prueba («siempre alcista»), en al menos 2 de los 3 tipos de evento. Si no, el informe dice «sin lado» en esos días.
- Secundario (solo descriptivo): el mapa teórico fijo (manda la inflación: caliente → bajista, frío → alcista; manda el crecimiento: al revés).

## B. Aviso de las 16:00 (hora de Madrid) con los tipos del BCE de las 14:15 CET
- Nota del BCE del día D: los 7 pares de la etiqueta (AUDJPY, NZDJPY, EURJPY, CADJPY, EURCHF, USDJPY, AUDUSD) calculados con los tipos de referencia del BCE (Frankfurter), cambio de D−1 a D, z por su σ de 60 sesiones, media y reescalado como el bloque forex de la etiqueta.
- Umbral: aviso «va siendo off» si la nota ≤ percentil 10 de 2011–2017; «va siendo on» si ≥ percentil 90.
- Lo que cuenta es lo que AÚN NO ha pasado a las 16:00: (1) el bloque bolsa de la etiqueta (Nasdaq y S&P, cierre D−1 → cierre D; ojo, incluye la noche, que a las 16:00 ya se ve en futuros) y (2) el forex de 14:15 CET a mediodía de NY (tipos BCE D → H.10 D).
- Criterio (2018–2026): en los días con aviso, el signo de la bolsa del día acierta ≥ 60 % con binomial unilateral p < 0,05 frente al 50 %. También se informa (descriptivo) cuántas veces el día completo acaba siendo off/on o lado bajista/alcista.

## Corrección de datos (18-dic-2026, tras la primera ejecución)
- La primera ejecución de A no vale: FRED solo publica el S&P 500 desde 2016, así que el eje 1 no existía antes y el entreno 2007–2017 se quedó con 1–4 eventos. Se cambia el S&P por el Nasdaq (NASDAQCOM, 2006–2026) en el eje 1. Nada más cambia: mismos ejes, cortes y criterio.
- B se ejecutó bien. Lectura honesta: «on» pasa el criterio (bolsa 72 %), «off» no (57 %); pero la bolsa del día incluye lo ya visto antes de las 16:00, y el forex que falta (BCE → mediodía NY) va 48 %/56 %, o sea, casi nada por delante.
