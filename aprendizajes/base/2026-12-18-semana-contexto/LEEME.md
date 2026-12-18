# Lectura caso por caso de la semana del dato (18-dic-2026, petición de Mario)

Mario preguntó: «¿has analizado dato por dato según el contexto de cada cosa?». Las pruebas de mechas anteriores eran reglas iguales para todos los casos. Esta sí es caso por caso.

## Cómo se hizo
- 50 fichas, una por IPC y NFP entre oct-2024 y dic-2026, construidas con construir.py. Cada una lleva:
  - el contexto en tiempo real de la víspera (fase 2);
  - el consenso y el dato anterior;
  - el recorrido de cada día de la semana con mechas (USDX, EURUSD, USDJPY, AUDJPY, NAS100 y VIX) hasta las 14:30.
- No llevan el resultado.
- Las leyeron 5 agentes con el método de Mario (prompt_lectura_semana.md). La puntuación está en puntuar.py.

## Resultado (resultados.json, casos.csv)
- Muestra contaminada (oct-2024 a jun-2026, la IA ya conoce lo que pasó; reconocieron la fecha en 29 de 38): lado 76 %, sorpresa 83 %. Es memoria, no lectura: no vale.
- Muestra limpia (jul a dic-2026, 12 casos):
  - P(on) siempre entre 0,43 y 0,55. Sin lado.
  - Lado: 4/9.
  - Sorpresa: 3/6.
  - Lo que «descontaba la semana» coincide con el dato en 2/9.
  - Escenario con la sorpresa ya conocida: 6/9. En el IPC, un dato caliente dio off en los 4 casos.
- Consejo 19, unánime:
  - Esto no demuestra que el método de Mario falle ni que funcione. Mide a una IA imitándole, con n=9.
  - Lo único útil es el mapa condicional para reaccionar tras el dato.
  - La prueba justa es la lectura del propio Mario, escrita con hora antes de cada dato, en el registro en vivo de 2027. Hay que fijar de antemano n ≥ 40 y el acierto que contaría como éxito, y compararla con «siempre on».
