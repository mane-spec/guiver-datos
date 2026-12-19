# Lista corta: cómo intentan ganar a la moneda los profesionales (6 agentes, 19-dic-2026)

| Vía | Qué dice la fuente | ¿Probada aquí? | ¿Se puede probar? |
|---|---|---|---|
| Rebalanceo 60/40 con signo (Harvey, Mazzoleni, Melone 2025) | Bolsa sobreponderada 1 σ → bolsa −16 pb al día siguiente, dura unos 4 días; a fin de mes −17 pb, últimos 4 días | No (solo el dummy de fin de mes) | Sí, con datos del repo. Ronda 5. |
| Gamma de dealers × movimiento de la víspera (Baltussen et al. 2021) | Con gamma negativa, el final del día sigue al día y luego revierte 1–2 días | No | Hace falta el CSV de SqueezeMetrics (no oficial; necesita permiso de Mario). Una réplica independiente dice que el nivel de GEX es casi el VIX. |
| Semanas de liquidación de cupones del Tesoro sin colchón de RRP | Anécdota de 18 de 26 días bajistas; sin estudio | No | Sí con fiscaldata (oficial), bajando el histórico por Actions. Poca potencia (70–90 semanas). |
| Balance de los primary dealers saturado | Capital de intermediarios y carry (He, Kelly, Manela) | No | NY Fed semanal (oficial). Unos 40 casos. |
| Días de BoJ en los cruces del yen (Mueller, Tahbaz-Salehi, Vedolin) | 18 pb los días de BoJ; FOMC +12–17 pb en divisas de tipo alto (1994–2010) | FOMC sí; BoJ no | Faltan las fechas del BoJ (oficial). Unos 120 casos. |
| Filtro de cola del carry (Cenedese, Sarno, Tsiakas) | Tras un mes muy malo y con varianza alta, el siguiente es peor | Parecido (caídas, rachas) | 10–18 casos: solo sirve de veto. |
| AAII / NAAIM contrarios | Sin tasa de acierto publicada a días | No | Fuentes no autorizadas en el repo; 20 casos. |
| Primera media hora → resto del día (Gao et al. 2018) | R² 2 %, replicado en 60 futuros | Resto del día con H1: 54 % frente a 55,5 % | Necesita intradía; no es previsión del domingo. |
| Indicadores de banco (Hartnett Bull&Bear, RAI de Goldman, Pánico/Euforia de Citi) | Horizonte 3–12 meses, 0–2 señales al año; el de Citi no supera una auditoría | No | No sirven a días; datos de pago. |
| CTA, control de volatilidad, recompras, 0DTE, DIX | Sin acierto direccional verificable; el DIX tiene su único test retractado | Tendencia y volatilidad sí | No aportan dirección. |
| Liquidez (Howell, M2 global, liquidez neta) | Predice a 6–12 meses; el modelo liquidez neta→S&P y el M2→BTC fallaron fuera de muestra | Sí | Contexto, no señal. |
| LLM sobre titulares (Lopez-Lira y Tang) | 55–58 % en acciones sueltas, cayendo, y con sospecha de fuga | No | No para una cesta. |

Techo realista según todas las fuentes: 1–2 puntos de acierto sobre la base en el signo diario (Brier ≈ 0,246–0,247).
Los gurús aciertan el 47 % (CXO, 6.582 pronósticos). Los profesionales ganan por amplitud (muchos activos), asimetría
o velocidad, no por el signo de un solo activo.
