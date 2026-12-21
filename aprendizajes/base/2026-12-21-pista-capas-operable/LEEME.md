# Pista «previsto + ≥ 2 capas» en ventana operable (21-dic-2026)
Preregistro en PREREGISTRO.md. capas_d1_d3.py = capas.py del estudio 2026-12-21-tension-prevista-capas con la ventana movida a cierre D+1 → cierre D+3; magnitud_episodios.py. MOVE real, 2021–26.
- La ventana original ya era operable al cierre de D: cierre D → cierre D+2, y ninguna capa usa el SOFR de D. Reproducida: 40 % frente a 57 % (p 0,018).
- Control pedido por el consejo (≥ 2 capas SIN tensión prevista): ya estaba; −15 (p 0,034) frente a ellos, y esos días solos no se inclinan (58 % frente a 58 %). Funciona la combinación, no las capas solas.
- Por episodios (47 de 52 días): 40 %, p 0,018. No es un efecto de días repetidos.
- Entrando un día tarde (cierre D+1 → D+3): 58 % frente a 58 %, dif 0, p 1. NO APRUEBA. Por tramos: D→D+1 −9 (p 0,22), D+1→D+2 0. Todo el efecto está en las 24–48 h siguientes al cierre de D.
- Magnitud (cierre D → D+2): media −0,01 % frente a +0,11 %; mediana −0,18 % frente a +0,21 %; peor 25 % −0,75 % frente a −0,64 %. Es una inclinación, no una caída grande.
- Según el preregistro: entra en la sombra solo como aviso al cierre de D con salida en D+2, y diciendo que la ventaja es pequeña y caduca en un día.

## Todos los canales (Mario: «¿por qué solo el S&P?»; canales.py, canales.json)
Misma señal, cierre D → cierre D+2, frente a días no previstos, signo + = risk-on. Oro no hay en las series abiertas del repo.
- S&P 42 % frente a 58 % (−16, p 0,027). Nasdaq 100 −9 (p 0,21). VIX −7 (p 0,33). Dólar amplio −4, AUD/JPY −4, 10 años −5, WTI −2, crédito HY +1 (solo desde dic-2023, n 38): nada.
- MOVE +9 (p 0,21): tras el salto de D, el MOVE tiende a bajar (lo normal tras un salto).
- Etiqueta de la cesta v2.1 (forex + renta variable) en D+1..D+2: 54 % frente a 56 % (−2, p 0,78); off en D+1 o D+2, 17 % frente a 11 % (p 0,17).
- Lectura: la pista es solo de la bolsa estadounidense (S&P, algo el Nasdaq); la cesta entera no se inclina. No es un aviso off de la cesta.
