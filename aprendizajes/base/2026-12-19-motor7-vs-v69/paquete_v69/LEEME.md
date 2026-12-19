# Paquete v6.9 para la comparación con el motor 7 (corte de datos: 19-dic-2026)

Sale todo del proyecto REPORTES POR PARTES. Los `originales/` son el contenido íntegro de cada archivo, con los mismos valores sin redondear; solo se ha rehecho la sangría del JSON. Los CSV numerados se generan con código a partir de esos originales.

| Punto pedido | Archivo |
|---|---|
| 1 | `originales/historial.json` · `1_dias_probabilidades_y_resultado.csv` · `0_semanas_resumen.csv` |
| 2 | `originales/evaluacion_<lunes OBJ>.json` (5) · `2_canales_cesta_por_dia.csv` |
| 3 | `3a_tabla_v_senal_por_capa_y_semana.csv` · `3b_marcador_capas_oficial_2026-12-14.csv` · `originales/marcador_capas_2026-12-14.json` |
| 4 | `4_funding_por_dia.csv` |
| 5 | `5_pistas_paralelas_por_dia.csv` |
| 6 | `6_factores_por_dia.csv` (columnas `motor_antes_ajuste` también en el 1) |
| 7 | `7_metodo_v6.9.md` |

## Lo que no existe (no se ha reconstruido)
- **Semana del 14 al 18-dic:** las probabilidades están emitidas, pero no hay resultados. Llegan con el informe del corte del 20-dic.
- **`evaluacion.json` de REV 26–30 oct y 2–6 nov:** las carpetas `semanas/2026-11-02` y `semanas/2026-11-09` no están en el proyecto. De esos 10 días solo hay lo del historial: resultado, dirección, tramo y pistas, pero ni notas por canal ni % del S&P.
- **Semana de prueba 26–30 oct (emisión v6.1):** no tiene corte, base ni modo. Va en el CSV 1 con la columna de corte vacía.
- **Marcador de capas oficial:** solo existe una semana (REV 7–11 dic; P-065d se introdujo el 6-dic). Las señales de la Tabla V solo existen desde el corte del 22-nov. Los cortes del 31-oct, 7-nov y 14-nov no tienen `parte3.md` en el proyecto.
- **Funding:**
  - `tension_prevista` y el veredicto oficial solo existen del 30-nov al 11-dic.
  - Para el resto, el CSV 4 trae los datos crudos y la dirección emitida cada día (`settle_neto_absorcion20`, `fin_mes`…), sin veredicto.
  - `tenso_calculado` aplica la definición del P-065 a los tipos del historial; es un cálculo, no un dato del informe.
  - El 11-nov (Veterans Day) no tiene fila y el 11-dic no tiene SOFR.
- **Pistas:** la evaluación de REV 26–30 oct no tiene Brier por día.

## Incoherencias del registro (se dejan tal cual)
- **10-dic:** se publicó 33/41/26 tras un ajuste manual, pero la evaluación de dirección y el Brier usaron 35/31/34, que es lo que daba el motor. Están las dos cifras en el CSV 1.
- **Provisionales del 11-nov y el 13-nov:** están en `evaluacion_2026-11-16.json`, pero no en `historial.json`. El CSV 1 las toma de la evaluación.
- **13-nov:** la Parte 3 del corte del 22-nov dice que se completó con crédito, pero el historial sigue teniéndolo como «nc».
- **Texto de la nota de dirección:** dice que el tramo depende del S&P (±0,25 %), pero el motor usa primero la nota de la cesta y el S&P solo cuando la cesta no trae tramo.
- **Base de la semana del 13-dic:** se emitió con 25/55/20 aunque `base_vigente` del historial es 20/60/20.
