# Motor 7 v2.1+VIX9D frente a v6.9 en las semanas publicadas (19-dic-2026, petición de Mario antes de fusionar)

v6.9 no se puede repetir hacia atrás: depende de lo que el analista mete cada semana. Las únicas probabilidades de v6.9 guardadas son las de 3 semanas publicadas: cortes del 31-oct, 7-nov y 14-nov (copias-sistema/historial-antes-18nov.json). Son 14 días con etiqueta v2.1 (el 11-nov fue festivo).

Motor 7 v2.1+VIX9D, calculado con el código de la rama integracion-motor7-v21 y los VIX de Cboe hasta cada viernes. Métricas acordadas: RPS de 3 clases con laterales suaves, Brier con laterales y Brier del día fuerte (on u off).

| | RPS | Brier con laterales | Brier del día fuerte |
|---|---|---|---|
| v6.9 publicado | **0,140** | **0,453** | 0,316 |
| Motor 7 v2.1+VIX9D | 0,162 | 0,573 | **0,268** |
| Base (frecuencia 15 % fuerte, 58 % on) | 0,167 | 0,599 | 0,273 |

- En esas 3 semanas hubo 4 días fuertes de 14 (29 %, el doble de lo normal) y casi todos los demás fueron laterales. Eso favorece a v6.9, que reparte más probabilidad hacia on y off. El motor 7 da un ~80 % de neutral casi todos los días.
- El motor 7 acierta mejor CUÁNTO se mueve el día (Brier del día fuerte) y v6.9 mejor la forma de 3 clases.
- Con 14 días no se puede decidir. En la validación larga (2016–2026), el motor 7 mejora a la frecuencia un 1,45 % en el día fuerte, pero contra v6.9 no hay historia comparable.

## Ampliación con el historial de Mario (19-dic-2026, 10:45)
Mario subió `historial_probabilidades_v6.9.csv` (cortes 31-oct a 13-dic). Con etiqueta v2.1 (hasta el 11-dic) quedan 28 días, 8 fuertes. `comparar_ampliado.py` (VIX de Cboe hasta el viernes de cada corte). Los 14 días de antes se reproducen igual.

| 28 días | RPS | Brier con laterales | Brier del día fuerte |
|---|---|---|---|
| v6.9 publicado | 0,135 | 0,457 | 0,308 |
| Motor 7 v2.1+VIX9D | **0,129** | **0,454** | **0,215** |
| Base (frecuencia) | 0,134 | 0,484 | 0,223 |

- Diferencia de RPS v6.9 − motor 7: +0,006, t = 0,4: empate estadístico.
- En los 8 días fuertes gana v6.9 (RPS 0,315 frente a 0,412); en los 20 tranquilos gana el motor 7 (0,015 frente a 0,063). El motor 7 gana en RPS 21 de 28 días, casi todos tranquilos.
- Las 3 semanas nuevas (22-nov a 6-dic, 3 fuertes de 14) van claramente para el motor 7 (0,095 frente a 0,131), pero el motor 7 apenas mejora a la base.
- Conclusión: sigue sin ganador claro. La regla de los 40 días se mantiene; estos 28 días no cuentan para ella (no eran sombra fijada antes).

## Historial ampliado (con «dijimos», 19-dic, 10:51)
- Las probabilidades on/neutral/off son idénticas a las del primero: la tabla de 28 días no cambia.
- Lado dicho (columna `dijimos`; 27 off, 6 on, 2 empate) frente a la etiqueta v2.1:
  - Días fuertes: 4 de 8 (50 %). «Siempre on», que es lo que hace el motor 7, también acierta 4 de 8.
  - Días fuertes y laterales con lado: 12 de 22 (55 %), frente a 9 de 22 de «siempre on». Con 22 días no es significativo (binomial p ≈ 0,4).

## Con la clasificación del propio informe (REV de 5 niveles, 19-dic, 10:56)
Mario pidió medir con la cesta del REV (resultado_real del historial: on/neu/off; nc fuera) y con las referencias del informe (base del momento y 30/40/30), Brier de 3 clases. 22 días, 7 fuertes. Días en `dias_rev.csv`.

| 22 días | Brier (3 clases) |
|---|---|
| v6.9 publicado | 0,664 |
| Motor 7 v2.1+VIX9D | **0,494** |
| Base del momento (25/50/25, 20/60/20, 25/55/20) | 0,529 |
| Fija 30/40/30 | 0,604 |

- Diferencia v6.9 − motor 7: +0,170, t = 1,42 (no significativo); el motor 7 gana 15 de 22 días.
- v6.9 no gana a ninguna de las dos referencias en estas 6 semanas; el motor 7 gana a las dos.
- Dirección en los 7 días fuertes: v6.9 «dijimos» 2 aciertos y 5 al revés; el motor 7 (siempre on > off) 4 y 3.

## REV niveles 4 y 5 (pistas paralelas y funding), 19-dic, 11:05
`rev_resto.py` con los paquetes del 11-dic y 18-dic (Nasdaq 100 de FRED, AUD/JPY fixing BCE, SOFR, IORB, TGA). Russell no está en el paquete. AUD/JPY es el fixing de las 14:15 CET, no el cierre de NY.

Pistas paralelas (Brier 3 clases; umbrales del informe):
| | Nasdaq ±0,7 % (29 días, 22 fuertes) | AUD/JPY ±0,3 % (30 días, 18 fuertes) |
|---|---|---|
| v6.9 | 0,766 | 0,671 |
| Motor 7 | 1,121 | 0,911 |
| Base del momento | 0,781 | 0,701 |
| Fija 30/40/30 | **0,692** | **0,660** |
- Dirección v6.9: Nasdaq 11/22, AUD/JPY 11/18.
- El motor 7 pierde mucho aquí: está entrenado para la cesta (día fuerte ~15 %) y da ~80 % neutral; con estos umbrales y semanas tan movidas, 3 de cada 4 días son «fuertes». Ninguno gana al 30/40/30.

Funding y transmisión (día tenso: SOFR − IORB ≥ 5 pb o el diferencial sube ≥ 2 pb; prevista aproximada: primer/último hábil del mes o TGA sube ≥ 20 bn; no es la previsión del informe):
- 28 días: acierto 5, fallo 2, sorpresa 4, calma 17. 9 días tensos.
- Transmisión 0 de 9: en los días tensos la cesta dio 1 on, 7 neutrales y 1 nc. Los 3 off (5-nov, 7-dic y 10-dic) llegaron sin tensión. Cuadra con los ejemplos de Mario (30-nov a 4-dic: 3/3 tensos, 0 transmisión; 7–11-dic sin tensión).
- v6.9 subió algo el off en días tensos (37 % frente a 34 %) y no compensó; el motor 7 no usa funding (20 % frente a 19 % de día fuerte).
Marcador de capas: no se puede medir sin las lecturas por capa de cada informe (evaluacion.json del proyecto REPORTES POR PARTES).

## Funding con la previsión real del informe y marcador de capas (19-dic, 11:10)
Archivos de Mario: `funding_prevista_por_dia.csv` y `capas_por_semana.csv`. Sustituyen a la aproximación mecánica de arriba.
- Funding (26 días con veredicto): acierto 7, fallo 4, sorpresa 2, calma 13. De 11 días con tensión prevista hubo tensión en 7 (64 %); de 9 días tensos se habían previsto 7 (78 %). La previsión de tensión funciona.
- Transmisión 0 de 8 clasificables: en los 9 días tensos la cesta dio 7 neutrales, 1 on y 1 nc. Días con tensión prevista: 1 off de 10 clasificables. Días sin ella: 2 off de 12. La tensión de funding no adelantó los off en estas 6 semanas.
- Marcador de capas (9 capas × 3 semanas = 27): acierto 9, a medias 7, fallo 3, sin dato 8. Mejores: Cash/settlements (2 aciertos, 1 a medias) y FedWatch (2 y 1). Peor: Crédito (1 acierto, 2 fallos) y Fails (2 a medias, 1 fallo). Auctions, MOVE, Banca y XEURBI solo tienen 1 semana con dato.
- Nada de esto cambia la comparación de probabilidades: ni v6.9 ni el motor 7 ganan por usar o no el funding.

## Con el paquete completo de v6.9 de Mario (19-dic, 11:45) — `paquete_v69/`
- Los resultados oficiales coinciden con los del historial: mi Brier por día reproduce el oficial exactamente (diferencia máxima 0,0000 en 18 días; 72 filas de pistas, también 0,0000).
- Cesta REV (22 días): v6.9 publicado 0,664, v6.9 con lo usado en la evaluación (10-dic 35/31/34) 0,657; motor 7 0,494; base 0,529; 30/40/30 0,604. No cambia la conclusión.
- Pistas oficiales (29 días, cierres del informe, con Russell):
  | | Nasdaq | Russell | AUD/JPY |
  |---|---|---|---|
  | v6.9 | 0,760 | 0,650 | **0,629** |
  | Motor 7 | 1,121 | 0,747 | 0,931 |
  | Base | 0,781 | **0,595** | 0,691 |
  | 30/40/30 | **0,692** | 0,637 | 0,664 |
  Con el AUD/JPY oficial (cierre, no el fixing BCE), v6.9 sí gana a las dos referencias en AUD/JPY.
- Transmisión, también por canales: en los 9 días tensos, todos los canales fueron de media más risk-on que en el resto (crédito +0,11 frente a −0,17 σ; refugio +0,40 frente a +0,09; dólar/carry +0,06 frente a −0,20). Al día siguiente: 2 on, 0 off. No hay transmisión parcial ni con retraso.
- La hipótesis de Mario (la tensión se cancela porque alguien habla y el mercado sube) no se puede medir con el registro: la causa solo se anota en días fuertes (solo el 1-dic entre los tensos: «rebote con el funding relajándose tras fin de mes»).
- Semana de prueba 26–30 oct (v6.1) fuera: no es v6.9 y no tiene corte ni base.
