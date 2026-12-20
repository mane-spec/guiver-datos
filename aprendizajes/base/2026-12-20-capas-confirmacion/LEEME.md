# Capas de la Parte 3 medidas como confirmación (20-dic-2026)

Por qué: Mario objetó que decir «MOVE fuera» no aplica. Tiene razón: el filtro (2026-12-20-filtro-variables-liquidez) midió cada variable sola y por nivel como aviso del repunte del día siguiente. En el informe (sistema/prompts/parte3.md §6, P-012 en motor.py) el MOVE, fails, crédito, banca y XEURBI son capas que confirman o contradicen la presión de funding y activan el modo tensión. Howell (dos textos que pasó Mario) pone además el orden al revés: tensión de repo → fails en cascada → salto del MOVE; y el MOVE adelanta ~5 meses al multiplicador de colateral. «Fuera» en el filtro solo significa «no adelanta el repunte de mañana por sí sola».

Preregistro: PREREGISTRO.md. Cálculo: capas.py. Resultados: resultados.json. Ene-2024 a oct-2026, 707 sesiones. MOVE con sustituto (VXTLT de Cboe).

## Resultado (regla del informe: 81 días de presión en 28 episodios)

- Hipótesis principal (días de presión con ≥ 1 capa confirmando → más presión en D+1..D+5): 56,5 % de sesiones con presión (n 51) frente a 49,3 % sin confirmar (n 30); p 0,25; con controles p 0,34. No demostrado.
- Tensión fuerte en D+1..D+5: 61 % frente a 33 % (p 0,04), pero lo lleva el SRF material, que forma parte de la propia definición de tensión fuerte. Sin el SRF: 50 % frente a 57 % en (a).
- Por número de capas: 0 capas 33 % acaban en tensión fuerte; 1 capa 56 %; 2 capas 69 % (n 30, 34, 16). Escalera en el sentido del informe, llevada por el SRF.
- MOVE (sustituto): subió en 15 de 81 días de presión; 8 con yields bajando (refugio) y 7 sin refugio; «deterioro confirmado» (subiendo, sin refugio, con fails o SRF) solo 2 días. Con 2 casos no se puede decir nada, ni a favor ni en contra.
- Fails subiendo (22 días) y crédito ampliando (10 días): sin diferencia (49 % frente a 56 %; 52 % frente a 54 %).
- En días sin presión, ninguna capa adelanta que aparezca presión en los 5 días siguientes (crédito 24 % frente a 15 %, p 0,13).
- Con P-065 (142 días, 89 episodios): 31,5 % frente a 21 % (p 0,07; con controles p 0,21); fuerte 38 % frente a 15 % (p 0,02), otra vez por el SRF.

## Lectura

- El papel de confirmación no queda demostrado ni refutado: 28 episodios y un sustituto del MOVE no dan potencia. La única capa que separa es el SRF material.
- El caso que describe el informe (MOVE subiendo confirmado por fails o SRF, con presión de funding) casi no se ha dado desde 2024: 2 días.
- No medido: MOVE y XEURBI reales, banca, y el canal lento de Howell (5 meses).
- Falta para entender el sistema actual: lo que salió cada semana (datos3.json: señal de cada capa, factores que puntuaron, modo tensión), que no está en GitHub.
