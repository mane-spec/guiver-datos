# ¿Se puede prever el lado del día con las primeras horas? (19-dic-2026, 13:00 Madrid, ANTES de mirar)

Mario: «quiero poder prever risk-off y risk-on», no a partir de sus operaciones. Con datos del domingo no hay señal (ver
2026-12-19-lado-variables). Lo que no se ha probado: prever lo que QUEDA del día con lo que ya ha pasado en Asia y Europa.

Datos: velas H1 de VT Markets que exportó Mario (servidor GMT+2/+3; Madrid = servidor − 1 h). Solo son horarias de
verdad desde ago–oct-2024: se usa desde el 2024-11-01 hasta el 2026-12-18.

Cesta risk (como v2.1): forex = media de AUDJPY, NZDJPY, EURJPY, CADJPY (rentabilidad / su σ de 60 días); bolsa = media de
NAS100, SP500, US2000 (ídem); cesta = 0,5·forex + 0,5·bolsa.

Cortes: A = 09:00 Madrid (cierre de la vela de las 10:00 servidor; Asia hecha, Europa abriendo); B = 15:00 Madrid
(antes de la apertura de EE. UU.). Fin del día = cierre de la última vela del día de servidor (≈ 23:00 Madrid).

Objetivo: signo de la cesta desde el corte hasta el fin del día («lo que queda»). Secundario (no decide): signo del día
entero (cierre a cierre).

Variables (con lo conocido en el corte): (1) cesta desde el cierre anterior hasta el corte; (2) forex y bolsa por separado;
(3) cesta del día anterior; (4) cambio del VIX (CFD) hasta el corte; (5) rango de la mañana (|máx−mín|) como intensidad.

Método: logística, entrenamiento creciente con todo lo anterior y prueba mes a mes desde 2025-05 (los 6 primeros meses
solo entrenan). Referencias: 50/50 y la frecuencia de «lo que queda» on en el entrenamiento. Bootstrap por semanas.

Aprueba si mejora el Brier de la mejor referencia con p < 0,05 / 4 (dos cortes × dos modelos: solo la variable 1, y todas),
en las dos mitades del periodo de prueba, y con acierto mayor que la referencia. Con ~400 días de prueba solo se detectan
efectos de unos 6–7 puntos de acierto.

## Resultado (19-dic, 13:10)
- Lo que QUEDA del día (lo operable): nada aprueba. Corte 09:00: acierto 54 % frente al 55,5 % de la constante. Corte 15:00: 52,5–54 % frente al 53 %.
- El día ENTERO sí se «acierta» a las 09:00 (68 %) y a las 15:00 (76 %), pero solo porque la mañana ya forma parte del
  día: es saber lo que ha pasado, no prever. Después del corte, el resto del día va 50/50.
