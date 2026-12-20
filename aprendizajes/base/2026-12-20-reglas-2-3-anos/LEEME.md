# Prueba de cada regla con 2–3 años (20-dic-2026)

Preregistro en PREREGISTRO.md. Script: `python3 -I reglas.py <aprendizajes/base> registro/referencia_dias_v21.csv resultados.json`. Muestra: ene-2024 a oct-2026, 707 días (unas 145 semanas). Solo lo que se sabe el viernes de corte.

## 1. SOFR ≥ IORB (liquidez; regla del informe = SOFR y TGCR ≥ IORB ese día)
| Versión | Días activa | Presión si activa | Si no | Diferencia [IC 90 %] | Pasa |
|---|---|---|---|---|---|
| Toda la semana | 179 | 36 % | 3 % | +33 [+24, +43] | sí |
| **Actual (P-021, solo con catalizador de caja)** | 28 | **71 %** | 9 % | **+62 [+48, +78]** | sí |
| Propuesta (catalizador y SOFR ≥ IORB o subiendo ≥ 2 pb) | 44 | 45 % | 9 % | +36 [+24, +49] | sí |
| Solo catalizador | 106 | 26 % | 9 % | +17 [+10, +23] | sí |
Con la P-065 (día tenso) igual: actual 75 % frente a 18 %; propuesta 66 %.
- **Se queda la regla actual.** La propuesta pasa pero separa menos.
- Corrección de una lectura anterior: «SOFR ≥ IORB puntuó los 35 días» salía de la lista semanal del registro. En los datos3 de cada día, el motor ya la quitaba en los días sin catalizador (P-021). El registro guardaba los factores de la semana y no los del día; eso está corregido en v6.9.1.

## 2. FedWatch hawkish (cesta off con la etiqueta v2.1). SUSTITUTO: 2 años − EFFR (no hay histórico de FedWatch)
| Versión | Días activa | Off si activa | Si no | Diferencia [IC 90 %] |
|---|---|---|---|---|
| Nivel (2 años − EFFR ≥ 0) | 164 | 3,7 % | 7,4 % | −3,7 [−6,6, −0,5] |
| Cambio en la semana ≥ +10 pb | 166 | 5,4 % | 6,8 % | −1,4 [−5,0, +2,5] |
Con el sustituto, ni el nivel ni el cambio adelantan los off; el nivel va un poco al revés. No se puede juzgar el FedWatch real con esto. La propuesta «por cambio» no mejora con el sustituto: no hay base para cambiar la regla ni para darle más peso.

## 3. Crédito HY ≥ +15 pb en 5 sesiones (cesta off)
| Versión | Días activa | Off si activa | Si no | Diferencia [IC 90 %] |
|---|---|---|---|---|
| Actual | 89 | 7,9 % | 6,3 % | +1,6 [−3,2, +6,9] |
| Con causa (la rentabilidad total también sube) | 89 | igual | igual | igual |
En 2024–26, siempre que el diferencial amplió ≥ 15 pb la rentabilidad total también subió: la «causa» no separa nada en la ampliación. La regla no adelanta los off de la semana siguiente (signo correcto, sin significación). Con la liquidez: +8,7 [−2,1, +21,7].

## 4. Base
Con la etiqueta v2.1 (8 % on, 85 % neutral, 6,5 % off en 2024–26): frecuencia de 2 años 0,265; fórmula actual con historia larga 0,265; fija 20/60/20 0,359. La fórmula del motor está bien si tiene historia larga; en las 7 semanas falló porque la semilla 30/40/30 pesaba mucho con pocas semanas. OJO: la etiqueta v2.1 no es la cesta P-026 (en las 7 semanas: 18/68/14); para fijar la base del informe hace falta reconstruir la cesta P-026 con 2–3 años.

## Qué se concluye
- Liquidez: la regla actual de SOFR ≥ IORB con catalizador es la mejor de las probadas y es lo que hace funcionar la salida de liquidez.
- Cesta: ni FedWatch (sustituto) ni el crédito a +15 pb adelantan los off con 2–3 años. Ninguna propuesta supera a la actual. Nada se cambia en el motor por esta prueba.
- Pendiente: histórico de la cesta P-026 para la base; FedWatch real (CME, de pago) si se quiere medir esa capa de verdad.
