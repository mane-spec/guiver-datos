# Ronda 5 (19-dic-2026): cómo lo hacen los profesionales y prueba del rebalanceo 60/40

LISTA_CORTA.md: las vías que salieron de 6 agentes, con lo que dice cada fuente y si ya estaba probada.
PREREGISTRO_ronda5.md, ronda5.py, resultados_ronda5.json. Uso: `python3 -I ronda5.py <aprendizajes/base> resultados_ronda5.json`

| Prueba (2012–26, frente a la base) | Resultado |
|---|---|
| H1 umbral, cesta t+1 a t+3 | Brier −0,00002, p 0,72. Con la bolsa muy sobreponderada (z > 1, 402 días) 52,5 % on; resto 57 %. No aprueba. |
| H1 secundarios (día siguiente; pata de bolsa) | Sin mejora. |
| H2 fin de mes con signo, cesta (718 días) | Brier +0,0003, p 0,39; mejora en 2012–19 y empeora en 2020–26. Bolsa > 3 puntos por delante del bono (288 días): 50,7 % on; resto 56–57 %. No aprueba. |
| H2 pata de bolsa | +0,0006, p 0,35; mismo patrón (50,5 % frente a 54–58 %). |
| Control: mismos cálculos fuera de los 4 últimos días | Nada (54,7 % frente a 55,5 %). |

El sentido es el del paper en las dos pruebas (menos on cuando los fondos tienen que vender bolsa), con un tamaño de
unos 5 puntos en unos 30–40 días al año, pero no pasa el criterio ni se mantiene en 2020–26. Queda como pista en
sombra, no como señal.
