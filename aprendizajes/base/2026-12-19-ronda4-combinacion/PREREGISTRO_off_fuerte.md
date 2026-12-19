# Anexo a la ronda 4: ¿se puede prever cuándo un día fuerte será off? (19-dic-2026, 16:20 Madrid, antes de calcularlo)

Consejo 29 (tras la ronda 4, que no aprobó): cerrar el lado diario y hacer UNA sola prueba más, la que encaja con cómo
opera Mario (swing, casi siempre off): el lado de los días fuertes. Los revisores exigen que la referencia no sea la
moneda sino «intensidad × reparto fijo», para que no sea volatilidad reempaquetada.

- Muestra: solo los días fuertes (clase on u off de la v2.1), 2012–2026, entrenamiento desde 2007 hacia delante por años.
- Objetivo: y = 1 si el día fuerte es off.
- Referencia: la frecuencia de off entre los días fuertes del entrenamiento (reparto fijo).
- Dos variantes (α = 0,025 cada una), con información del viernes anterior:
  V1: el índice compuesto C de la ronda 4 (hipótesis: C bajo, más off).
  V2: el percentil del VIX a 1 año (hipótesis del efecto apalancamiento: VIX alto, más off entre los fuertes).
  Logística de una variable con el signo impuesto (si sale al revés, se usa la referencia).
- Aprueba con mejora de Brier > 0, p < 0,025 (bootstrap por bloques de 4 semanas), en 2012–19 y en 2020–26.
- Potencia: unos 600 días fuertes de prueba; error típico ≈ 2 puntos; solo se detecta una diferencia de ≥ 8 puntos.
- Descriptivo: % off entre los fuertes por tercil de C y de VIX, y en los 2 días tras un FOMC.
- Si no aprueba, P(off fuerte) = intensidad × reparto fijo, y no se abre nada más.
