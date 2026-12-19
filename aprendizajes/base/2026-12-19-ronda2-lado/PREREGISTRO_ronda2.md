# Ronda 2: buscar una forma de prever el lado on/off (19-dic-2026, 13:45 Madrid, antes de mirar datos)

Mario: «busca una forma de preverlo, dale vueltas, investiga y reinvestiga, quita, añade, pon». Esta ronda prueba
familias que la literatura documenta y que no estaban en las ~90 pruebas anteriores (lado-variables, anexos 1–8;
fuentes-nuevas; intradía; flujos; días previos).

## Objetivo (igual que antes)
- Lado del día completo = signo de la nota de la cesta v2.1 (etiqueta-v2, dias_v21). Pesos: fuerte 2, lateral 1, plano 0,5.
- Información: lo conocido al cierre de la víspera (D-1). El calendario se conoce desde el domingo.
- Periodo principal 2020–2026 con ventana móvil de 6 años; secundario 2012–2026 con todo el pasado.

## Familias nuevas (fijadas aquí)
F1. Calendario documentado:
- (1) semanas pares del ciclo FOMC (Cieslak, Morse y Vissing-Jorgensen 2019: la semana 0 empieza el día antes
  del anuncio; las semanas 0, 2, 4 y 6 suben).
- (2) víspera de festivo en EE. UU. (día antes de un día laborable sin Nasdaq).
- (3) viernes de vencimiento mensual de opciones (tercer viernes).
- (4) semana de vencimiento.
- (5) miércoles de vencimiento del VIX.
- (6) últimos 3 días del trimestre.
- (7) mes del año (categórica, 11 variables).
F2. Estado no lineal de la cesta:
- (8) racha (días seguidos del mismo lado, con signo).
- (9) caída de la cesta desde su máximo de 20 días (suma acumulada de la nota).
- (10) víspera extrema (|nota| ≥ 2) con su signo.
- (11) suma de la nota de 5 días.
- (12) media de la nota de 60 días dividida por su desviación (tendencia/volatilidad, Christoffersen y Diebold 2006).
F3. Cripto como termómetro 24/7:
- (13) BTC del fin de semana (viernes 00:00 UTC a lunes 00:00 UTC) para el lunes.
- (14) BTC del día anterior (UTC) para cualquier día.
Desde 2016, Coinbase Exchange, API pública, por Actions.
F4. Combinación no lineal: gradient boosting (HistGradientBoosting, profundidad 3, 200 árboles, tasa 0,05, sin
ajustar) con TODAS las variables de lado-variables (28) más las de esta ronda; hacia delante por años.

Las subastas del Tesoro y el diferencial HY no entran, porque el histórico de los datos que tenemos empieza en 2023.

## Criterio
- Brier ponderado frente a la mejor referencia (50/50 o constante), bootstrap por semanas, 2000 réplicas.
- Aprueba con p < 0,05/15 (individual; la categórica del mes cuenta como una), mejora en las dos mitades
  (2020–22 y 2023–26) y acierto ponderado por encima de «siempre on». La F4 aprueba con p < 0,05 y las mismas condiciones.
- Si algo aprueba, se congela y va a registro en vivo en sombra; no entra en el informe sin el «sí» de Mario.
