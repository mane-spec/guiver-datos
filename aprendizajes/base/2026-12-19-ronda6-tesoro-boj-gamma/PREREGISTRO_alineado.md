# Anexo a la ronda 6: medida diaria sin desfase de horario (19-dic-2026, 18:15 Madrid, antes de calcular)

Mario: «pues que se mida de otra forma, de forma diaria». El problema: en la etiqueta v2.1 la bolsa va de cierre a
cierre (16:00 NY) y el forex de mediodía a mediodía (12:00 NY, FRED H.10; no hay cierres de divisas en fuentes
oficiales gratuitas). Una señal del cierre de t se solapa 4 horas con el forex del día t+1.

## Medida alineada (diaria)
Para una señal conocida al cierre de t:
  nota alineada = 0,5 × bolsa de t+1 (cierre t → cierre t+1) + 0,5 × forex de t+2 (mediodía t+1 → mediodía t+2).
Todo lo que se puntúa pasa DESPUÉS de conocer la señal. Coste: se pierden las 20 horas de forex entre el cierre de t y
el mediodía de t+1 (Asia y Europa), así que es una medida prudente: si hay señal ahí, no se verá.
Se informa en tres versiones para ver cuánto era solape: (a) la de antes (nota de t+1, contaminada), (b) solo bolsa de
t+1 (limpia), (c) la alineada. Y (d) forex solo de t+2.

## Prueba que decide (α = 0,0125, la misma de G2)
Cambio de la gamma (z de 60 días) al cierre de t sobre la nota alineada: logística hacia delante por años con el signo
impuesto (sube la gamma → más on), Brier frente a la constante, mejora antes y después de 2020. Además, la diferencia de
% on entre «sube > 1 σ» y «baja > 1 σ», con bootstrap por bloques de 20 días.

## Revisión de las pistas de víspera (descriptivo, no decide)
Con las mismas tres versiones: Nasdaq de t (en σ de 20 días), cambio del VIX de t, Bitcoin del día UTC t (pista p 0,06
de la ronda 2), nota de la cesta de t. Para cada una: % on tras «sube > 1 σ» y tras «baja > 1 σ», y p de la diferencia.
Sirve para saber cuánto de lo visto antes era solape. No reabre esas pistas.
