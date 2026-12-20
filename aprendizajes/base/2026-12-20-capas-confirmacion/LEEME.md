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

## Con el MOVE real (20-dic-2026; PREREGISTRO_move_real.md, capas2.py, resultados_move_real.json)

Histórico diario del MOVE aportado por Mario (Investing, 2021–18-dic-2026; no se guarda en el repo: `/mnt/project-files/uploads/move_diario_2021.csv`). El sustituto VXTLT solo correlaciona 0,72 con el MOVE: lo medido antes con el sustituto no vale para el MOVE.

- Regla del informe, 2024–oct-2026 (81 días de presión, 28 episodios): el MOVE estuvo en ≥ 110 en 1 día de presión; subiendo ≥ 10 % en la semana con MOVE ≥ 80, en 4 (1 con refugio); «deterioro confirmado» (subiendo sin refugio con fails o SRF), 1 día. La capa MOVE casi no ha tenido ocasión de confirmar: no se puede evaluar.
- Hipótesis principal (≥ 1 capa confirmando → más presión en D+1..D+5): 55,8 % frente a 50,9 % (p 0,35; con controles p 0,30). No demostrado. Tensión fuerte después: 65 % frente a 30 % (p 0,03), llevada por el SRF material; por número de capas 30 % / 61 % / 71 %.
- P-065 desde oct-2021 (1.267 días), por zona del MOVE: días con presión el 24,6 % con MOVE < 80; 12,3 % en 80–110; 5,0 % en 110–135; 14,6 % en > 135. En días de presión, acaba en tensión fuerte en 5 días el 49 % con MOVE < 80, 13 % en 80–110 y 0 % por encima de 110. Es régimen: 2022–23 tuvo MOVE alto (mediana ~120) con reservas abundantes y casi sin presión (4–5 % de los días); 2025–26 tiene MOVE bajo (88 y 74) y presión frecuente (31 % y 19 %).
- Lectura: un nivel fijo del MOVE no acompaña a la tensión de funding en estos cinco años; de hecho va al revés por el régimen. Cuadra con lo que dice Mario (el umbral fijo falla desde 2022) y con Howell (MOVE «remarkably subdued», quizá deprimido por la emisión de letras, mientras el repo se tensa).
- Orden de Howell (repo tenso → salto del MOVE): tras un día de tensión fuerte el MOVE sube +1,7 % en 5 sesiones frente a +0,15 % el resto (p 0,13) y +2,3 % frente a +0,4 % en 10 (p 0,22). Sentido correcto, sin significación. Tras fails subiendo, no.
- Observación sobre el sistema actual (no es una propuesta de cambio): el factor move_lt_80 suma un punto on justo en el régimen (2025–26) en que la presión de funding es más frecuente. Ese punto es para el on/off de la cesta, no para el funding; se anota para cuando se revise cómo entra el MOVE en el on/off de liquidez.
- Sigue sin medir: XEURBI, banca, canal de 5 meses, y lo que el informe dijo cada semana (datos3.json).
