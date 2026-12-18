# Preregistro del paso 7 (escrito el 18-dic-2026, ANTES de ver ningún dato de Cboe ni del calendario oficial)

Aprobado por el consejo (5 asesores + 5 revisores). No se cambia después de ver resultados.

## Referencia
- Motor 7 v2.1 (motor7_v21.py, commit 769e911): P(día fuerte) logística con VIX (log, percentil 1 año, VIX/VIX3M) + lunes, viernes,
  inicio/fin de mes, empleo (regla BLS aproximada), h1–h5; recalibración de Platt con los 5 últimos años; lado y neutrales por reparto histórico.
- Chequeos superados (chequeo_motor7_v21.py): frente a la frecuencia de los 5 años anteriores, Brier de día fuerte −1,45 %,
  IC 90 % [−0,003; −0,001] por semanas y por meses; frente a «solo calendario + Platt», −1,2 % [−0,0024; −0,0008] (el VIX aporta);
  mejora en 10 de 11 años (2022: −0,9 %); decil alto 25 → 27 % real, decil bajo 11 → 11 %.

## Métrica, validación y criterio
- Métrica principal: Brier de P(día fuerte). Freno: RPS de 5 clases (no puede empeorar). Calibración: el quintil alto a ≤ 3 puntos de lo real.
- Validación hacia delante por años, 2016–2026 (entrena con todo lo anterior). IC por bootstrap de bloques de MES.
- Un bloque entra si su diferencia de Brier frente a la referencia vigente tiene el IC 95 % bilateral (= 97,5 % unilateral, Bonferroni
  para 4 pruebas) entero por debajo de 0, el RPS no empeora y la calibración cumple. Si entra, pasa a ser la referencia del bloque siguiente.
- Un intento por bloque, con la transformación fijada aquí. Si falla, se descarta sin variantes.

## Bloques, en este orden
1. Calendario oficial: FOMC (solo reuniones programadas, conocidas de antemano; sin las de emergencia), CPI y Employment Situation
   (fechas oficiales de publicación). Sustituye a la regla aproximada de empleo; añade fomc y cpi. (Corrección de datos.)
2. VIX9D/VIX al cierre del viernes. Cboe lo publica desde 2011: la referencia se reajusta en la misma muestra (2011→) para comparar.
   Antes de probar se anota su correlación con VIX/VIX3M; se añade tal cual aunque sea alta.
3. VVIX (log) al cierre del viernes.
4. SKEW al cierre del viernes.

## Paso 7b: reparto on/off según v6.9 (idea del usuario)
- Lo que la idea tiene de nuevo es solo q = P(on | día fuerte): quitar probabilidad al neutral cuando se anticipa movimiento ya lo hace P(día fuerte).
- Sustituto reproducible de v6.9: sus factores de crédito (hy_ge_15, hy_5_15, hy_le_m10, ccc_ge_40) con BAMLH0A0HYM2 y BAMLH0A3HYC de FRED,
  umbrales sin tocar, con el retraso real del viernes, pasados por probabilidades() → q = on/(on+off).
- Comparación: mismos días fuertes (dic-2023 → dic-2026), Brier binario de on frente a off, q de v6.9 frente a q de los 5 años anteriores
  (≈ 57 % on, no 50/50). Un intento. Si el IC 90 % por meses cruza 0, se queda la q histórica. Con ~115 días fuertes lo esperable es «no concluyente».

## Juez final
2016–2026 ya se ha usado para elegir la etiqueta y la recalibración. Lo que entre en el paso 7 se confirma con un registro en vivo:
previsiones congeladas y con fecha cada domingo, sin tocar el modelo, evaluadas al cerrar cada semana.
