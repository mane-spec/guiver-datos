# Ronda 2 del lado on/off (19-dic-2026)

Preregistro: PREREGISTRO_ronda2.md. Prueba: ronda2.py (víspera, día completo). Resultados: r2_reciente.json (2020–26, ventana 6 años) y r2_largo.json (2012–26).
Umbral individual p < 0,0033 (0,05/15), mejora en las dos mitades y acierto por encima de «siempre on».

| Variable | 2020–26 mejora (p) | 2012–26 mejora (p) |
|---|---|---|
| Semanas pares del ciclo FOMC | −0,00030 (0,80) | −0,00012 (0,82) |
| Víspera de festivo | −0,00048 (0,94) | −0,00014 (0,92) |
| Viernes de vencimiento de opciones | +0,00092 (0,12) | +0,00022 (0,10) |
| Semana de vencimiento | negativa | negativa |
| Vencimiento del VIX | −0,00022 (0,70) | −0,00020 (0,93) |
| Fin de trimestre | negativa | negativa |
| Mes del año | −0,00114 (0,90) | −0,00158 (0,99) |
| Racha, caída 20 d, nota 5 d, tendencia/vol 60 d, víspera extrema | ≈ 0 o negativa | ≈ 0 o negativa |
| BTC del día anterior | +0,00090 (0,063) | +0,00056 (0,062) |
| BTC del fin de semana (lunes) | +0,00009 (0,47) | −0,00114 (0,90) |
| Gradient boosting con todo (≈45 variables) | −0,019 (1,0); acierto 51,6 % vs 54,8 % | −0,0096 (1,0); 53,0 % vs 54,9 % |

Nada aprueba. Descriptivo 2012–26: el viernes de vencimiento mensual acaba on el 44 % (179 días) frente al 55 % del resto; no llega al umbral. El modelo no lineal sobreajusta y empeora.
Pistas que siguen vivas (no aprobadas): BTC del día anterior, viernes de vencimiento, funding con contexto (lado-variables) y ciclo de tipos a 2–3 semanas (anexo 6).
