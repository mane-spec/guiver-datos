# Transmisión: cambio previsto y sorpresa (22-dic-2026, escrito antes de calcular)
Mario pide pensar fuera de la caja para prever risk on y risk off a partir de la tensión, que sí se prevé. Consejo: 5 asesores y 5 revisores. Hasta ahora se medía «hay tensión / no hay» (un solo signo). Aquí se miden variables con dos signos: se tensa = off, se relaja = on.

**Resultado:** (a) 11 pares de riesgo del motor (EURAUD, GBPAUD y EURNZD al revés), en sigmas de 52 semanas (120 días en diario), media del grupo; (b) nota de la cesta del informe (P-026). Grupo flojo de control: AUDNZD, EURGBP.
**Periodos:** A = desde 15-dic-2025; B = 2024 a 14-dic-2025; C = 2022-23 (financiación holgada, descriptivo). Mismo signo exigido en A y B.
**p:** giro circular de la variable (respeta rachas), una cola en el sentido dicho. Principal α 0,05; secundarias 0,01.

- **P1 (principal, domingo).** x = nivel medio de SOFR−IORB previsto el domingo para la semana (nivel.py, solo con lo conocido) menos la media de las 5 últimas sesiones conocidas. Se tensa → pares bajan. Correlación de rangos con la semana (apertura del lunes a cierre del viernes). También x sin calendario (menos la media anterior de la misma semana del mes, mínimo 6).
- **S1 (diaria).** Sorpresa = SOFR−IORB real menos el previsto la víspera, entre la desviación de las 60 sorpresas anteriores. Resultado: cierre de D a cierre de D+3 y cesta de D+1 a D+3; el SOFR sale a las 8:00 de NY de D+1, así que se repite con velas H1 desde las 9:00 de NY (solo desde oct-2024).
- **S2 (domingo).** Suma de las sorpresas conocidas de la semana → pares de la semana siguiente.
- **S3 (causa).** Primer día tenso, por este orden: escasez = SRF ≥ 5.000 M$ o TGA +30.000 M$ en 5 sesiones; apalancamiento = volumen del SOFR de 5 sesiones sobre su percentil 75 del año; calendario = el resto con fin/inicio de mes, impuestos o neto ≥ 20.000 M$ ese día o la víspera. Escasez → off; apalancamiento → no off.
- **S4 (domingo).** Tensión prevista ≥ 50 % × fondos apalancados más cortos en yen que su mediana de 52 semanas (CFTC del martes) → AUDJPY, NZDJPY, CADJPY, GBPJPY bajan.
- **S5 (domingo).** Tensión prevista ≥ 50 % → peor caída más mejor subida de la semana (en sigmas) más negativa, y percentil 20.
- **S6 (diaria).** Falsa alarma (aviso ≥ 50 % sin tensión) frente a aviso cumplido, y sorpresa frente a calma: pares y cesta de D+1 a D+3. Falsa alarma → on.
**Si algo aprueba:** probabilidad walk-forward encogida frente a la frecuencia. **Si no:** no se toca nada del motor.
Descartado por el consejo: aprender el signo de los 5 últimos episodios (es ruido).

## Anexo (después de ver lo anterior y antes de calcular esto)
Lo único con el signo escrito de antemano que sale igual en A y B es S6: la alarma que no suena (aviso y no hay tensión) → on. P1, S3, S4 y S5 no aprueban. Para no fiarse de 26 casos:
1. **Otra definición del aviso:** la marca del propio informe (`inf`), que da más falsas alarmas. Mismo resultado (pares y cesta, D+1 a D+3). Se espera on.
2. **Años no mirados para esto:** abr-2018 a feb-2020 (IOER), con la etiqueta v2.1, S&P y AUDJPY de la Fed. Se espera on.
3. **Umbrales** 30, 40, 50 y 60 %; **episodios** (solo la primera falsa alarma de cada racha de 5 sesiones); **mismo calendario** (días de fin de mes, impuestos o neto ≥ 20.000 M$ sin aviso y sin tensión); **operable** desde las 9:00 de NY de D+1.
4. **Domingo:** S2 (sorpresas de la semana que acaba → semana siguiente) en A+B, por tercios, y probabilidad walk-forward encogida frente a la frecuencia.
Aprueba si 1 y 2 dan el mismo signo y el conjunto A+B del punto 1 tiene p < 0,01 en la cesta o en los pares. Si no, queda como pista para la sombra.

## Anexo 2 (antes de calcularlo)
La falsa alarma NO supera el anexo (con la marca del informe 45/94 frente a 54 %; en 2018-20 sale al revés, 20/65 frente a 46 %). Queda S2 (domingo): mismo signo en A y B en pares y cesta (p 0,026 y 0,071), sin llegar a 0,01.
- **Réplica no mirada:** S2 en 2018-20, semana siguiente, S&P, AUDJPY y suma de lados de la v2.1. Se espera correlación negativa.
- **Robustez:** sin las 3 semanas extremas de sorpresa; quitando la tendencia de la propia semana (correlación parcial con los pares de la semana que acaba); par por par.
- **Uso:** p(suben los pares) walk-forward desde 2025, logística de una variable con el signo impuesto y encogida a la mitad, frente a la frecuencia; Brier y calibración.
Se da por útil el domingo solo si la réplica tiene el signo y el Brier mejora en A y en 2025.

## Anexo 3: comparación con los otros modelos (22-dic, 16:45 Madrid, antes de calcular)
Mario: «la liquidez no da dirección, da sesgo y amplificación (si por macro es alcista, igual sube, pero menos)». Pide comparar con los otros modelos.
Modelos, todos con lo sabido el domingo, puestos como «inclinación de la semana»: v6.9.1 y v6.10 (media semanal de on − off), sesgo de la semana (0, 1 o 2 condiciones: tensión prevista ≥ 50 % y MOVE del viernes sobre su mediana de 250), nivel previsto (probabilidad máxima de la semana), saldo de sorpresas, y saldo + tensión prevista (suma de rangos).
Medidas en A y B, pares de riesgo (y cesta): (1) orden: correlación de rangos; (2) tamaño: media en % del tercio más on menos el tercio más off; (3) dirección: semanas que suben en cada tercio; (4) amplificación: regresión pares = a + b·S&P + c·señal (c = sesgo con el mercado descontado) y media de los pares en semanas de S&P al alza y a la baja según la señal.
No hay criterio de aprobado: es una comparación descriptiva.

## Anexo 4: backtest de la lectura del domingo (22-dic, 19:35 Madrid, antes de calcular)
Mario: sí a montarla, pero que no dé el 80 % de los días como neutrales y con backtest de los últimos años.
- **Semana, cuatro estados y ninguno neutral** (cortes ya fijados: −1,0 / 0 / +0,8): a favor, algo a favor, algo en contra, en contra. Por año 2022-2026: cuántas semanas cae cada uno y qué hicieron los pares de riesgo (suben n de N, media en %), la cesta y los flojos.
- **Día, aviso de tensión** (domingo): probable ≥ 50 %, vigilar 30-50 %, normal. Frecuencia y acierto por año.
- **Día, lado del motor** (2024-2026, lo que da la repetición): cuántos días sale «probable» (≥ 8 puntos) y cuántos «ligero», con v6.9.1 y v6.10, y cuántas veces acaba el día en ese lado.
- **Juntos (lo que pidió un revisor):** cuando el lado del motor y la semana de liquidez coinciden frente a cuando discrepan: % de días que acaban en el lado del motor y pares del día.
- **Lectura diaria propuesta, sin neutral:** lado del motor; «probable» si el margen es ≥ 8 puntos o si la semana de liquidez apunta al mismo lado con fuerza (a favor o en contra); si no, «ligero». Se mide su frecuencia y su acierto frente a la del motor solo.
Descriptivo. Se dirá lo que no funcione.

## Anexo 5: lo que no salió bien (22-dic, 19:55 Madrid, consejo 43, antes de calcular)
Mario: buscar arreglo a (1) 2022-23 al revés y (2) el lado del día al 50-53 %; si no lo hay, explicación y cómo evitarlo.
Consejo: el corte de −5 pb es «funciona donde ya vimos que funciona»; el mecanismo solo existe con el SOFR cerca del coste marginal; en 2022-23 la sorpresa es ruido inflado al dividir por una desviación diminuta; puede ser carry del yen; puede ser inercia; el lado diario no tiene arreglo.
Comprobaciones (pruebas 181-187), todas descriptivas salvo la B:
- A. Desviación de la sorpresa diaria en pb, por año.
- **B (el arreglo candidato).** Saldo en pb con desviación FIJA de 2,1 pb (es lo que ya usa el registro en vivo) y los mismos cortes. Se adopta si en 2022-23 los estados fuertes (a favor / en contra) son menos del 15 % de las semanas y la diferencia a favor − en contra entre fuertes no es peor que −0,10 %, Y en 2024-26 la diferencia entre fuertes sigue siendo ≥ +0,25 %. Si no, no hay arreglo y queda la explicación.
- C. Los 7 pares sin yen y los 4 del yen por separado, por año.
- D. Año × régimen (−5 pb): ¿2024 estaba «apagado»?
- E. Inercia: saldo → pares con la semana anterior de los pares y de la bolsa descontadas (2024-26).
- F. Horizonte: en qué días de la semana está la diferencia (lunes-miércoles frente a jueves-viernes).
- G. Amplificación en 2022-23 (bolsa sube / baja × liquidez).
- H. Error típico de la diferencia principal.

## Anexo 6: el ciclo de tipos de la Fed como primera capa (22-dic, 20:05 Madrid, antes de calcular)
Mario corrige la explicación de 2022: la política de tipos de la Fed es lo primero que manda en la liquidez, no algo aparte. Se replantea el sesgo de la semana con el ciclo delante. Definiciones fijadas antes de mirar, todas conocidas el domingo:
- **C1, tipo oficial:** cambio del IORB en las 13 semanas anteriores: sube / igual / baja.
- **C2, 2 años:** cambio del bono a 2 años en 65 sesiones hasta el viernes: sube (≥ +25 pb) / plano / baja (≤ −25 pb).
- **C3, lo que descuenta el mercado** (FedWatch no tiene histórico; sustituto declarado): 2 años menos IORB: por encima = descuenta subidas; por debajo = descuenta bajadas.
Pruebas (188-193): (1) cada ciclo solo: pares de riesgo por estado, en 2022-23 y 2024-26; (2) el saldo dentro de cada estado del ciclo: ¿el «al revés» está en las semanas de subidas?; (3) reglas con el ciclo delante, medidas por el rendimiento con signo (lado × pares) por año:
- **R1:** si el ciclo marca (sube → off, baja → on) manda el ciclo; si está plano/igual, manda el saldo.
- **R2:** el saldo solo se usa cuando la Fed no está subiendo; si está subiendo, lado off.
- **R3:** suma: ciclo (−1 sube, +1 baja, 0) + saldo (signo); empate → saldo.
Se calculan con C1, C2 y C3. Se adopta una regla solo si 2022 deja de salir al revés (rendimiento con signo ≥ 0), 2024-26 conserva al menos +0,20 % semanal de diferencia (hoy +0,31 % por signo) y ningún año queda por debajo de −0,15 %. Con 9 combinaciones, lo que salga es una pista elegida entre varias y se dirá así.
