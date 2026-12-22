# Transmisión pensada de otra forma: cambio previsto y sorpresa (22-dic-2026)

Pedido de Mario: la tensión de funding se prevé bien; a partir de ahí, buscar fuera de la caja cómo prever risk on y risk off. Consejo de 5 asesores y 5 revisores. Criterio escrito antes de calcular (PREREGISTRO.md y sus dos anexos). No se ha tocado el motor, el repo ni las tareas.

## La idea nueva
Hasta ahora se preguntaba «¿hay tensión o no?», que solo puede dar off. El consejo propuso medir cosas con dos signos: si la financiación va **peor o mejor de lo previsto**. Peor apuntaría a off y mejor a on.

## Cómo se ha medido
- Resultado: los 11 pares de riesgo del motor (los tres con euro o libra al revés) y la cesta de 5 canales del informe.
- Periodos: A = 15-dic-2025 a 18-dic-2026 (53 semanas); B = 2024 a 14-dic-2025 (102 semanas); 2022-23 y 2018-20 como contraste.
- Todo con lo que se sabe el domingo, salvo donde se dice.

## Resultados
| Idea | Se sabe | Último año (A) | 2024-25 (B) | Veredicto |
|---|---|---|---|---|
| Saldo de sorpresas de la semana que acaba (SOFR real menos el previsto la víspera) | Domingo | Mejor de lo previsto: suben 22 de 32 semanas, +0,27 %. Peor: 8 de 21, −0,12 % (p 0,019) | 27 de 49, +0,16 %, frente a 30 de 53, −0,11 % | Pista, la mejor del día |
| Semana con tensión prevista: tamaño y recorrido, no frecuencia | Domingo | −0,03 frente a +0,24 (p 0,15) | −0,21 frente a +0,03 (p 0,13) | Pista: mismo signo, sin aprobar |
| Cambio previsto del nivel (se tensa o se relaja) | Domingo | Se tensa: suben 7 de 18. Se relaja: 12 de 18 (p 0,17) | 18 de 34 frente a 19 de 34 | No aprueba; al revés en 2022-23 |
| Tensión prevista con fondos cortos en yen (CFTC) | Domingo | Cruces con yen: 8 de 16 frente a 26 de 37 (p 0,019) | 7 de 11 frente a 55 de 91, al revés | No aprueba |
| Alarma que no suena (aviso ≥ 50 % y no hay tensión) | D+1 | Cesta al alza 13 de 15 frente al 45 % (p 0,004) | 7 de 11 frente al 56 % | No aprueba la comprobación |
| Sorpresa del día, operando desde las 9:00 de NY | D+1 | Correlación −0,11 (p 0,04) | −0,11 (p 0,09) | Pista pequeña |
| Causa de la tensión (escasez, apalancamiento, calendario) | D+1 | Escasez: suben 6 de 14 | Escasez: 7 de 12 | No separa |

Las cifras de tensión prevista y de sorpresa van en movimientos semanales normales del grupo de pares, salvo donde pone %.

## Por qué no aprueba nada
- **Saldo de sorpresas.** En A+B, p 0,026 en pares y 0,071 en la cesta; el listón era 0,01. Por años: 2024 claro, 2025 nada, último año claro. En 2018-20 el signo es el esperado sin ser concluyente (cesta al alza 15 de 27 semanas frente a 10 de 27; p 0,15). Convertido en probabilidad, mejora el error solo en el último año (0,2464 frente a 0,2476) y lo empeora en 2025 (0,2567 frente a 0,2546).
- **Alarma que no suena.** Con la marca del propio informe en vez del nivel ≥ 50 % desaparece (cesta al alza 45 de 94 frente al 54 %), y en 2018-20 sale al revés (20 de 65 frente al 46 %). Dependía del umbral.
- **Yen corto y causa de la tensión.** Cambian de signo entre periodos.
- Con unas 180 pruebas hechas, un p de 0,02 suelto no basta.

## Qué queda
1. Dos pistas del domingo con el mismo signo en los dos periodos: el saldo de sorpresas y el tamaño de las semanas con tensión prevista. Juntas (descriptivo, visto después): último año, «mejor de lo previsto y sin tensión prevista» suben 15 de 20 semanas (+0,39 %); «peor y con tensión prevista», 5 de 14 (−0,08 %). En 2024-25, 24 de 45 y 6 de 11 en frecuencia, pero +0,15 % frente a −0,46 % en tamaño.
2. Es la primera señal de la liquidez que puede decir **on**, no solo off.
3. Semana del 21-dic: saldo −0,68 (algo mejor de lo previsto, percentil 37).

## Archivos
medir.py (pruebas), anexo.py (comprobación de la alarma), replica2019.py y replica2019_s2.py (2018-20), anexo2.py (robustez y probabilidad), anexo3.py (descriptivo), nivel2.py (nivel previsto desde 2022 con la previsión de la víspera), resultados.json y salida_*.txt. Se ejecutan sobre la salida de 2026-12-22-sorpresas-funding (base.py, senal.py) y con replay.py de claude/estudio-2026-12-22-ultimo-ano.

## Comparación con los otros modelos (22-dic, 16:45 Madrid; descriptiva)
Mario: «la liquidez no da dirección, da sesgo y amplificación (si por macro es alcista, igual sube, pero menos)». Cada modelo, con lo sabido el domingo, se pone como inclinación de la semana y se parte en tercios. Pares de riesgo, de lunes a viernes, en %.

| Modelo | Último año: tercio on / tercio off | Diferencia | 2024-25: tercio on / tercio off | Diferencia |
|---|---|---|---|---|
| v6.9.1 | +0,20 / −0,24 (suben 11 y 5 de 18) | +0,44 | −0,03 / +0,07 (18 y 19 de 34) | −0,10 |
| v6.10 | +0,20 / −0,21 (11 y 6) | +0,41 | +0,10 / +0,10 (19 y 20) | −0,01 |
| Sesgo de la semana (tensión + MOVE) | +0,24 / +0,03 (12 y 9) | +0,21 | −0,01 / −0,07 (19 y 18) | +0,06 |
| Nivel previsto de tensión | +0,15 / +0,08 (11 y 10) | +0,07 | +0,19 / −0,12 (19 y 17) | +0,31 |
| **Saldo de sorpresas** | +0,23 / −0,11 (12 y 6) | **+0,34** | +0,28 / −0,11 (22 y 20) | **+0,39** |
| **Saldo + tensión prevista** | +0,30 / −0,12 (12 y 6) | **+0,42** | +0,33 / −0,05 (23 y 20) | **+0,38** |

- El saldo de sorpresas es el único que separa en tamaño en los dos periodos. La v6.9.1 y la v6.10 separan en el último año y nada (o al revés) en 2024-25. El sesgo de la semana se ajustó con el último año, así que ahí no es prueba; en 2024-25 no separa.
- **Amplificación (lo que dice Mario), los dos periodos juntos, 154 semanas:**

| Semana | Saldo a favor (tercio on) | Saldo en contra (tercio off) |
|---|---|---|
| La bolsa sube (60 semanas) | pares +0,54 % | pares +0,30 % |
| La bolsa baja (43 semanas) | pares −0,14 % | pares −0,61 % |

  Con el saldo en contra los pares suben igual cuando la bolsa sube, pero menos, y caen cuatro veces más cuando baja. Por periodos: último año +0,53 / +0,10 y −0,15 / −0,25; 2024-25 +0,48 / +0,36 y −0,14 / −0,87.
- Con la bolsa descontada, el empuje del saldo es de +0,16 % por desviación en el último año (t 2,0) y +0,05 % en 2024-25 (t 0,6): va en el mismo sentido, sin demostrar.
- **Cesta del informe:** el saldo no la mueve en el último año (0,00) y poco en 2024-25 (+0,11 de nota). La señal está en los pares, no en la cesta.
- **Pares flojos (AUDNZD, EURGBP):** no responden (−0,19 y −0,11, sentido contrario y pequeño). Encaja con usarlos cuando no hay sesgo.
- Límites: tercios de 18 semanas en el último año; todo son semanas ya vistas; el saldo usa el nivel previsto reconstruido, no el emitido en vivo (que empezó el 22-dic).
Archivos: comparar.py, resultados_comparar.json, salida_comparar.txt.
