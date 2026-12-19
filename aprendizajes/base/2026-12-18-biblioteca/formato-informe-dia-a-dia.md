# Formato del informe: semana día a día (borrador, 19-dic-2026)

Objetivo de Mario: «qué día, qué cosa, qué tan probable». El formato junta tres piezas que ya existen:
1. **Motor 7 v2.1+VIX9D:** cuánto se va a mover cada día (P de día fuerte).
2. **Lectura de contexto por capas:** [lectura-contexto-capas.md](lectura-contexto-capas.md).
3. **Mapa de cada dato:** qué lado sale si el dato sale caliente o frío, con los casos parecidos de la biblioteca.

## Cómo se lee cada fila
- **Antes del dato:** el lado del día. Hoy, honestamente, «sin lado» salvo que haya una razón medida. Se probaron la deriva de la semana, las mechas, los días previos con miedo, el contexto y las opciones: ninguno da el lado antes del dato fuera de muestra.
- **Si sale caliente / si sale frío:** probable on u off, con el % de los análogos, encogido hacia la base, y el número de casos.
- **Movimiento:** P(día fuerte) del motor 7. Es orientativo: mejora poco a la frecuencia histórica (+1,45 %). En la práctica dice «día de dato = más movimiento».
- **Qué cuenta como caliente o frío** (regla fija, frente al consenso de la semana): empleo, nóminas ±25 mil; IPC, subyacente m/m ±0,05; ISM, ±0,5 puntos. Si las piezas salen mezcladas (por ejemplo, nóminas fuertes con el paro al alza), la rama se decide solo con la cifra principal.
- **Ojo, lo que se puede operar:** con H1 de 2024–26, el escenario acierta la **primera hora** tras el dato el 72 % de las veces (26/36), pero **desde el final de esa hora al cierre, el 50 %** (18/36). El mapa explica el salto inicial, no lo que queda del día. Sirve para no ir contra la rama que se active y para entender el movimiento; no es una ventaja para entrar tarde.
- **Divisas:** qué cruces se mueven más en cada rama.

## Ejemplo: semana del 4 al 8 de enero de 2027 (contexto a 19-dic; se rehace el 3-ene con datos frescos)

Contexto: Fed subiendo (otra subida descontada en enero), manda la inflación, desaceleración global, tensión con Irán, USD al alza y estirado, riesgo de fondo entre normal y miedo.

| Día | Qué hay | Antes del dato | Si sale caliente/fuerte | Si sale frío/débil | Movimiento (motor) |
|---|---|---|---|---|---|
| Lun 4 | ISM manufacturero (16:00 Madrid) | sin lado | algo on: 50–66 % alcista (8 análogos; base 69 %) | sin lado: ~50 % (10–12 análogos) | se calcula el 3-ene |
| Mar 5 a Jue 7 | JOLTS, ADP, ISM servicios, peticiones de paro | sin lado | sin histórico todavía | sin histórico todavía | se calcula el 3-ene |
| **Vie 8** | **Empleo (14:30)** | sin lado | **probable on: 66–77 % alcista** (10–11 casos) | **probable off: ~60–64 %** (12–14 casos); JPY y CHF frente a AUD y NZD | el más alto de la semana (día de empleo) |

Comodines: Irán y el petróleo, intervención en el yen hacia 170, ataques a la Fed y poca liquidez la primera semana del año.

## Qué se ha descartado esta noche (para no volver a ello)
- «Los días previos al dato tiran a off con miedo de fondo»: con la etiqueta de la biblioteca salía un 42 % de días bajistas. Con medidas objetivas del VIX (≥ 20, percentil 70, curva VIX/VIX3M) desaparece. La etiqueta «miedo» se había puesto mirando atrás.
- Ventas minoristas: el mapa de escenarios no funciona bien (48 % en 2006–18 y 63 % en 2019–26). Se dejan sin lado.

## Lo que sí funciona (mirando atrás, con la sorpresa conocida)
Ojo: el «escenario» es el acierto de la lectura caso por caso con la sorpresa ya conocida. No es lo mismo que el % de los análogos de la tabla. En vivo van 6 de 9: es muy poco para confirmar nada.
- Empleo: escenario 70 % y 68 %.
- IPC: 71 % en 2019–25.
- **ISM manufacturero: 68 % en 2006–18 y 66 % en 2019–26** (nuevo, 491 casos de ISM y ventas).

## Siguiente (propuesto por el consejo 21)
1. Un único script `semana.py` que construya la tabla desde el paquete. La capa 1 se pondría con reglas objetivas (VIX, tipos, DXY a 3 meses) y no a ojo.
2. Probar si los datos de la propia semana (ADP, paro, empleo del ISM) anticipan la sorpresa del empleo del viernes. Si es así, daría un lado previo medido.
3. Ampliar la biblioteca a JOLTS, ADP, ISM servicios y peticiones de paro.
