# Prever la tensión de funding (19-dic-2026): punto de partida y métrica propuesta

Mario (19-dic): «el foco no está en los activos, está en el funding, la transmisión, la financiación y el repo, no en
el resultado, porque muchas veces hay tensión y no se materializa por lo que sea».

## Punto de partida (descriptivo, antes de preregistrar nada)
Día tenso según la regla del informe (P-065): SOFR − IORB ≥ +5 pb o sube ≥ +2 pb en el día.
Datos: SOFR e IORB de FRED (IORB existe desde jul-2021), subastas de fiscaldata. Periodo ene-2022 a oct-2026: 1.205 días,
164 tensos (13,6 %). Por años: 2022 5 %, 2023 4 %, 2024 10 %, 2025 31 %, 2026 21 %.

| Regla mecánica (sí/no) | Dice «tenso» | Precisión | Cobertura |
|---|---|---|---|
| Fin o inicio de mes | 116 días | 41 % | 29 % |
| Liquidación neta de cupones ≥ 20.000 M | 130 | 49 % | 39 % |
| Fin de mes o liquidación de cupones | 180 | 41 % | 45 % |
| Liquidación neta con letras ≥ 20.000 M | 275 | 32 % | 54 % |
| Ayer fue tenso | 163 | 37 % | 37 % |
| Ayer tenso, fin de mes o cupones | 299 | 38 % | 70 % |
| Día 15 (impuestos y cupones) | 118 | 21 % | 15 % |

El informe (REV de v6.9, 26 días de nov–dic 2026): precisión 7 de 11 (64 %) y cobertura 7 de 9 (78 %). Va mejor que las
reglas mecánicas, con pocos días.
A diferencia del lado de la cesta, aquí sí hay señal: un día con liquidación de cupones es tenso el 49 % de las veces,
frente al 13,6 % de un día cualquiera.

## Métrica propuesta a Mario (pendiente de su sí)
1. Día tenso: la regla del informe, sin tocar. Además un segundo escalón, «tensión fuerte» (SOFR − IORB ≥ +10 pb o uso
   del SRF), porque no es lo mismo +5 que +15.
2. La previsión se da como probabilidad de tensión de cada día y se puntúa con Brier frente a dos referencias: la
   frecuencia (13,6 %) y la regla mecánica «fin de mes o liquidación de cupones». Se mantiene la tabla de
   acierto / fallo / sorpresa / calma con precisión y cobertura.
3. La transmisión se mide aparte y solo en los días tensos: qué hizo cada canal (repo GC y tripartito, fails, crédito,
   forex, bolsa) en D, D+1 y D+2, y la causa apuntada cuando no llega (quién habló, qué se canceló).

## Resultado de la comprobación (19-dic-2026, funding.py → resultados_funding.json)

Datos: tipos del NY Fed (SOFR, TGCR, percentil 99), operaciones repo y RRP del NY Fed, fails de OFR, caja del Tesoro (DTS), subastas de fiscaldata, IORB. La regla R1 calculada con el NY Fed coincide en las 22 sesiones del zip de Mario (10 tensas de 22).

Desviaciones del preregistro, anotadas antes de mirar el resultado:
- El estado «del domingo» usa los tipos hasta el jueves (el SOFR del viernes sale el lunes) y las operaciones hasta el viernes.
- En 2021–2023 no hubo ningún día tenso con R1 ni con R3. Si el entrenamiento no tiene días tensos, el modelo da la frecuencia.

Frecuencia de días tensos por año: R1 0 % hasta 2023, 1,6 % en 2024, 19,7 % en 2025, 13,5 % en 2026. R2 4–5 % en 2022–23, 9,6 % en 2024, 31 % en 2025, 19 % en 2026. R3 12 % en 2025, 2,4 % en 2026.

### Previsión de la tensión (prueba 2023–oct-2026, 956 días)

| Objetivo | Tensos | Modelo domingo | Modelo víspera | Frecuencia | Regla mecánica | Persistencia |
|---|---|---|---|---|---|---|
| R1 (informe) | 81 | 0,1243 | 0,0984 | 0,0819 | 0,0809 | 0,0686 / 0,0646 |
| R2 (P-065) | 152 | 0,1580 | 0,1670 | 0,1418 | 0,1286 | 0,1409 |
| R3 (fuerte) | 38 | 0,0496 | 0,0552 | 0,0394 | 0,0387 | 0,0407 |

(Brier, menor es mejor.) **La hipótesis decisoria no se cumple**: el modelo del domingo es peor que la mejor referencia en R1 (p 1,0). No aprueba ninguno.

Por qué falla: el modelo ordena bien los días pero exagera. En R1 víspera, cuando da más del 60 % la tensión llega el 38 % de las veces, y cuando da menos del 10 % llega el 2 %. Aprende de 2025 que «RRP vacío = tensión» y en 2026 el RRP sigue vacío pero la tensión baja (Brier 0,30–0,33 en 2026 frente a 0,11–0,12 de la persistencia). Solo hay un régimen de tensión en la muestra.

Lo que sí funciona, sin modelo:
- Regla mecánica (fin o inicio de mes, o liquidación neta de cupones ≥ 20.000 M): R1 precisión 34 %, cobertura 30 % (frecuencia 8,5 %); R2 precisión 47 %, cobertura 43 % (frecuencia 16 %); R3 precisión 24 %, cobertura 45 % (frecuencia 4 %).
- Persistencia (ayer tenso) en R1: la mejor referencia.
- Aviso del modelo de víspera con P ≥ 30 %: cobertura 77 % en R1 con precisión 26 %.

### Transmisión (jul-2021 a dic-2026, 1.335 días)

- TR1, tensión fuerte frente a calma, bolsa de D a D+2 a la baja: 46,5 % (43 días) frente a 43,9 % (1.131 días), p 0,40. **No hay transmisión medible.**
- TR2, tensión por sorpresa frente a prevista por la regla mecánica: 46 % off (50) frente a 38,5 % (26), p 0,19. Va en el sentido de «lo previsto no se materializa», sin confirmar.
- Descriptivo: el primer día de un episodio R1 (30 casos) la bolsa sube de D a D+2 (30 % off, +0,59 de media, VIX −1,9 %); en los días siguientes del episodio (65) 49 % off, bolsa −0,23, VIX +2,6 %, crédito +0,4 pb. En D+1 a D+2 tras tensión fuerte, 58 % off frente a 44 % en calma.
- Fails: en semanas con 3 o más días tensos suben 10.000 M esa semana y bajan 8.000 M la siguiente (17 semanas).

### Conclusión

El modelo estadístico preregistrado no sirve tal cual. La base para el método nuevo es la regla mecánica más la persistencia, con una probabilidad ajustada al régimen reciente (no al nivel del RRP de toda la historia). La transmisión no se ve en el día de la tensión; la pista es la duración del episodio (del segundo día en adelante) y si la tensión estaba prevista o no. Ambas son pistas, no resultados.

## Método con opciones (19-dic-2026, PREREGISTRO_metodo.md, metodo.py → resultados_metodo.json)

Consejo (5 asesores, 5 revisores) sobre el diseño: 2023–oct-2026 ya está visto, así que es exploratorio y lo que decide es el registro en vivo; las referencias con la misma información que el método; un control B0 para que las opciones no ganen solo por recalibrar; dos variables de opciones con mecanismo escrito en vez de cinco; contraste por bloques. Todo incorporado antes de calcular.

Método A: frecuencia del último año en la celda «regla de calendario y cupones sí/no × último día conocido tenso sí/no». Prueba 2023–oct-2026, 956 días, Brier:

| Objetivo, información | A | Persistencia | Regla mecánica | Frecuencia 250 | Frecuencia |
|---|---|---|---|---|---|
| R1 domingo | 0,0690 | 0,0691 | 0,0784 | 0,0761 | 0,0797 |
| R1 víspera | 0,0628 | 0,0618 | 0,0783 | 0,0758 | 0,0796 |
| R2 domingo | 0,1139 | 0,1362 | 0,1235 | 0,1268 | 0,1377 |
| R3 domingo | 0,0356 | 0,0353 | 0,0377 | 0,0389 | 0,0387 |

- **H1 no se cumple**: en R1, A empata con la persistencia (p 0,49) y solo gana a la frecuencia móvil (p 0,001). Por año frente a la mejor referencia: 2025 −0,0020, 2026 +0,0029.
- En R2 (P-065), A gana a todas las referencias (p ≤ 0,005; 2025 +0,039, 2026 −0,006). No era la decisoria y 2026 sale en contra.
- Avisos de A con P ≥ 30 % el domingo: R1 51 avisos, precisión 35 %, cobertura 22 %; R2 72 avisos, precisión 64 %, cobertura 30 %. La víspera en R1: 81 avisos, 42 % y 42 %.
- Corrección: la regla mecánica sola en R1 acierta el 19 % de sus 142 avisos en 2023–26 (cobertura 33 %). El «34 %» de la sección anterior contaba solo los años en que la regla ya había aprendido (2025–26). En R2 sí es 46,5 % y 43 %.

Opciones (log VIX/VIX3M y cambio del VIX en 5 sesiones), B frente al control B0:

| Objetivo, información | Días activos | B0 | B | Mejora | p (dos colas) |
|---|---|---|---|---|---|
| R1 domingo | 230 (desde dic-2025) | 0,1850 | 0,1978 | −0,0129 | 0,015 (empeora) |
| R1 víspera | 230 | 0,1643 | 0,1677 | −0,0033 | 0,30 |
| R2 domingo | 539 (desde sep-2024) | 0,1732 | 0,1738 | −0,0006 | 0,85 |
| R2 víspera | 539 | 0,1718 | 0,1706 | +0,0011 | 0,40 |

- **H2 no se cumple**: las opciones no mejoran la previsión de tensión; en R1 con la información del domingo la empeoran. Una a una (exploratorio, R1 domingo): VIX9D/VIX −0,0004 (p 0,85), VVIX −0,0063 (p 0,63), SKEW +0,0014 (p 0,74). El placebo (opciones de un año antes) da −0,0105 (p 0,30): del mismo orden que las reales.
- Potencia baja: en R1 solo hay 230 días activos con 42 tensos. Es «no demostrado», no «demostrado que no».
- La recalibración B0 también empeora a A (0,185 frente a 0,149 en esos días): ajustar con toda la historia vuelve a exagerar. A, que solo mira el último año, es lo más estable.

Conclusión: el método que queda es A, que no gana a «el último día conocido fue tenso» en R1 y sí en R2. Las opciones no entran. Lo que decide es el registro en vivo desde el 20-dic-2026 (10 episodios nuevos).

## Frente a la previsión de funding que ya hace el informe (exploratorio, comparar_informe.py)

Mismos 27 días (2-nov a 10-dic-2026), tensión P-065, que coincide 27/27 con la columna «tenso» del informe. Fiscaldata no da subastas de nov–dic, así que en esos días la regla mecánica usa las marcas del propio informe (settle_neto_absorcion20, fin de mes) más el primer y último día del mes: la comparación es en parte circular.

| | Avisos | Aciertos | Precisión | Cobertura |
|---|---|---|---|---|
| Informe | 11 | 7 | 64 % | 78 % |
| Método A (P ≥ 30 %, domingo) | 11 | 7 | 64 % | 78 % |
| «Último día conocido tenso» | 5 | 3 | 60 % | 33 % |

No mejora: es la misma señal. El aviso del informe ya es la regla de liquidación de cupones y fin de mes; el método solo le pone una probabilidad (cerca del 50 % en los días marcados y del 17 % en el resto; Brier 0,182 frente a 0,232 de la frecuencia). Cambian dos días que se compensan: el método avisa el 2-nov (primer día del mes, hubo tensión) y no el 2-dic (el informe sí, por su «ventana de presión», y hubo tensión). Con la regla SOFR y TGCR sobre IORB, las marcas del informe aciertan 9 de 11 (82 %, cobertura 64 %) y el método avisa más (22 avisos, 55 %, cobertura 86 %).

## Opciones y transmisión (PREREGISTRO_transmision_opciones.md, transmision_opciones.py)

1.335 días, jul-2021 a dic-2026. Señal con el cierre de D−1: VIX/VIX3M por encima de su mediana de 250 sesiones («opciones nerviosas»). Resultado = bolsa a la baja de D a D+2.

| | Opciones nerviosas | Opciones tranquilas |
|---|---|---|
| Día tenso P-065 (80 / 94) | 27,5 % | 45,7 % |
| Tensión fuerte (18 / 25) | 22 % | 64 % |
| Día tenso regla del informe (53 / 42) | 38 % | 50 % |
| Día de calma | 46,2 % | 41,5 % |

- **La hipótesis preregistrada no se cumple**: esperaba más transmisión con las opciones nerviosas y sale al revés (p 0,99 en el sentido previsto).
- El resultado contrario es grande y no estaba previsto, así que es una **pista, no un resultado**: la tensión se transmite cuando las opciones están tranquilas. Diferencia de −18 puntos en días tensos frente a +5 en calma; diferencia de diferencias −23 puntos (p a dos colas ≈ 0,007). Con tensión fuerte, el VIX sube después el 84 % de las veces con opciones tranquilas y el 22 % con nerviosas; el crédito se amplía el 56 % frente al 28 %.
- Lectura posible (sin comprobar): con las opciones ya nerviosas el mercado está cubierto y la tensión no sorprende; con las opciones tranquilas la tensión pilla al mercado sin cobertura. Va en el mismo sentido que «la tensión prevista no se materializa» (TR2).
- Otras variables (exploratorio): cambio del VIX en 5 días y VIX9D/VIX, nada; SKEW alto 43 % frente a 32 % (p 0,10); VVIX alto 41 % frente a 33 % (p 0,20).
- Para confirmarlo hace falta el registro en vivo con la regla ya escrita en este sentido: día tenso + VIX/VIX3M por debajo de su mediana de 250 sesiones.

## Ronda amplia sobre la transmisión (PREREGISTRO_ronda_transmision.md; pista_a.py, ronda_bc.py)

Búsqueda en internet con 6 agentes: INVESTIGACION_transmision.md. Datos nuevos bajados: OFR FSI, repo por segmento del OFR, repo patrocinado, primary dealers, COR3M, VXTLT, IOER.

**A. Comprobaciones de la pista de opciones (2021–26)**
- A1 rebote: pasa. La interacción tenso × opciones tranquilas sigue tras controlar por la bolsa de los 5 días previos y el nivel del VIX (p 0,001).
- A2 episodios: pasa. 63 episodios, 45,5 % frente a 26,7 %. Quitando 2026 la diferencia casi desaparece (+0,4 puntos).
- A3 ventana limpia D+1 a D+2: **no pasa**. 50 % frente a 45 %, diferencia de diferencias +6,5 puntos, p 0,23. El efecto está en el mismo día D, no después.
- Por años: 2026 aporta +49 puntos; 2025, +8; 2024, +6. Placebo de fechas: p 0,001. Rendimiento medio D a D+2 en día tenso: +0,02 con opciones tranquilas y +0,52 con nerviosas.

**B. Réplica 2018–jul-2021 (nunca mirada; 821 días, 197 tensos con SOFR − IOER)**: **no se replica**. Opciones tranquilas 41,2 % de caídas, nerviosas 45,0 %; diferencia de diferencias −1,8 puntos (p 0,56). Sin marzo–abril de 2020, igual.

La pista de las opciones queda descartada: falla la ventana limpia y no se replica. Era un rebote del mismo día, concentrado en 2026.

**C. Variables nuevas (días tensos P-065, 2021–26)**
- C1 tensión fuera de calendario: 37,0 % frente a 38,4 % la de calendario (p 0,56). Nada. En crédito HY a 5 sesiones, 46 % frente a 39 % (p 0,19).
- C2 GCF − triparty: no se puede calcular, el OFR solo da 280 valores de GCF. Sustituto no preregistrado, DVP − triparty alto: 43,3 % frente a 32,0 % (p 0,09; diferencia de diferencias +15 puntos, p 0,07); en crédito, nada. Pista débil.
- C3 subíndice Funding del OFR FSI alto: 36,2 % frente a 39,1 % (p 0,63). Nada; en crédito sale al revés.
- Actuaciones de la Fed (9 fechas, descriptivo): tras el anuncio del fin del QT (29-oct-2025) el SOFR − IORB pasó de 12 a 23 pb y la bolsa cayó; tras el fin efectivo (1-dic-2025) bajó de 16 a 6 pb. Sin patrón común en la bolsa.

**Nada aprueba.** Van unas 165 pruebas.
