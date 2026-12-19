# GLI y ciclo de liquidez: ¿marca cuándo pasar de off a on? (19-dic-2026, 14:10 Madrid, antes de bajar los datos)

Mario: «me sirve ahora [el off], luego quiero ver cuándo cambiar a on, igual con el GLI o los ciclos de Howell… la cosa
es conocer la liquidez para ver que acompañe». Hasta ahora solo se probó la liquidez neta de la Fed a 4 semanas y a
1–3 semanas vista (sin ventaja). Nunca un GLI global ni el horizonte de meses en que trabaja el ciclo de Howell.

## GLI de sustitución (en dólares, semanal, FRED)
GLI = (WALCL − TGA − RRP) + activos del BCE (ECBASSETSW) × EURUSD + activos del BoJ (JPNASSETS, mensual, arrastrado) / USDJPY.
El PBoC y el BoE no están en FRED con historia semanal; se dice en el resultado. Desde 2008 (cuando hay ECBASSETSW y WALCL).

## Señales (conocidas al viernes, con 1 semana de retraso para los balances)
- S1 impulso: cambio del log GLI en 13 semanas.
- S2 aceleración: S1 hoy − S1 hace 13 semanas (el «giro» del ciclo).
- S3 giro al alza: S2 pasa de negativa a positiva en las últimas 4 semanas (dummy).
- S4 fase del ciclo: S1 > 0 y S2 > 0 (expansión acelerando) frente al resto.

## Objetivo
Lado de la cesta v2.1 en las H semanas siguientes (suma de la nota), H = 4, 8 y 13 (1, 2 y 3 meses). Además, la
pregunta de Mario en concreto: en las semanas en que la tendencia de 13 semanas de la cesta es off, ¿el GLI dice cuándo
se da la vuelta a on en las 4–8 semanas siguientes?

## Método y criterio
Logística hacia delante por años, 2012–2026 (entrenamiento desde 2008), bootstrap por bloques de 13 semanas.
Presupuesto de α 0,05 / 12 (4 señales × 3 horizontes). Aprueba con Brier mejor que la mejor referencia (p < α), mejora
en 2012–19 y 2020–26, y esperanza positiva de la regla de tamaño en las dos mitades. Potencia: con H = 13 y bloques de 13
semanas quedan unas 55 observaciones independientes; solo se detectan diferencias de ~20 puntos. Se dirá así.
