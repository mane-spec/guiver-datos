# Preregistro: ¿aportan las opciones a la intensidad más allá de la volatilidad reciente? (20-dic-2026, antes de calcular)

Viene del consejo 31. Mario preguntó si se les había buscado uso a las opciones; el único uso que sale es la intensidad (día fuerte), y falta comprobar que no sea solo «la volatilidad persiste».

- Protocolo del motor 7 (motor7_v21.py): información del cierre del viernes → cada día hábil de la semana siguiente. Objetivo: día fuerte (clase on u off de la etiqueta v2.1). Validación hacia delante por años, prueba 2016–2026, entrenando con 2008…año−1. Logística L2 (C = 1), variables estandarizadas con el entrenamiento.
- Calendario común a todos (lunes, viernes, inicio y fin de mes, empleo aproximado, día de la semana h1…h5).
- Modelo R (realizada): calendario + log de la media de |nota| de la cesta en las últimas 5 y 20 sesiones + proporción de días fuertes en las últimas 20.
- Modelo O (opciones): calendario + log VIX, percentil del VIX a 1 año, VIX/VIX3M y VIX9D/VIX (mediana del entrenamiento donde falte; VIX9D existe desde 2011).
- Modelo RO: las dos.
- Referencia: frecuencia de días fuertes del entrenamiento.
- **Hipótesis única (α 0,05, una cola, bootstrap por semanas): RO tiene mejor Brier de día fuerte que R.** Si se cumple, las opciones aportan información propia y el criterio para sacar el motor 7 de la sombra será batir en vivo a R, no a v6.9. Si no, lo que se publica es la versión simple (R) y las opciones quedan sin uso demostrado.
- Secundarias (descriptivas): O frente a R; R frente a la frecuencia; por día de antelación (lunes a viernes); 2016–20 y 2021–26.
