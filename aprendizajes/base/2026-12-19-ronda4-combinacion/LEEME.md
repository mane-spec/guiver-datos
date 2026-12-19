# Ronda 4 del lado on/off (19-dic-2026): literatura, combinación a pesos iguales, réplicas y días fuertes

Preregistros: PREREGISTRO_ronda4.md y PREREGISTRO_off_fuerte.md. Código: ronda4.py. Resultados: resultados_ronda4.json.
Uso: `python3 -I ronda4.py <ruta a aprendizajes/base> resultados_ronda4.json`

| Prueba | Resultado |
|---|---|
| A1 índice de 10 señales, lado de la semana siguiente (780 semanas, 2012–26) | Brier 0,2447 frente a 0,2451 de la base; mejora +0,0005, p 0,30. Con el índice por encima de la base, 61 % on; por debajo, 57 %. No aprueba. |
| A3 lado de las 3 semanas siguientes | Mejora +0,0009, p 0,27; negativa en 2012–19. No aprueba. |
| A2 lado de cada día | Mejora +0,0001, p 0,41; 54,7 % on con índice alto y con índice bajo. No aprueba. |
| B1 viernes de vencimiento, réplica 1996–2011 | 54,0 % on frente a 53,5 % el resto. No se replica: se quita de las pistas. |
| B2 dos días tras un FOMC, réplica 2007–17 | 51 % on frente a 55 % (p 0,23); en 2018–26, 41 % frente a 56 %. Mismo sentido, sin confirmar. Sigue como pista en sombra. |
| C v6.9 en 28 días | Brier de lado sin pesos 0,254 (P de lado entre 18 % y 57 %); encogido a la mitad hacia el 55 %, 0,250. |
| Días fuertes: ¿cuándo serán off? (623 días fuertes, 44,5 % off) | Ni el índice ni el VIX mejoran el reparto fijo (p 0,53 y 0,89). Tras un FOMC, 57 % off entre los fuertes frente a 43 % (47 casos, descriptivo). No aprueba. |

Literatura (3 agentes): no hay predictor publicado del signo diario por encima de 1–2 puntos; la liquidez global tiene
evidencia a 6–12 meses y solo 3 ciclos desde 2008; con 130 pruebas se esperan ~13 «pistas» con p < 0,10 por azar.
Regla de parada cumplida: el lado queda en la base (≈55 % on al día, ≈60 % la semana).
