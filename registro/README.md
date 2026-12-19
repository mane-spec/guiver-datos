# Registro en vivo del motor nuevo

Juez final del motor (motor 7 v2.1 + VIX9D/VIX), aprobado por el consejo el 18-dic-2026. Detalles y criterios de parada en la cabecera de `registro.py`.

- `prevision/AAAA-MM-DD.json` (lunes de la semana prevista): escrito el domingo con datos hasta el viernes; no se reescribe nunca.
- `cierre.csv`: solo se añaden filas, cuando el forex H.10 de FRED (≈ 1 semana de retraso) permite etiquetar el día. Sin forex, el día queda PENDING.
- `evaluacion.json`: Brier de P(día fuerte) frente a la frecuencia de 5 años y proporción de on entre días fuertes.
- `referencia_dias_v21.csv` y `motor_final_coef.json`: copias congeladas de la rama `estudio-base` (etiqueta v2.1 y coeficientes).
- La etiqueta recalculada debe coincidir al 100 % con la referencia en los últimos 60 días comunes (`--selftest`); si no, no se cierra nada.

## Informe semanal con lo que funciona (19-dic-2026)
- `informe.py` corre después de `--prever` y escribe `prevision/<lunes>_informe.md` y `_informe.json` (la base del HTML).
- Contenido: por día, los catalizadores, la intensidad del motor 7 (P de día fuerte frente a la base de 5 años) y el plan de reacción por dato (`escenarios_dato.json`).
- El lado antes del dato sale como «sin lado demostrado». No calcula probabilidades nuevas.

## Liquidez (GLI) y pistas en sombra (19-dic-2026)
`liquidez.py` añade al informe una línea de contexto: GLI de sustitución (Fed neta + BCE + BoJ en USD), su fase
(expansión/contracción, acelerando/frenando) y si «acompaña al on». No es señal demostrada (estudio-base,
2026-12-19-gli-ciclo: nada aprueba; giro al alza a 2 meses p 0,07). Además escribe una vez por semana
`prevision/<lunes>_pistas.json` con lo que dirían las pistas que no aprobaron (GLI, 2Y con bolsa, días tras FOMC,
viernes de vencimiento), antes de la semana, para validarlas con datos nuevos.
