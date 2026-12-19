# Preregistro — ¿qué variables dan el lado on/off de cada día? (19-dic-2026, escrito ANTES de mirar resultados)

Petición de Mario (19-dic): un motor que diga qué días serán on u off, con el lateral alcista contado como on y el
lateral bajista como off («nunca son neutrales»). Antes de montar nada, probar qué variables tienen ventaja estadística.

## Objetivo
- Lado del día = signo de la nota de la cesta v2.1 (nota > 0 → on; < 0 → off; = 0 se quita). Todos los días cuentan.
- Peso de cada día (el mismo del PR 9): fuerte (on/off) 2, lateral 1, plano 0,5.
- Datos: registro/referencia_dias_v21.csv, 2007-01-01 a 2026-12-11.

## Información permitida
- Principal (la del informe): solo lo conocido al cierre del viernes anterior a la semana prevista. Series semanales
  (NFCI, STLFSI, WALCL, TGA) con una semana de retraso para no usar nada publicado después.
- Secundaria (solo informativa, no decide): lo conocido al cierre de la víspera (D-1).

## Candidatas (fijadas aquí; no se añaden después sin decirlo)
Contexto general: (1) cambio del 2 años en 3 meses (ciclo de tipos), (2) pendiente 10Y−2Y, (3) cambio del balance de
la Fed en 4 semanas, (4) liquidez neta (WALCL − TGA − RRP) en 4 semanas [desde 2016], (5) NFCI y (6) STLFSI4 [desde 2016],
(7) cambio del diferencial BAA−10Y en 20 días, (8) nivel del diferencial BAA−10Y (percentil 1 año),
(9) dólar (media de EUR, JPY, GBP, CAD, CHF, AUD frente al USD) en 20 días, (10) petróleo WTI en 20 días [desde 2016],
(11) percentil del VIX a 1 año, (12) VIX/VIX3M, (13) VIX9D/VIX [desde 2011],
(14) Nasdaq a 20 días, (15) Nasdaq frente a su media de 200 días, (16) nota media de la semana anterior,
(17) nota del viernes.
Catalizadores del día: (18) empleo, (19) IPC, (20) FOMC, (21) fin de mes, (22) primer día del mes, (23) día de la semana.
Contexto × catalizador (la idea de Mario de condicionar): (24) catalizador (empleo/IPC/FOMC) × ciclo de tipos,
(25) catalizador × tendencia del Nasdaq, (26) catalizador × percentil del VIX.

## Método
- Logística (una variable continua estandarizada con el entrenamiento, o la dummy), hacia delante por años: para cada
  año Y de prueba se entrena con todos los años anteriores desde 2007. Años de prueba 2012–2026 (las que empiezan en
  2016 se prueban 2019–2026; VIX9D, 2014–2026).
- Referencias: 50/50 y la constante (frecuencia ponderada de on en el entrenamiento, que es «siempre on» suave).
- Métrica: Brier ponderado de P(on). Mejora = Brier de la mejor referencia − Brier del modelo.
- Incertidumbre: bootstrap por semanas (los días de una semana comparten datos), 2000 réplicas.

## Criterio de aprobado (individual)
1. Mejora > 0 con p unilateral < 0,05 / 26 = 0,002 (corrección por 26 pruebas), y
2. mejora > 0 en las dos mitades del periodo de prueba (hasta 2019 y desde 2020), y
3. acierto ponderado por encima de la constante.

## Combinación
Solo con las que aprueben: logística conjunta con L2 (C = 0,1), mismo esquema hacia delante. Aprueba con p < 0,05 y
las dos mitades. Por control se informa también la combinación con TODAS las candidatas (no decide).

## Regla
Si nada aprueba, no se monta el motor de lado: se dice así, y el lado se queda como escenario condicionado al dato
(empleo frío 82 % off, caliente 70 % on), que no es previsión del domingo.

## Anexo 1 (19-dic-2026, 12:10 Madrid) — periodo reciente, a petición de Mario
Escrito tras ver la prueba 2007–2026 (ninguna de las 26 aprueba; resultados_2007_2026_viernes.json) y ANTES de ver nada
del periodo reciente. Mario: «lo que importa son los últimos 6, 7, 8 años como mucho»; que no se quede fuera ninguna
variable por falta de histórico.
- Prueba principal: años 2020–2026, cada año entrenado SOLO con los 6 años anteriores (ventana móvil; las series que
  empiezan en 2016 entrenan con lo que haya). Mitades para la estabilidad: 2020–2022 y 2023–2026.
- Candidatas nuevas: (27) riesgo geopolítico (índice diario de Caldara e Iacoviello, media de 7 días frente a su
  último año), (28) IA/tecnología (Nasdaq 100 frente al S&P 500, 20 días). Umbral: p < 0,05 / 28.
- Lo demás igual (objetivo, pesos, referencias, bootstrap por semanas, combinación solo con las que aprueben).

## Anexo 2 (19-dic-2026, 12:15 Madrid) — el dato depende del contexto (Mario), antes de mirar
Mario: un IPC no es siempre malo; depende de si estamos en subidas o bajadas, de la actividad, de cómo lo lea la Fed y
de cómo vino el otro dato (empleo flojo con inflación alta…), y puede ir distinto en la divisa que en la bolsa.
Fuente del contexto: biblioteca histórica (aprendizajes/base/2026-12-18-biblioteca/biblioteca.csv: ciclo
«descontado», «qué manda», macro global, liquidez, riesgo de fondo; sorpresa con ALFRED) e ISM de biblioteca_iv.csv.
Aviso: esas capas las puso la IA de memoria; puede haber sesgo de conocer el resultado.
- B1, antes del dato (domingo): en días de IPC y empleo, lado ~ tipo × (ciclo, qué manda, sorpresa del último dato
  del otro tipo, sorpresa del último ISM). Logística L2 (C = 0,3), ventana móvil 6 años, prueba 2020–2026.
- B2, con la sorpresa conocida (plan de reacción, no previsión): «sorpresa sola» (tipo × caliente/frío/en línea)
  frente a «sorpresa × contexto» (+ ciclo, qué manda, otro dato, ISM). Mismo esquema. Se mide por separado en tres
  objetivos: lado de la cesta, bolsa (componente rv) y dólar (fx_USD de la biblioteca, signo).
- Aprueba si mejora a la referencia (B1: 50/50 y constante; B2: «sorpresa sola») con p < 0,05 por bootstrap y en las
  dos mitades (2020–2022 y 2023–2026). Son pocos casos (~170 días de IPC y empleo): se espera poca potencia.

## Anexo 3 (19-dic-2026, 12:10 Madrid) — swing, antes de mirarlo
Mario opera swing: no se mide a una hora. Además del lado del día (cierre a cierre), se mide el lado swing = signo de la
suma de la nota de la cesta del día y los 2 siguientes (D a D+2), peso 1. Se aplica a la prueba principal (reciente)
y a B1/B2. En B2, bolsa = suma del componente rv D..D+2 y dólar = suma de −forex de la cesta D..D+2 (forex de la
cesta > 0 es risk-on, dólar débil frente a las de riesgo), además del fx_USD del día de la biblioteca.
Mismo criterio de aprobado. Las ventanas D..D+2 se solapan: el bootstrap por semanas lo recoge.

## Anexo 4 (19-dic-2026, 12:12 Madrid) — el dato se puede descontar antes y en otros canales, antes de mirarlo
Mario: no es solo el día del dato; puede descontarse los días previos, y no solo en el mercado visible sino en
funding, transmisión, forex y renta variable.
Eventos IPC, empleo y FOMC, 2020–2026, ventana móvil de 6 años. Ventanas: previa D-3..D-1, día D, posterior D+1..D+2,
y completa D-3..D+2. Canales (componentes de la cesta v2.1): forex, rv, crédito, Nasdaq, y funding = SOFR − IORB
(cambio en la ventana; sube = tensión = off; disponible desde ago-2021).
- C1 (domingo): ¿el contexto de la biblioteca (como B1) da el lado de cada canal en la ventana completa y en la previa?
- C2 (víspera, D-1): ¿lo que hizo cada canal en la previa da el lado del canal en D..D+2 (continúa o se da la vuelta)?
  Variables: movimiento previo del mismo canal y de la cesta.
- C3 (descripción, no decide): ¿el movimiento previo de la cesta va en la dirección que luego tomó D..D+2? (acuerdo %).
Aprueba con p < 0,05 / 5 canales = 0,01 y mejora en las dos mitades. Referencia: 50/50 o la constante.

Corrección de Mario (12:11, antes de ver ningún resultado del anexo 4): la previa no es de 3 días, sino desde que se
publica la previsión: del lunes de la semana del dato a la víspera (D-1). Si el dato cae en lunes no hay previa y el
evento no entra en C2. Ventana completa = lunes..D+2. Como variante secundaria (a veces se descuenta semanas antes),
previa larga = 10 sesiones antes del dato (D-10..D-1).

## Anexo 5 (19-dic-2026, 12:35 Madrid) — solo los días de alta convicción (propuesto en el consejo 24), antes de mirarlo
En vez de forzar un lado cada día, el modelo solo «habla» cuando se separa de la constante: |P(on) − constante| ≥ 0,08.
Modelos: las dos combinaciones de control (todas las largas; todas desde 2016) y cada variable individual, periodo
2020–2026 con ventana de 6 años, lado del día y swing. Aprueba si cubre ≥ 10 % de los días y su acierto en esos días
supera al de la constante en esos mismos días con p < 0,05 / (número de modelos), bootstrap por semanas.

## Anexo 6 (19-dic-2026, 12:40 Madrid) — el lado del régimen, no del día, antes de mirarlo
Mario: «he tradeado pro risk-off según mi análisis y me ha funcionado». Sus operaciones (posiciones.csv en
2026-12-19-operaciones-mario) tienen esperanza positiva y casi todas son risk-off. Lo que falta por probar es el
horizonte en el que él opera: el lado de la semana siguiente y el de las 2 y 3 semanas siguientes.
- Objetivo: signo de la suma de la nota de la cesta v2.1 de lunes a viernes de la semana siguiente (H=1), y de las
  2 y 3 semanas siguientes (H=2, H=3). Una observación por semana, con lo conocido el viernes.
- Mismas 28 variables (sin las del día: catalizadores y día de la semana) más la combinación de todas (L2, C=0,1).
- Periodo principal 2020–2026, ventana de 6 años; secundario 2012–2026.
- Para H=2 y H=3 las semanas se solapan: bootstrap por bloques de 4 semanas.
- Aprueba con p < 0,05 / 28 (individual) o p < 0,05 (combinación), mejora en 2020–22 y en 2023–26, y acierto por
  encima de la constante.

## Anexo 7 (19-dic-2026, 13:00 Madrid) — día completo con lo sabido en la víspera, antes de mirarlo
Mario: «el día completo». Mismo diseño que el anexo 1 (2020–2026, ventana de 6 años, 28 variables + catalizadores +
cruces, mismo criterio), pero con la información al cierre de D-1 (modo «vispera» del script) en vez del viernes.

## Anexo 8 (19-dic-2026, 13:27 Madrid) — idea de Mario: tendencia mensual + días intensos a favor, antes de mirarlo
Mario: medir si la tendencia es risk-on u off a nivel mensual y que los días intensos vayan en esa dirección, con el contexto.
- T1 (persistencia): lado del mes siguiente (signo de la suma de la nota v2.1 de los próximos 21 días hábiles, una
  observación por mes) frente al signo de los 21 días anteriores. Referencias: 50/50 y la frecuencia de on.
- T2 (días intensos a favor): en los días fuertes (on/off), ¿el lado coincide con la tendencia de los 20 días hábiles
  anteriores (signo de la suma de la nota hasta D-1)? Se compara el acierto con «siempre on» en esos días. También en
  todos los días con lado (pesos 2/1/0,5).
- T3 (con contexto): T2 separando por el ciclo de tipos (2Y a 3 meses: sube > 25 pb / estable / baja > 25 pb).
Periodos 2007–2026 y 2020–2026. Aprueba T1 o T2 si mejora a la mejor referencia con p < 0,05 (bootstrap por meses) y en
las dos mitades. T3 es descriptivo.
