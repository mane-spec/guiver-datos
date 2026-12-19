# Ronda 6 (19-dic-2026): Tesoro, días del BoJ y gamma de dealers. Nada aprueba.

PREREGISTRO_ronda6.md · bajar.py (Actions) · fechas_boj.py → boj_decisiones.csv · ronda6.py → resultados_ronda6.json
Uso: `python3 -I ronda6.py <aprendizajes/base> resultados_ronda6.json`. α = 0,0125 por prueba. 2012–2026.

| Prueba | Resultado |
|---|---|
| T. Semanas de mucha liquidación de cupones con el RRP < 100.000 M (92 semanas) | 66 % on frente a 59 % el resto: al revés de la hipótesis (p 0,92). Días de liquidación ≥ 50.000 M: 61 % on frente a 54 %. No aprueba. |
| B. Día de decisión del BoJ, pata de forex (143 días) | 49 % on frente a 53 % (p 0,31); D+1 47 % frente a 53 % (p 0,14); cesta entera igual que el resto. No aprueba. |
| G1. Gamma negativa y movimiento grande del Nasdaq (151 días) | «Revierte» el 55 % frente al 48 % del control (p 0,036, no llega a 0,0125). Pero tras una caída sale on el 57 % y tras una subida el 56 %: no es reversión, es la base. No aprueba. |
| G2. Cambio de la gamma → día siguiente | Brier +0,0002, p 0,19; no mejora hasta 2019. No aprueba. |

Ojo con G2 (exploratorio, después de ver los datos): cuando la gamma sube más de 1 σ, el día siguiente sale on el 60 %,
y cuando baja, el 50 % (diferencia de 10 puntos, positiva en los cuatro tramos de años). PERO está contaminado: la pata
de forex de la etiqueta v2.1 va de mediodía a mediodía de Nueva York (FRED H.10), y la gamma se mide al cierre de la
víspera, así que la tarde de la víspera cuenta en los dos lados. En forex da 60 % frente a 49 %; en la pata de bolsa
(cierre a cierre, limpia) solo 56 % frente a 52 %. No es una señal utilizable sin cierres de divisas alineados.
Lo mismo vale para cualquier prueba «con datos de la víspera» sobre la cesta entera.

SqueezeMetrics no es fuente oficial: Mario la autorizó el 19-dic-2026 solo para este estudio.

## Medida diaria alineada (PREREGISTRO_alineado.md, alineado.py, resultados_alineado.json)
Nota alineada para una señal del cierre de t = 0,5 × bolsa de t+1 + 0,5 × forex de t+2 (mediodía t+1 → mediodía t+2).
% on el día siguiente tras «sube > 1 σ» / tras «baja > 1 σ» (2012–26):

| Señal del cierre | Como se medía (con solape) | Solo bolsa | Alineada |
|---|---|---|---|
| Cambio de la gamma | 60,5 / 49,9 | 56,1 / 52,2 | 56,1 / 50,7 (p 0,04) |
| Nasdaq del día | 56,9 / 50,3 | 54,4 / 52,9 | 53,2 / 53,0 |
| Baja / sube el VIX | 57,2 / 50,2 | 55,7 / 51,9 | 57,8 / 52,5 (p 0,04) |
| Bitcoin (día UTC) | 59,8 / 49,7 | 58,8 / 53,4 | 55,9 / 51,6 (p 0,09) |
| Nota de la cesta | 54,9 / 53,3 | 54,6 / 52,7 | 54,8 / 53,2 |

- La prueba que decidía (gamma sobre la alineada, hacia delante, α 0,0125): Brier −0,0004, p 0,86. No aprueba.
- La mitad de lo que se veía con la gamma y todo lo del Nasdaq era solape. Con la medida limpia quedan unos 4–5 puntos
  en los días extremos de gamma, VIX y Bitcoin (un 25–30 % de los días), sin pasar el criterio.
- La medida alineada es prudente: no cuenta las 20 horas de forex entre el cierre y el mediodía siguiente.
