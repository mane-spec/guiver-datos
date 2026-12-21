# Riesgo de transmisión según el contexto y risk-on tras la tensión (21-dic-2026, consejo 37)
Preregistro en PREREGISTRO.md; riesgo.py; resultados.json; casos.csv (99 primeros días de tensión real, con las clases de la cesta de D a D+3).
Salida: etiqueta v2.1 de la cesta (forex + renta variable), algún día on / off en D+1..D+3 (operable). Control: días sin tensión real con el mismo calendario y el mismo régimen de bolsa. Probabilidad encogida hacia lo normal (prior de fuerza 20).

| Contexto | n | Risk-off D+1..D+3 (normal) | Risk-on D+1..D+3 (normal) |
|---|---|---|---|
| Toda tensión real | 99 | 18 % (19 %) | **35 % (24 %), +12, p 0,008, +14 / +8 → APRUEBA** |
| Causa «cantidad» (sin venta de bonos) | 79 | 18 % (19 %) | **38 % (24 %), +14, p 0,003, +19 / +7 → APRUEBA** |
| Causa «balance» (10 años +3 pb) | 20 | 20 % (19 %) | 25 % (23 %) |
| Bolsa bajo media 200 | 18 | 33 % (16 %), +18, p 0,052 (no aprueba) | 33 % (26 %) |
| Bolsa sobre media 200 | 81 | 15 % (19 %) | 36 % (23 %), +12, p 0,011 |
| Régimen desde dic-2025 (descriptivo) | 24 | 17 % (19 %) | 21 % (24 %) |

- Probabilidades encogidas: on tras tensión de cantidad 35 % (IC 90 % 27–43) frente a 24 %; off con bolsa bajista 24 % frente a 16 %.
- Ventana D..D+2: on +6 (p 0,16): el rebote llega después, de D+1 a D+3, cuando la tensión de cantidad se va sola.
- Lectura: la tensión de cantidad (impuestos, cupones, fin de mes, sin venta de bonos) tiende a acabar en risk-on de la cesta. La de balance no. Con la bolsa bajista sube el riesgo de off (y de on): más movimiento, sin aprobar.
- Ojo: en el régimen actual (SRF sin tope y compras de reservas desde dic-2025) el rebote no aparece (21 % frente a 24 %, n 24). Puede ser que la Fed ya quite la tensión antes de que haya nada que rebotar. Se vigila en vivo desde el 3-ene.
- 2026 caso a caso (casos.csv): de 24 primeros días, on en D+1..D+3 en 5 y off en 4. El «87 % de rebote» no aparece en la cesta; venía de días que no eran tensión real.

## Anexo: medido en los cruces que opera Mario (cruces.py, cruces.json; cierre D → D+3, H.10)
- Toda tensión real (99): AUDJPY sube 60 % frente a 55 % (p 0,37); NZDJPY 55 frente a 54; GBPAUD 44 frente a 50; AUDNZD 54 frente a 50. Tensión de cantidad: AUDJPY 58 frente a 55. Nada aprueba: el rebote de la cesta no llega con fuerza a los cruces de riesgo.
- Descriptivo (sin prueba): el movimiento de los cruces de riesgo frente a los flojos baja tras la tensión (cociente 1,18 frente a 1,48 normal; balance 0,90; desde dic-2025, 0,87). Tras una tensión los flojos se mueven más de lo normal en proporción: no son el refugio que se espera.
