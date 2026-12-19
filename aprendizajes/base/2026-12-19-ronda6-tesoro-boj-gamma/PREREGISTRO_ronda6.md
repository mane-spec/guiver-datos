# Ronda 6: Tesoro, días del BoJ y gamma de dealers (19-dic-2026, 17:45 Madrid, ANTES de bajar los datos)

Mario eligió «las dos» en la tarjeta: las vías con fuentes oficiales (liquidación de cupones del Tesoro, días del BoJ)
y la gamma de dealers con el CSV de SqueezeMetrics (fuente no oficial, autorizada por Mario en esa tarjeta solo para
este estudio; no entra en datos.py ni en el paquete).

Presupuesto de α: 0,05 entre 4 pruebas = 0,0125 cada una. Periodo 2012–2026, etiqueta v2.1. Referencia: la base (los
demás días o semanas), no la moneda. Bootstrap por bloques de 4 semanas, 2000 réplicas.

## T. Semana de drenaje del Tesoro sin colchón de RRP (una cola, hacia off)
- Dato: subastas de fiscaldata (auctions_query). Liquidación neta de cupones de una semana = importe ofrecido
  (offering_amt) de notas, bonos, TIPS y FRN que se liquidan esa semana (issue_date) − importe de esos mismos tipos que
  vence esa semana (maturity_date). Se conoce el domingo (los importes se anuncian antes). Límite: no descuenta lo que
  tiene la Fed (SOMA).
- Condición: liquidación neta en el quintil superior de las 156 semanas anteriores Y RRP < 100.000 millones al viernes.
- Hipótesis: esas semanas salen on menos veces que el resto. Objetivo: signo de la suma de la nota de la semana.
- Secundario (no decide): el quintil superior sin la condición del RRP; los días de liquidación ≥ 50.000 millones netos.
- Potencia: se esperan 70–90 semanas con la condición; solo se detecta una diferencia de ≥ 12–14 puntos.

## B. Días de decisión del BoJ en la pata de forex (dos colas)
- Dato: fechas de las reuniones de política monetaria del BoJ (boj.or.jp), día en que se anuncia la decisión.
- El paper (Mueller, Tahbaz-Salehi y Vedolin) da 18 pb ese día, pero no pudimos confirmar el signo, así que la prueba
  es a dos colas: % on de la pata de forex (columna forex de la v2.1, cruces del yen) el día de la decisión frente al
  resto. Secundario: la cesta entera; D+1.
- Unos 120 días: se detecta una diferencia de ≥ 12 puntos.

## G1. Gamma negativa × movimiento de la víspera (una cola, reversión)
- Dato: GEX diario de SqueezeMetrics (DIX.csv). Baltussen, Da, Lammers y Martens (2021): con gamma negativa el final
  del día sigue al día y revierte en 1–2 días.
- Condición al cierre de t: GEX < 0 y |rendimiento del Nasdaq en t| > 1 desviación de 20 días.
- Hipótesis: el signo de la suma de la nota de t+1 a t+2 es contrario al del Nasdaq en t más veces que en el control
  (mismos días de movimiento grande con GEX ≥ 0). Si el control revierte igual, es reversión genérica (ya descartada).
- Secundario: la pata de bolsa (rv).

## G2. Cambio de la gamma (una cola)
- Señal: cambio del GEX de t−1 a t, estandarizado con sus 60 días anteriores.
- Hipótesis (Jonsson y Nyberg 2025, de segunda mano): cambio > +1 σ → más on en t+1; < −1 σ → menos on.
- Prueba: logística hacia delante por años con el signo impuesto; Brier frente a la constante, p < 0,0125 y mejora en
  2012–19 y en 2020–26.

## Regla
Lo que apruebe va en sombra. Si nada aprueba, se dice y no se abren más fuentes: quedan como pistas las que vayan en
el sentido previsto.
