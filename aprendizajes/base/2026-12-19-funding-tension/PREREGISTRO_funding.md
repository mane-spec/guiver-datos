# Prever la tensión de funding y medir su transmisión (19-dic-2026, 18:40 Madrid, ANTES de bajar el histórico)

Mario (19-dic): el foco es el funding, el repo y la transmisión, no el resultado en los activos. Aceptó la métrica
(«vale») y pidió comprobar cómo funciona con los datos de repo, los suyos (datos_repo_fails.zip, 22 sesiones) y los que
se puedan bajar, antes de montar el método nuevo. Su propio LEEME dice que las tasas base necesitan el histórico largo
del NY Fed y de la OFR; se baja por Actions (fuentes oficiales). No se toca main.

## Qué es un día tenso (tres definiciones, fijadas aquí)
- R1 (regla del informe, la principal; es la del zip de Mario): SOFR ≥ IORB y TGCR ≥ IORB. Si falta el TGCR, SRF ≥ 1.000 M.
- R2 (regla de la REV, P-065): SOFR − IORB ≥ +5 pb o sube ≥ +2 pb en el día.
- R3 (tensión fuerte): SOFR − IORB ≥ +10 pb o uso del SRF ≥ 1.000 M.
Comprobación previa: R1 calculada con los datos del NY Fed tiene que dar las mismas 10 sesiones tensas de 22 del zip.

## Previsión (lo que tendría el informe del domingo)
Para cada día de la semana siguiente, P(tenso), con lo conocido el viernes:
- Calendario: último y primer día hábil del mes, fin de trimestre, fin de año, día 15 y siguiente (impuestos y cupones).
- Caja: liquidación neta de cupones del Tesoro ese día (anunciada antes), en miles de millones; vencimientos.
- Estado al viernes: SOFR − IORB y TGCR − IORB, percentil 99 del SOFR − IORB, proporción de días tensos en las 5 y 20
  sesiones anteriores, saldo del RRP (log), uso del SRF la semana anterior, cambio del TGA en la semana.
Modelo: logística con L2 (C = 0,3), hacia delante por años: prueba 2023, 2024, 2025 y 2026, entrenando con todo lo
anterior desde ago-2021 (cuando empieza el IORB).
Referencias:
- F: la frecuencia del entrenamiento.
- M: regla mecánica «fin o inicio de mes, o liquidación de cupones ≥ 20.000 M», con la probabilidad que tuvo en el
  entrenamiento cuando avisa y cuando no.
- P: persistencia (el viernes fue tenso o no), igual.
Segunda versión, «de víspera»: lo mismo con el estado al cierre de D-1 (el informe se actualiza a diario).

## Criterio (una sola hipótesis que decide, α = 0,05)
El modelo del domingo mejora en Brier a la MEJOR de las tres referencias sobre R1, con p < 0,05 (bootstrap por bloques
de 4 semanas, 2000 réplicas) y mejora en 2023–24 y en 2025–26. Se informa lo mismo para R2 y R3 y para la versión de
víspera (no deciden), más precisión y cobertura con aviso cuando P ≥ 30 %, y la calibración por tramos.
Límite conocido: el régimen cambió (5 % de días tensos en 2022, 31 % en 2025); la frecuencia móvil lo recoge solo en parte.

## Transmisión (se mide aparte; dos hipótesis, α = 0,025 cada una, una cola)
Canales, del día D y de D+1 a D+2: bolsa (rv de la v2.1), forex (tramo de mediodía siguiente, medida alineada),
crédito (cambio del BAA−10Y), VIX (cambio), y la nota de la cesta. Semanal: fails de Treasuries (OFR).
- TR1: los días de tensión fuerte (R3) acaban off (bolsa de D a D+2 negativa) más veces que los días sin tensión.
- TR2: la tensión que NO estaba prevista (día tenso con P del domingo < 20 %) se transmite más que la prevista (P ≥ 40 %).
Descriptivo: lo mismo con R1 y R2, primer día de un episodio frente a los siguientes, y fails de la semana.
Lo de «se cancela porque alguien habla» no se puede medir con series: se deja preparado el campo «causa» para el registro en vivo.
