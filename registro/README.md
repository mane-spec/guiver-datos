# Registro en vivo del motor nuevo

Juez final del motor (motor 7 v2.1 + VIX9D/VIX), aprobado por el consejo el 18-dic-2026. Detalles y criterios de parada en la cabecera de `registro.py`.

- `prevision/AAAA-MM-DD.json` (lunes de la semana prevista): escrito el domingo con datos hasta el viernes; no se reescribe nunca.
- `cierre.csv`: solo se añaden filas, cuando el forex H.10 de FRED (≈ 1 semana de retraso) permite etiquetar el día. Sin forex, el día queda PENDING.
- `evaluacion.json`: Brier de P(día fuerte) frente a la frecuencia de 5 años y proporción de on entre días fuertes.
- `referencia_dias_v21.csv` y `motor_final_coef.json`: copias congeladas de la rama `estudio-base` (etiqueta v2.1 y coeficientes).
- La etiqueta recalculada debe coincidir al 100 % con la referencia en los últimos 60 días comunes (`--selftest`); si no, no se cierra nada.

## Lado del régimen en sombra (19-dic-2026)
- Petición de Mario: un sistema que diga el lado. Ninguna variable aprobó el preregistro (estudio-base, `aprendizajes/base/2026-12-19-lado-variables/`). La mejor pista es el ciclo de tipos a 2–3 semanas (p 0,013 frente a un umbral de 0,0018), así que se registra **en sombra** para validarla con semanas nuevas.
- `lado_regimen_coef.json` (congelado): P(on) de la suma de la nota de las 2 semanas siguientes según el cambio del 2Y en 63 sesiones. Entrenado con las semanas de 2020-12 a 2026-11.
- Cada `prevision/*.json` lleva el bloque `lado_regimen_sombra`: P(on) de 2 semanas, el lado, P(on fuerte) y P(off fuerte) por día (intensidad del motor 7 × régimen) y el funding SOFR − IORB (solo se apunta).
- `cierre_lado.csv` y `evaluacion_lado.json`: Brier frente a 50/50 y a la frecuencia de on del entrenamiento. No cambia nada de lo oficial.
