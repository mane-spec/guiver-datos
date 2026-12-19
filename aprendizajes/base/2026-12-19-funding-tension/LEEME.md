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
