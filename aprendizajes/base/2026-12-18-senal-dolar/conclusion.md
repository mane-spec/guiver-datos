# Señal propia del dólar (paso 9) — conclusión (18-dic-2026)

**Veredicto según el protocolo fijado antes: NO VALE.** Los diferenciales a 2 años (EE. UU.–Bund, EE. UU.–Gilt) y los tipos
oficiales (Fed, BCE, BoE) no predicen, con datos del domingo, la dirección diaria ni semanal de EURUSD y GBPUSD mejor que la
frecuencia histórica por día de la semana.

- Día (prueba principal 1, B con reentreno anual, dos pares, 2016–2026): RPS 0,16024 frente a 0,15978 (+0,29 %, peor), IC 95 %
  [+0,00009; +0,00084] → NO VALE. Peor también en cada par, en cada tramo (2023–26 empate), con corte del viernes, con la
  curva AAA del BCE y con el modelo congelado 2007–2015. Probabilidades más extremas de lo real (mal calibrado).
- Semana viernes→viernes (prueba principal 2): 50,1 % de acierto en 1.145 semanas-par, IC 95 % [−2,8; +3,3] pts → NO
  CONCLUYENTE en el papel; en la práctica, sin señal (moneda al aire; inercia 47,5 %, carry 50,5 %).
- Diagnósticos que NO se siguen (consejo): C semanal 52,1 % e A «lado en días fuertes» 52,8 % son esperables por azar tras
  varias variantes × cortes × métricas, y son incoherentes con «solo inercia» (49,3 %).
- Coincide con la literatura (Meese–Rogoff: la dirección de las divisas principales a 1–5 días es casi un paseo aleatorio; el
  carry funciona en carteras y a meses).

## Decisión (consejo del 18-dic, aprobado)
1. Se cierra la dirección del dólar por tipos. En el informe: EUR/USD y GBP/USD «sin señal de dirección»; si se muestra algo,
   la frecuencia histórica por día de la semana rotulada como base, nunca como previsión.
2. No se persigue C semanal ni se reciclan estos datos con más variantes.
3. Lo que sí puede ser útil para el operador es la AMPLITUD (qué día se mueve fuerte, sin lado), sobre todo días de evento.
   Exploratorio (ya mirado, por tanto contaminado; solo orienta): días fuertes |z| ≥ p80 (20 % de base): empleo EE. UU.
   ≈ 26–28 %; días de cambio de la Fed ≈ 44 % (n=43; incluye recortes de emergencia y un cambio no se sabe el domingo);
   jueves/viernes ≈ 23 % frente a 17–19 % lunes–miércoles. Si se prueba: una sola hipótesis, protocolo escrito antes,
   calendario 2007–2026 de TODAS las reuniones Fed/BCE/BoE (con o sin cambio) y empleo/IPC con su hora asignada al día H.10
   (la Fed anuncia a las 14:00 ET, después del mediodía de H.10 → cae en el día siguiente), referencia = lo que ya dé el
   motor 7 de día fuerte (no solo la frecuencia), y regla de parada: si falla, se cierra el dólar.
4. Límites para cualquier uso en vivo: H.10 es el mediodía de NY y se publica los lunes.

Archivos: senal_dolar.py (protocolo en el docstring), resultados_dolar.md/json, datos/ (FRED, Bundesbank, BCE, BoE; descarga.json).
