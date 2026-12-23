# Registro en vivo del motor nuevo

Juez final del motor (motor 7 v2.1 + VIX9D/VIX), aprobado por el consejo el 18-dic-2026. Detalles y criterios de parada en la cabecera de `registro.py`.

- `prevision/AAAA-MM-DD.json` (lunes de la semana prevista): escrito el domingo con datos hasta el viernes; no se reescribe nunca.
- `cierre.csv`: solo se añaden filas, cuando el forex H.10 de FRED (≈ 1 semana de retraso) permite etiquetar el día. Sin forex, el día queda PENDING.
- `evaluacion.json`: Brier de P(día fuerte) frente a la frecuencia de 5 años y proporción de on entre días fuertes.
- `referencia_dias_v21.csv` y `motor_final_coef.json`: copias congeladas de la rama `estudio-base` (etiqueta v2.1 y coeficientes).
- La etiqueta recalculada debe coincidir al 100 % con la referencia en los últimos 60 días comunes (`--selftest`); si no, no se cierra nada.
- `sombra/saldo.csv` (`saldo_semana.py`, en prueba desde el 22-dic-2026): una fila por semana con el saldo de sorpresas de funding de la semana anterior (SOFR − IORB publicado menos el previsto esa mañana en `sombra/nivel.csv`). Negativo = mejor de lo previsto = a favor de los pares de riesgo. La lectura tiene cuatro estados y ninguno neutral (a favor, algo a favor, algo en contra, en contra); el motor la enseña en `resultado.lectura_domingo`. No se reescribe ni cambia ninguna probabilidad.
- `sombra/lectura.csv` (`lectura_semana.py`, en prueba desde el 23-dic-2026): la lectura del domingo completa, una fila por semana que no se reescribe: ciclo de la Fed, saldo, tensión prevista, estado final, lado, qué pares y la probabilidad de lado del estado. El sesgo vale toda la semana; los avisos de tensión de cada mañana (`sombra/nivel.csv`, modo «mañana») van aparte y no lo cambian. Se escribe el domingo a las 07:13 UTC (paso añadido a la ejecución del domingo de `registro.yml`, `cuando` = domingo) o, si esa falla, el lunes a las 13:10 UTC con la misma información.
- `sombra/brier_capas.csv` (`brier_capas.py`, en prueba desde el 23-dic-2026): un Brier por capa contra lo que cada una prevé (financiación → día de tensión; opciones → día fuerte; lectura del domingo → lado del día), con su referencia. Se reescribe entero: es un resumen.
