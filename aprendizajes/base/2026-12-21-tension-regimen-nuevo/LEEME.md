# Tensión redefinida para el régimen nuevo (21-dic-2026)
Preregistro en PREREGISTRO.md; regimen.py; resultados.json; casos_regimen_nuevo.csv. Salida: cesta v2.1 en D+1..D+3 («_lat» = 2 de 3 días del lado, contando laterales). Control: mismo periodo, mismo calendario y bolsa.

## Hallazgo: el signo de la transmisión se dio la vuelta en dic-2025
| | 2019–nov-2025 | dic-2025–dic-2026 |
|---|---|---|
| SOFR ≥ IORB, día on fuerte | 36 % vs 23 % (+13, p 0,045) | 14 % vs 25 % (−11) |
| SOFR ≥ IORB, lado off con laterales | 16 % vs 24 % | **45 % vs 13 % (+33, p < 0,001, n 22)** |
| SOFR ≥ IORB, día off fuerte | 18 % vs 19 % | **23 % vs 7 % (+16, p 0,012)** |
| SRF ≥ 1.000 M, día on | **56 % vs 25 % (p 0,005, n 16)** | 29 % vs 28 % (n 7) |
| Cola SOFR p99 ≥ +10 pb, día on | 41 % vs 24 % (p 0,031) | 6 % vs 24 % (p 0,09) |
| TGCR ≥ IORB | on 36 vs 25 | off 0 vs 15 (p 0,09) |
- Antes de dic-2025 la tensión (y sobre todo el uso del SRF) acababa en risk-on: la Fed ponía el suelo. Desde dic-2025, con el SRF sin tope y compras de reservas, que el SOFR siga por encima del IORB significa que la tensión es real pese a la red, y la cesta se inclina a off en los 3 días siguientes (10 de 22 casos; probabilidad encogida 30 % frente a 13 %). Pasa el umbral corregido por pruebas múltiples (p < 0,0125).
- Cantidad 6/11 y balance 4/11 con lado off: los dos por encima de lo normal.
- AUDJPY: 59 % frente a 66 % (no aprueba): en los cruces de riesgo va en el mismo sentido, sin fuerza.
- Límites: un solo año, 22 casos, régimen elegido por la fecha del cambio de la Fed (no por los datos). Exploratorio: a la sombra desde el 3-ene como «riesgo off» en el régimen actual.

## Anexo 2: ¿balance de la Fed o emisión/tipos? (anexo2.py, anexo2.json)
- Controlando por tipos (mismo calendario, bolsa y 10 años subiendo el día o en 5 sesiones): lado off 45 % frente a 19 % (+26, p 0,005 y 0,004). No es solo emisión o subida de tipos.
- Reservas: con reservas bajas 50 % frente a 23 % (n 16); altas 33 % frente a 14 % (n 6); bajando o subiendo en 4 semanas, 40 % y 50 %. Pasa en todos los niveles: lo que cuenta es el régimen de la red (SRF sin tope), no cuántas reservas hay ese día. Descriptivo, n pequeño.

## Anexo 3: escala de riesgo de los cruces (cruces_escala.py, cruces_escala.json)
- Escala (beta semanal frente al S&P, 2019–nov-2025), de más a menos riesgo: AUDUSD 0,34 · AUDJPY 0,31 · NZDUSD 0,30 · NZDJPY 0,27 · AUDCHF 0,24 · GBPUSD 0,23 · EURAUD −0,21 · GBPJPY 0,20 · USDCAD −0,18 · CADJPY 0,15 · EURUSD 0,14 · GBPAUD −0,11 · EURJPY 0,10 · EURGBP −0,09 · GBPCAD 0,05 · AUDNZD 0,04 · USDJPY −0,03 · EURCHF 0,03.
- Grupo flojo (EURJPY, EURGBP, GBPCAD, AUDNZD, USDJPY, EURCHF), tras SOFR ≥ IORB, cierre D → D+3 en sentido off: régimen nuevo 41 % frente a 43 % (p 1); 2019–25, 46 % frente a 49 %. Los flojos no se inclinan: son neutrales de verdad.
- GBPAUD en el régimen nuevo: en sentido off solo el 27 % (frente al 43 %), AUDNZD 32 % (frente al 51 %). n 22, descriptivo.
- Lo que sí se mueve a off en el régimen nuevo (descriptivo, n 22): los cruces con yen: NZDJPY 68 % frente a 38 %, EURJPY 68 % frente a 39 %, CADJPY 64 % frente a 39 %, GBPJPY 59 % frente a 39 %. AUDJPY no (41 % frente a 37 %). En 2019–25, nada.

## Anexo 4: placebo de fechas y balance de los dealers (anexo4.py, anexo4.json)
- Placebo: en 29 ventanas de 12 meses anteriores a 2025 (sin solaparse con el periodo nuevo) la diferencia del lado off va de −31 a +6 (mediana −7). Ninguna llega a +32. Las ventanas que entran en 2026 suben poco a poco (may-2025 +6, sep-2025 +20, dic-2025 +32): el giro está en los datos de 2026, no en la fecha elegida.
- Dealers (NY Fed semanal, con 8 días de retraso): ni la financiación en repo ni los fails separan las tensiones que se transmiten (régimen nuevo: fails altos 47 %, bajos 40 %; 2019–25 on: 33 % frente a 38 %). Swap spreads: sin serie oficial gratuita. SLR: interruptor de régimen en el protocolo.
