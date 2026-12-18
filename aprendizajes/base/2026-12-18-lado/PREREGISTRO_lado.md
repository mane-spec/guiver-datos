# Preregistro del paso 8a: hipótesis del lado (18-dic-2026, antes de mirar 2007–2015 con estas hipótesis)

Aprobado por el consejo. Las dos hipótesis salieron del estudio de 3 años (dic-2023 → dic-2026, etiqueta antigua), así que
2007–2015 es un tramo limpio para ellas. (La «persistencia de off» NO se prueba aquí: se vio mirando 2006–2026 entero.)

- Etiqueta: v2.1 (dias_v21.csv). Muestra: días fuertes de 2007-01-01 a 2015-12-31.
- H1 (CPI alcista): en los días de publicación del CPI (calendario oficial), la proporción de on entre los días fuertes es MAYOR que en el resto de días fuertes.
- H2 (cambio de mes con 2Y al alza → bajada): en el primer y el último día hábil del mes, con el 2Y (DGS2 de FRED) subiendo más de 10 pb en las 5 sesiones hasta la víspera, la proporción de on entre los días fuertes es MENOR que en el resto.
- Prueba: diferencia de proporciones con bootstrap por bloques de mes (4.000 réplicas); IC 95 % bilateral (Bonferroni para 2 hipótesis) entero en la dirección prevista. Un intento por hipótesis, sin variantes de umbral.
- Si una hipótesis pasa, se añade al registro en vivo como bandera (no al informe) y solo se usa en el informe tras confirmarse en vivo. Si no pasa, se descarta.
