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

## Backtest de la lectura del domingo (Anexo 4, 22-dic 19:35 Madrid)

Mario dijo sí a montarla en la web, con dos condiciones: que no dé el 80 % de los días como neutrales y que se compruebe con los últimos años. `backtest.py`, salida en `salida_backtest.txt`.

**La semana no tiene neutral.** Cuatro estados con los cortes ya fijados (−1,0 / 0 / +0,8). En 2024-2026 (155 semanas), pares de riesgo de lunes a viernes:

| Estado | Semanas | Suben | Media |
|---|---|---|---|
| A favor | 51 (33 %) | 34 de 51 | +0,28 % |
| Algo a favor | 30 (19 %) | 16 de 30 | +0,07 % |
| Algo en contra | 21 (14 %) | 12 de 21 | −0,10 % |
| En contra | 53 (34 %) | 26 de 53 | −0,11 % |

Por año, juntando los dos de cada lado: 2024 a favor 14/25 (+0,26 %) y en contra 15/28 (−0,22 %); 2025 16/27 (+0,08 %) y 15/25 (+0,02 %), es decir nada; 2026 20/29 (+0,27 %) y 8/21 (−0,12 %).

**Dónde NO vale.** En 2022-2023 sale al revés (a favor 23/45, −0,01 %; en contra 36/59, +0,18 %). Entonces el SOFR estaba 10 pb por debajo del IORB y sus sorpresas no eran tensión. Partido por régimen: con la mediana de 20 sesiones del SOFR − IORB en −5 pb o más (70 semanas de 2024-26), a favor 27/40 (+0,24 %) frente a en contra 13/30 (−0,06 %); más lejos (189 semanas), 46/86 (+0,07 %) frente a 61/103 (+0,04 %). Regla que se monta: la lectura de la semana solo se enseña como válida con el SOFR cerca del IORB (hoy la mediana es −1 pb). El corte de −5 pb se ha visto mirando: es una condición de uso, no un hallazgo.

**Aviso de tensión por día (domingo).** 2025: probable 46 días (18 %, 31 tensos), vigilar 15 (6 tensos), normal 188 (11 tensos). 2026: probable 33 (14 %, 22 tensos), vigilar 34 (4), normal 173 (11). En 2022-2024 no salta casi nunca (y en 2024 hubo 9 días tensos sin aviso).

**Lado del día (motor, 735 días de 2024-26).** Nunca sale neutral: siempre on u off. Pero «probable» sale poco: v6.9.1 151 días (21 %; 11, 15 y 36 % por año) y acierta 76/151; v6.10 solo 12 días (2 %). El resto son «ligero». Los días acaban on el 53 %.

**Motor y liquidez juntos.** Cuando el lado del motor coincide con la semana de liquidez acierta 194/372 (52,2 %) y cuando discrepan 181/363 (49,9 %); pares del día +0,04 % frente a −0,03 % a favor del motor. Con liquidez fuerte, 52,6 % frente a 48,4 %. Diferencia pequeña y del signo esperado, sin significación.

**Subir los «probable» con la liquidez** (probable si el margen es ≥ 8 o la liquidez fuerte apunta al mismo lado): pasan a 45 % de los días (v6.9.1) y 37 % (v6.10), pero aciertan 50-51 %, igual que los «ligero». NO se monta: sería cambiar la etiqueta sin acertar más.

**La liquidez sola como lado del día:** 51,2 % frente a 53,3 % de decir siempre on. No da el lado del día; da el tamaño de la semana.

**Qué se monta:** semana en cuatro estados (sin neutral) con su condición de uso; aviso de tensión por día; lado del motor por día tal cual, con una marca «la liquidez acompaña / no acompaña». Las probabilidades no cambian.

## Lo que no salió bien: ¿tiene arreglo? (consejo 43 y anexo 5, 22-dic 19:55 Madrid)

Mario pidió buscar arreglo a las dos cosas que fallan y, si no lo hay, la explicación y cómo evitarlo. `anexo5.py`, salida en `salida_anexo5.txt`.

**1. La semana sale al revés en 2022. No tiene arreglo.** Por año, a favor menos en contra (pares de riesgo, % semanal): 2022 −0,49; 2023 +0,09; 2024 +0,48; 2025 +0,06; 2026 +0,39. Dos años separan, dos nada, uno al revés. Lo probado:
- *¿Era el yen?* No. Sin los cuatro pares del yen, 2022 sale igual de al revés (−0,33 % frente a +0,29 %).
- *¿Era el régimen (SOFR lejos del IORB)?* No. 2024 tenía el SOFR 8 pb por debajo, «apagado» según el corte de −5 pb, y fue el mejor año. Ese corte, que se había montado como condición de uso, queda RETIRADO: era «funciona donde ya vimos que funciona».
- *¿Era inercia de la semana anterior?* No. Con la semana previa de los pares y de la bolsa descontadas, el coeficiente no cambia (t −1,8 y −1,9).
- *¿Eran sorpresas diminutas infladas?* En parte. La sorpresa diaria tenía 0,9 pb de desviación en 2022-23 frente a 2 o 3 pb después. Con una desviación fija de 2,1 pb, los estados fuertes pasan del 52 % al 16 % de las semanas de 2022-23 y el daño de −0,40 % a −0,16 %; en 2024-26 se queda en +0,29 % (antes +0,40 %). No llegó al listón fijado antes de calcular (menos del 15 % y no peor que −0,10 %), y las 11 semanas fuertes de 2022 siguen al revés (t −2,5). Se aplica como límite de daño, no como arreglo: el registro no deja que la desviación baje de 2,1 pb.
- La amplificación (bolsa baja: −0,14 % a favor frente a −0,53 % en contra en 2024-26) tampoco aparece en 2022-23 (−0,39 % frente a −0,05 %).
- Peso de la prueba: la diferencia entre estados fuertes en 2024-26 es +0,40 % con error típico 0,18 (t 2,3). Con unas 187 pruebas hechas, eso es una pista, no una demostración.

**Explicación más probable.** En 2022 mandaba otra cosa (la Fed subiendo 75 pb por reunión) y la financiación en dólares no era la restricción. La señal solo puede aportar cuando la financiación es lo que aprieta, y eso no se sabe decir de antemano con una regla que no esté elegida mirando.

**Cómo evitarlo:** (a) la web dice por año lo que pasó, sin condición inventada; (b) regla de revisión fijada hoy: con 30 semanas nuevas en estado fuerte desde el 28-dic-2026, si los pares no rinden más a favor que en contra, la semana de liquidez se retira de la web; se mira una vez, no cada semana; (c) no se añaden más filtros a esta señal.

**Pista nueva (vista mirando, no montada):** en 2024-26 la diferencia está repartida así: con liquidez a favor, los pares ganan de lunes a miércoles (+0,18 %) y nada jueves y viernes (−0,03 %); en contra, nada al principio (−0,01 %) y pierden jueves y viernes (−0,20 %).

**2. El lado de cada día (50-53 %). No tiene arreglo.** Los cinco asesores coinciden: la liquidez es una variable lenta y el lado del día lo deciden las noticias; tras unas 130 variables probadas, otra que «pase» sería casualidad. Evitarlo: no probar más variables de lado; la web avisa de que «probable» se cumplió 76 de 151 días y enseña lo que sí se prevé (días de tensión y, cuando esté, probabilidad de día fuerte del motor 7). La etiqueta «risk on / off probable» no se toca: la pidió Mario.

## El ciclo de tipos de la Fed como primera capa (anexo 6, 22-dic 20:05 Madrid)

Mario corrigió la explicación de 2022: la política de tipos de la Fed no es algo aparte de la liquidez, es lo primero que manda en ella. Se replanteó con el ciclo delante. `anexo6.py`, salidas `salida_anexo6.txt` y `salida_anexo6b.txt`.

**Tenía razón: el «al revés» está en las semanas en que la Fed aprieta.** «Aprieta» = el tipo oficial (IORB) ha subido y el bono a 2 años ha subido 25 pb o más en las últimas 50 sesiones. Son 63 semanas de 259: 35 de 2022, 19 de 2023 y 9 de finales de 2026.

| | Semanas | Saldo a favor − en contra (pares, % semanal) |
|---|---|---|
| La Fed aprieta | 63 | −0,38 (t −1,5): 2022 −0,49; 2023 −0,44; 2026 +0,17 |
| La Fed no aprieta | 196 | +0,25 (t +2,0): 2023 +0,38; 2024 +0,48; 2025 +0,06; 2026 +0,38 |

Quedan 17 semanas de principios de 2022 (antes de la primera subida, con el 2 años ya disparado) que siguen al revés. Con ventanas de 40 y 65 sesiones sale lo mismo.

Otras lecturas del mismo cálculo:
- Con el 2 años **bajando** 25 pb o más, el saldo separa +0,78 % (t 2,8; 61 semanas) y con el mismo signo en 2023, 2024 y 2025. Con el 2 años plano, nada.
- Cuando el mercado descuenta bajadas (2 años por debajo del tipo oficial): +0,28 % en 2022-23 y +0,28 % en 2024-26.
- El ciclo solo, como lado de la semana, da poco: con la Fed apretando los pares hacen 0,00 % (32 de 63 suben) frente a +0,10 % el resto.

**Honestidad.** De las 9 reglas fijadas antes de calcular (R1-R3 con tres medidas del ciclo) ninguna útil cumplió el listón; la definición «tipo oficial Y 2 años subiendo» se formó después de ver que cada medida por separado no bastaba. Es una pista con sentido económico y estable al cambiar la ventana, no una prueba. FedWatch no tiene histórico: se usó el 2 años como sustituto.

**Montado (lectura del domingo v1.2):** primero el ciclo. Si la Fed aprieta, el saldo no se usa y la semana sale «algo en contra» por el ciclo. Si no aprieta, manda el saldo, con la tabla de 2022-2026 sin apretar: a favor 39/59 (+0,25 %); algo a favor 22/39 (+0,18 %); algo en contra 20/37 (−0,02 %); en contra 34/61 (−0,04 %). Sigue la regla de revisión de 30 semanas fuertes nuevas.
