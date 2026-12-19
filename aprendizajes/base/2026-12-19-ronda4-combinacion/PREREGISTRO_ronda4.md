# Ronda 4: una sola combinación de señales débiles con el signo fijado por la literatura
(19-dic-2026, 15:35 Madrid, escrito ANTES de calcular nada de esta ronda)

Mario: «queda mejorar eso [el lado], ya sea con GLI, buscando cómo se puede prever, con multiagente». Tres agentes
revisaron la literatura (signo diario, liquidez global, método). Conclusiones que fijan este diseño:
- No hay ningún predictor publicado que mejore el signo diario más de 2–3 puntos; lo documentado está en 1–3 semanas
  o meses y viene de la volatilidad y de primas de riesgo (Christoffersen y Diebold 2006).
- Con ~130 pruebas, se esperan ~13 con p < 0,10 por azar: las «pistas vivas» (p 0,06–0,12) son lo esperable sin señal.
- Lo único que la literatura dice que funciona con señales débiles es combinarlas a pesos iguales, con el signo puesto
  antes y encogido hacia la base (Rapach, Strauss y Zhou 2010; Timmermann 2006; Campbell y Thompson 2008). Eso NO se ha
  probado: las combinaciones anteriores (logística L2 y boosting) estimaban un peso por variable y sobreajustaban.

## A. Prueba principal: índice compuesto a pesos iguales
Información: cierre del viernes anterior (lo que tiene el informe del domingo); balances con 1 semana de retraso.
Diez señales, cada una con el signo que dice la literatura (no el que salió en nuestras pruebas):
| # | Señal | Signo hacia on | Fuente del signo |
|---|---|---|---|
| 1 | percentil del VIX a 1 año | − | Christoffersen-Diebold: menos volatilidad, más P(subir) |
| 2 | Nasdaq frente a su media de 200 días | + | momentum de series temporales (Moskowitz, Ooi, Pedersen 2012) |
| 3 | media de la nota de la cesta en 60 días | + | ídem, sobre la propia cesta |
| 4 | cambio del 2 años en 3 meses | − | ciclo de tipos |
| 5 | dólar (6 divisas) en 13 semanas | − | Shin / Avdjiev et al. 2019: dólar fuerte, menos capacidad de riesgo |
| 6 | petróleo WTI en 13 semanas | + | Bakshi y Panayotov 2013 (materias primas y carry) |
| 7 | diferencial BAA−10Y en 20 días | − | crédito |
| 8 | prima de varianza (VIX² − realizada 21 d), percentil 1 año | + | Bollerslev, Tauchen y Zhou 2009 |
| 9 | GLI (Fed neta + BCE + BoJ en USD) en 13 semanas | + | Howell; la idea de Mario |
| 10 | NFCI, cambio en 4 semanas | − | condiciones financieras |
Cada señal se estandariza con la media y la desviación de su pasado (ventana expansiva, mínimo 2 años), se recorta a
±3 y se multiplica por su signo. Índice C = media de las disponibles (mínimo 6).
Modelo: P(on) = logística(a + b·C), con a y b estimados solo con el pasado (por años, hacia delante) y b ≥ 0 (si sale
negativo se usa 0, es decir, la constante). Un solo parámetro libre además de la base.

Objetivos (3 variantes, α = 0,05/3 = 0,0167 cada una):
- A1: lado de la semana siguiente (signo de la suma de la nota v2.1 de lunes a viernes). Una observación por semana.
- A2: lado de cada día de la semana siguiente, con los pesos del PR 9 (fuerte 2, lateral 1, plano 0,5).
- A3: lado de las 3 semanas siguientes (solapadas).
Periodo de prueba 2012–2026 (entrenamiento desde 2007). Se informa aparte 2018–2026 (el periodo que le importa a Mario)
y las mitades 2012–19 y 2020–26.

Puntuación y criterio (todo tiene que cumplirse):
1. Brier frente a la mejor referencia (moneda o la constante del entrenamiento), p unilateral < 0,0167 con bootstrap por
   bloques de 4 semanas (2000 réplicas).
2. Mejora en las dos mitades.
3. Pendiente de calibración entre 0,5 y 1,5 (regresión de y sobre la P prevista).
4. Regla de tamaño (la misma de la tanda final) con esperanza positiva en las dos mitades.
Se informa también el acierto frente a «siempre on» y la prueba de Pesaran-Timmermann.
Aviso de honradez: no hay muestra virgen. 8 de las 10 señales ya se miraron una a una en este mismo periodo; los signos
vienen de la literatura para no elegir con lo visto. Si aprueba, solo vale como candidata para la sombra en vivo.
Potencia: como en la tanda final, solo se detecta una ventaja de ≥ 6–7 puntos semanal y ≥ 4–5 diaria.

## B. Réplicas fuera de muestra de dos pistas vivas (α = 0,05/2 = 0,025 cada una, una cola)
- B1, viernes de vencimiento mensual (44 % on frente al 55 % en 2012–26): se repite en 1996–2011 con la cesta de
  sustitución de la tanda final (Nasdaq + AUDJPY, z con σ60), donde hay datos. Hipótesis: menos on que el resto de días.
- B2, días tras un FOMC (D+1 a D+2, 41 % on en 2018–26): se repite en 2007–2017 con la v2.1. Hipótesis: menos on que el
  resto de tramos de 2 días.
Bootstrap por semanas. Si no se replican, se quitan de la lista de pistas.

## C. Descriptivo (no decide): por qué v6.9 da 0,275
Con el historial de v6.9 (2026-12-19-motor7-vs-v69): Brier de lado tal cual, encogido hacia el 55 % con λ = 0,5 y 0,25, y
la constante. Solo para explicar a Mario cuánto de ese 0,275 es exceso de confianza. Son ~28–40 días: sin valor de prueba.

## Regla de parada
Si A no aprueba, la combinación tampoco da el lado, y con ella se agota lo que la literatura propone con datos
públicos. No se abren más familias de variables: lo que quede (GEX de dealers, correlación implícita, RORO del KC Fed)
se anota como «posible, efecto publicado ≤ 1–2 puntos, no detectable con nuestros datos». El producto queda en
intensidad + escenarios + contexto de liquidez, con el lado = base (≈ 55 % on).
