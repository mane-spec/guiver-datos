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
