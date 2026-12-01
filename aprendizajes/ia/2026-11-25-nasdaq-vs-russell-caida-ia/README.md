# Si cae la IA, ¿cae más el Nasdaq que el Russell? (front end)

Fecha: 2026-11-25 · id: `ia-nasdaq-vs-russell-2026-11-25`

## Hallazgo
Con datos (FRED 2016–2026, 197 días con semiconductores −3 % o peor): el Nasdaq 100 cae más que las pequeñas el 74 % de las veces, 0,65 puntos más de media (t −6,9); desde 2023, 0,97 puntos y el 83 %. No hace falta que baje el 2Y: sale igual con el 2Y bajando o sin bajar. Con el crédito aguantando el hueco es mayor (1,08 puntos, 86 %); con el HY ampliando ≥ 10 pb el Nasdaq también cae más (0,91, 79 %), así que el «falla si llega al crédito» NO se confirma el mismo día. A 5 días se deshace en parte (el Nasdaq recupera 0,4 puntos; 1,0 tras miedo al crédito).


## Cifras
- Semis ≤ −3 % (n=197): Nasdaq 100 −2,68 % vs pequeñas −2,03 % (dif. −0,65; mediana −0,70; t −6,9; Nasdaq cae más el 74 %)
- Con 2Y −3 pb o más (n=76): dif. −0,61 (68 %) · sin bajar (n=119): −0,67 (77 %)
- Crédito aguanta, HY < +10 pb (n=59): dif. −1,08 (86 %) · HY ≥ +10 pb (n=19): −0,91 (79 %)
- Desde 2023 (n=86): dif. −0,97 (83 %) · 5 días después: +0,39 a favor del Nasdaq (reversión parcial)
- Contraste: semana 16-nov Nasdaq −10,8 % frente a Russell −7,7 %


## Cuándo aplica
- Disparadores: ids —; texto ['\\bIA\\b', 'inteligencia artificial', '\\bAI\\b', 'semiconductor', 'NVIDIA', 'Anthropic', 'OpenAI']
- Condición: más claro si el crédito aguanta (HY sin ampliar ≥ 10 pb), pero también ocurre con miedo al crédito
- Activos: Nasdaq 100, Russell 2000 (sustituto: Nasdaq US Small Cap), Semiconductores

## Fiabilidad y límites
media: 197 episodios, efecto robusto (t −6,9); límites: las pequeñas se miden con el Nasdaq US Small Cap (el Russell 2000 no está en FRED), el HY OAS de FRED solo cubre ~3 años (n=19 con miedo al crédito) y el efecto es en parte mecánico (el Nasdaq lleva más semis)


## Fuente
Explicación del mecanismo al usuario (25 y 26-nov). Estudio con datos el 1-dic-2026: `estudio.py` (FRED NASDAQ100, NASDAQNQUSS, NASDAQNQUSB10102010, SP500, DGS2, BAMLH0A0HYM2; 2016-01-04 a 2026-11-27), ejecutado en GitHub Actions; tablas y los 197 episodios en `resultados.md` y `resultados.json`. Lectura: el Nasdaq cae más sobre todo por llevar más semiconductores (beta), no porque baje el 2Y.

