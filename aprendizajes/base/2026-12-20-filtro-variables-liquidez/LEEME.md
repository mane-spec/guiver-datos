# Filtro econométrico de variables para el on/off de liquidez (20-dic-2026)

Preregistrado en PREREGISTRO.md. Código: filtro.py → resultados.json. Muestra oct-2021 a oct-2026, 1.267 días; 165 tensos con la P-065 y 81 con la regla del informe. Cada variable se mide con lo que se sabe la víspera y por encima de la persistencia (y del calendario, si no es de calendario).

Tres comprobaciones: aporte propio (p con bootstrap por bloques y corrección por el número de variables), mismo signo en 2021–24 y 2025–26, y mejora fuera de muestra en 2024–26.

## Tensión P-065

| Variable | Capa | Aporte propio | Estable | Fuera de muestra | Veredicto |
|---|---|---|---|---|---|
| Liquidación neta de cupones | Cash/settlements | sí (p 0,003) | sí | +0,0226 | se queda |
| Fin o inicio de mes | Cash/settlements | sí (p 0,003) | sí | +0,0092 | se queda |
| Fecha de impuestos | Cash/settlements | sí (p 0,003) | sí | +0,0067 | se queda |
| Fin de trimestre | Cash/settlements | sí (p 0,003) | sí | +0,0061 | se queda |
| Cupones subastados en 5 sesiones | Auctions/duration | sí (p 0,003) | sí | +0,0015 | se queda |
| Saldo del RRP | Funding | sí (p 0,003) | sí | −0,0430 | dudosa |
| 2 años − EFFR, cambio 5 d | FedWatch (sustituto) | sí (p 0,005) | sí | −0,0004 | dudosa |
| Repo de dealers, cambio 4 semanas | Reservas y dealers | no (p 0,18) | sí | +0,0007 | dudosa |
| Reservas, cambio 4 semanas | Reservas y dealers | no (p 0,97) | sí | +0,0002 | dudosa |
| TGA, cambio 5 d | Cash/settlements | no (p 0,07) | sí | −0,0001 | fuera |
| BAA − 10 años, cambio 5 d | Crédito | no (p 0,09) | sí | −0,0019 | fuera |
| Crédito del OFR, cambio 5 d | Crédito | no (p 0,17) | sí | −0,0007 | fuera |
| VXTLT | MOVE (sustituto) | no | no | −0,0030 | fuera |
| Liquidación neta de letras | Cash/settlements | no | no | −0,0010 | fuera |
| SOFR − IORB, TGCR − IORB, cola del SOFR, EFFR − IORB, SRF, bilateral − triparty, repo patrocinado | Funding | no | varía | negativa | fuera |
| Fails de entrega | Fails | no (p 0,42) | no | −0,0010 | fuera |
| Posición neta de dealers | Reservas y dealers | no | no | −0,0014 | fuera |
| VIX/VIX3M | Opciones de bolsa | no (p 0,59) | sí | −0,0005 | fuera |

## Regla del informe (SOFR y TGCR sobre IORB)

No hubo días tensos antes de 2024, así que la estabilidad no se puede comprobar y ninguna variable puede pasar las tres. Con aporte propio y mejora fuera de muestra: cupones netos, fin o inicio de mes, fin de trimestre, fecha de impuestos, TGCR − IORB, cola del SOFR y bilateral − triparty. El saldo del RRP y el VXTLT tienen aporte en la muestra entera y empeoran fuera de muestra.

## Lectura

- La capa que tiene alfa propio para anticipar la tensión es **Cash/settlements**, y con ella **Auctions**. Salen dos variables que el método no usaba: fin de trimestre y fecha de impuestos, y los cupones subastados en la semana.
- El nivel del funding (lo cerca que está el SOFR del IORB) ayuda con la regla del informe, porque es un umbral de nivel, y no con la P-065.
- El RRP explica mucho mirando atrás y falla hacia delante: es régimen, no señal. Fue lo que hundió el modelo del 19-dic.
- Crédito, fails, opciones y el sustituto del MOVE no anticipan la tensión del día siguiente, medidos en bruto. Crédito queda cerca (p 0,09 y 0,17, signo estable) y es donde puede cambiar algo la distinción entre razón buena y mala.
- Sin dato público: Banca, XEURBI y el MOVE original.
- Es un filtro sobre datos ya vistos en parte: lo que se queda se valida en vivo.

## 20-dic-2026 — Capas que faltaban (banca, XEURBI, MOVE) y si mejoran las probabilidades

Mario preguntó si las de «Fuera» y las «sin medir» estaban medidas y si mejoran las probabilidades. Preregistro: PREREGISTRO_capas_que_faltaban.md; cálculo: filtro2.py; resultados2.json; datos de FRED en datos/ (bajar3.py, workflow estudio-filtro.yml).

- Las de «Fuera» ya estaban medidas: todas empeoran el Brier fuera de muestra 2024–26 (de −0,0001 la TGA a −0,012 EFFR − IORB).
- Banca, XEURBI y MOVE no tienen índice original gratis de fuente oficial. Medidas con sustitutos (P-065, 1.267 días):

| Capa | Sustituto | p | Signo estable | Mejora fuera de muestra | Veredicto |
|---|---|---|---|---|---|
| XEURBI | OFR FSI Funding, nivel | 0,003 | no (+0,93 / −0,15) | +0,0011 | dudosa |
| XEURBI | OFR FSI Funding, cambio 5 días | 0,23 | no | −0,0003 | fuera |
| Banca | depósitos bancarios, cambio 4 semanas | 0,03 | sí | −0,0020 | fuera |
| Banca | ventanilla de descuento | 0,10 | sí | −0,0009 | fuera |
| Banca | índice de bancos del Nasdaq frente al S&P 500 | 0,78 | no | −0,0000 | fuera |
| Banca | préstamos tomados por los bancos | 0,78 | no | −0,0017 | fuera |
| MOVE | volatilidad realizada del 10 años | 0,72 | no | −0,0067 | fuera |
| MOVE | OFR FSI Volatility | 0,99 | no | −0,0028 | fuera |

- Con la regla del informe (R1) aportan y mejoran fuera de muestra el nivel del OFR FSI Funding y los depósitos bancarios, pero la estabilidad no se puede medir (sin días tensos antes de 2024).
- Probabilidades en conjunto (Brier fuera de muestra, menor es mejor). P-065, 682 días de 2024–26: frecuencia 0,1597; persistencia 0,1522; persistencia + regla mecánica 0,1336; persistencia + las cinco que se quedan 0,1284 (p 0,054 frente a la regla mecánica); con todas las demás añadidas 0,2635. Regla del informe, 453 días de 2025–26: 0,1411; 0,1185; 0,1029; 0,0987 (p 0,064); 0,3318.
- Desvío anotado: en el conjunto se dejó fuera dealers_repo_cambio_4s porque solo tiene 504 días y reducía la muestra a 173.
- Lectura: las cinco que se quedan mejoran un poco las probabilidades (sin llegar al 5 %); meter todo lo demás las empeora mucho. Siguen sin medir el MOVE y el XEURBI originales.
