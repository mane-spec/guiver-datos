# Tanda final del lado (consejo 27), 19-dic-2026

Preregistro: PREREGISTRO_tanda_final.md (presupuesto de α 0,05, potencia, Brier + regla de tamaño, regla de parada).
Código: tanda.py (P1, P2, P3) y replica_2y.py (P5). Resultados: resultados_p1_p2_p3.json, resultados_p5.json.

| Prueba | Resultado |
|---|---|
| P1 tendencia por activo (20/60 días, H 1–3 semanas) | Brier peor que la constante en las 6 variantes; regla de tamaño ≈ 0. No aprueba. |
| P2 deriva después del dato (D+1 a D+3, sin fuga de las 14:30) | Brier −0,0003 y −0,0013; la reacción del día sigue el 47–60 % según tipo y sorpresa, sin patrón estable. No aprueba. |
| P3 prima de riesgo de varianza (H 1–3) | Brier peor en total; regla de tamaño positiva en las dos mitades (p 0,04–0,15), pero no pasa el Brier. No aprueba. |
| P4 noche frente a sesión | Ya hecha (intradía): 54 % frente al 55,5 %. No aprueba. |
| P5 réplica del 2Y bajando, 1986–2011 (cesta de sustitución Nasdaq + AUDJPY, acuerdo de signo con la v2.1 del 91 %) | 56,1 % on con el 2Y bajando frente al 56,5 % del resto (H 2) y 57,4 % frente al 57,8 % (H 3). No se replica. Con la bolsa subiendo, 59–62 % on; con la bolsa cayendo, 52–53 %: la pista de 2020–26 era sobre todo rebote/tendencia. |

Regla de parada: nada aprueba, así que se cierra la búsqueda del lado con datos públicos diarios. Queda pendiente solo el
tono de GDELT (ronda 3), que el consejo dejó para el final.
