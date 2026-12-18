# Registro en vivo del motor nuevo

Juez final del motor (motor 7 v2.1 + VIX9D/VIX), aprobado por el consejo el 18-dic-2026. Detalles y criterios de parada en la cabecera de `registro.py`.

- `prevision/AAAA-MM-DD.json` (lunes de la semana prevista): escrito el domingo con datos hasta el viernes; no se reescribe nunca.
- `cierre.csv`: solo se añaden filas, cuando el forex H.10 de FRED (≈ 1 semana de retraso) permite etiquetar el día. Sin forex, el día queda PENDING.
- `evaluacion.json`: Brier de P(día fuerte) frente a la frecuencia de 5 años y proporción de on entre días fuertes.
- `referencia_dias_v21.csv` y `motor_final_coef.json`: copias congeladas de la rama `estudio-base` (etiqueta v2.1 y coeficientes).
- La etiqueta recalculada debe coincidir al 100 % con la referencia en los últimos 60 días comunes (`--selftest`); si no, no se cierra nada.
