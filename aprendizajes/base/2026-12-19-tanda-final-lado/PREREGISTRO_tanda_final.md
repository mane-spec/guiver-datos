# Tanda final del lado on/off (consejo 27) — 19-dic-2026, 13:55 Madrid, ANTES de bajar o mirar los datos nuevos

Veredicto del consejo 27: una última tanda de pruebas con presupuesto de α fijo, potencia calculada antes, puntuación
probabilística y regla de parada. Si nada pasa, se cierra la búsqueda del lado y el producto queda en intensidad +
escenarios (on por defecto con su confianza; off solo con una regla aprobada).

## Presupuesto de α (total 0,05, Bonferroni)
| Prueba | α | Variantes | α por variante |
|---|---|---|---|
| P1 tendencia por activo | 0,0125 | 6 (20 y 60 días × H = 1, 2, 3 semanas) | 0,0021 |
| P2 deriva después del dato | 0,0125 | 2 (reacción del día; reacción × sorpresa) | 0,0063 |
| P3 prima de riesgo de varianza | 0,0125 | 3 (H = 1, 2, 3 semanas) | 0,0042 |
| P5 réplica del 2Y bajando en 1986–2011 | 0,0125 | 2 (H = 2, 3 semanas) | 0,0063 |
P4 (noche frente a sesión) ya está hecha en 2026-12-19-intradia-lado: con lo que hizo Asia hasta las 09:00, lo que queda
del día se acierta el 54 % frente al 55,5 % de la constante. No hay H1 anteriores a 2024 para repetirla con más
historia, así que no gasta α y se da por no aprobada.

## Puntuación (las dos tienen que salir bien)
1. Brier ponderado de P(on) frente a la mejor referencia (50/50 o la constante del entrenamiento), bootstrap por
   bloques de 4 semanas (2000 réplicas), p unilateral < α de la variante, y mejora en las dos mitades.
2. Esperanza de una regla de tamaño: posición = clip(2·(P − constante)/0,2, −1, 1) (largo si P supera la constante,
   corto si queda por debajo), multiplicada por la suma de la nota de la cesta en el horizonte. Media por periodo > 0
   en las dos mitades. Se informa también el resultado de «siempre on» como comparación, pero no se exige ganarle en acierto.

## Potencia (calculada antes)
- Semanal 2012–2026, H = 1: unas 750 semanas sin solapar. Error típico del acierto ≈ √(0,25/750) = 1,8 puntos. Con
  α = 0,002 y potencia del 80 %, el efecto mínimo detectable es ≈ (2,88 + 0,84) × 1,8 ≈ 6,7 puntos de acierto
  (≈ 0,006 de Brier). Con H = 2–3 las semanas se solapan y el efectivo baja a la mitad o un tercio: ≈ 9–12 puntos.
- P2: unos 480 datos (empleo e IPC 2007–2026): error típico 2,3 puntos, efecto mínimo ≈ 8 puntos.
- P5: unas 1.300 semanas en 1986–2011: efecto mínimo ≈ 5 puntos.
- Conclusión previa: solo se pueden detectar efectos grandes. Si no sale nada, la ventaja real, si existe, es menor
  que esto y no se puede demostrar con datos públicos diarios en un plazo razonable.

## P1. Tendencia por activo (momentum de series temporales)
- Activos de la cesta con historia diaria en FRED: AUDJPY, NZDJPY, EURJPY, CADJPY, EURCHF, USDJPY, AUDUSD (cruces
  calculados con las DEX), Nasdaq Composite. Orientados en sentido risk-on (sube = on).
- Señal del viernes: media de los signos del rendimiento de cada activo en 20 días (variante a) o 60 días (variante b).
- Objetivo: signo de la suma de la nota v2.1 de las H semanas siguientes (como el anexo 6). Logística hacia delante
  por años, 2012–2026 con todo el pasado desde 2007 (mitades 2012–19 y 2020–26).

## P2. Deriva después del dato
- Días de empleo e IPC de la biblioteca (2007–2026), con la sorpresa (caliente / fría / en línea).
- Objetivo: signo de la suma de la nota de D+1 a D+3. Empieza al cierre del día del dato, así que no tiene la fuga de
  las 14:30. Variante a: signo de la nota de D (¿sigue o se da la vuelta?). Variante b: nota de D × sorpresa.
- Logística hacia delante por años desde 2012 (entrenamiento desde 2007); bootstrap por datos.

## P3. Prima de riesgo de varianza
- VRP = VIX² − (volatilidad realizada del Nasdaq a 21 días, anualizada, en puntos)²; percentil a 1 año. Con H1 solo
  habría 2024–2026, así que se usa la realizada diaria (como Bollerslev, Tauchen y Zhou 2009).
- Objetivo: signo de la suma de la nota de las H semanas siguientes al viernes. Mismo método que P1.

## P5. Réplica del 2Y bajando, 1986–2011
- La pista (anexo 6): con el 2Y bajando más de 25 pb en 3 meses, 73–78 % on a 2–3 semanas en 2020–26.
- Cesta de sustitución, porque la v2.1 empieza en 2006: media de los z (σ60) del Nasdaq y del AUDJPY. Antes de usarla se
  comprueba su acuerdo de signo semanal con la v2.1 en 2007–2026 (se informa).
- Prueba confirmatoria (una cola, en la dirección de la pista): % on con 2Y −25 pb frente al resto, en 1986–2011, H = 2 y
  3, bootstrap por bloques de 4 semanas. También logística hacia delante (Brier y regla de tamaño).
- Descriptivo: separar el 2Y bajando con la bolsa cayendo en esos 3 meses (susto de crecimiento) del 2Y bajando con la
  bolsa subiendo (alivio de inflación).

## Regla de parada
Si ninguna variante aprueba las dos puntuaciones, se cierra la búsqueda del lado con datos públicos. Lo que apruebe se
congela y va en sombra, sin tocar el informe sin el «sí» de Mario.
