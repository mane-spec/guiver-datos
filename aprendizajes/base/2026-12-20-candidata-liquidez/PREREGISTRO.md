# Prerregistro: versión candidata medida contra la liquidez (20-dic-2026)

Escrito antes de calcular. Orden de la skill: sistema entendido (revision-completa-sistema-v69.md), casos leídos uno por uno (casos-uno-por-uno-v69.md), y ahora la estadística.

## Qué se mide
El on/off de Mario es el estado de la financiación. Resultado del día, con las reglas de su informe:
- L1 «presión o más»: SOFR ≥ IORB y TGCR ≥ IORB, o tenso P-065, o tensión fuerte.
- L2 «tenso o más»: P-065 (SOFR−IORB ≥ +5 pb o sube ≥ 2 pb) o tensión fuerte (≥ +10 pb o SRF ≥ 1.000 M).
Datos: funding_dias de historial.json (2-nov a 10-dic; 27 días con dato). Aparte se mantiene la cesta de activos (22 días puntuados) solo para comprobar que la candidata no empeora el informe actual.

## Paso 0
Reproducir con motor.py de main (función calcular) las probabilidades emitidas de las 7 semanas a partir de factores_dias. Si no cuadran, se para y se dice.

## Variantes (fijadas ahora, sin ajustar nada a los datos)
- V0 actual: off − on emitido.
- V1 solo liquidez: puntos off de funding de fondo + catalizadores de caja del día (absorción neta, fin de mes, trimestre, impuestos), sin macro, crédito ni tipos.
- V2 = V1, pero el funding de fondo solo cuenta si el último dato conocido el domingo (jueves) tenía presión por la regla del informe.
- V3 solo persistencia (estado del jueves anterior).
- V4 solo catalizador de caja del día.
Medida: AUC (probabilidad de que un día off de liquidez tenga más puntuación que uno on), con intervalo por bootstrap de días, y tabla de aciertos con el corte natural de cada variante. Sin ajuste de probabilidades en esta muestra (27 días no dan para calibrar).

## Para el informe de mercado (cesta), variantes del motor
- M1: fuerza de los puntos 0,1 en vez de 0,2.
- M2: modo tensión solo con segunda capa fuera del funding (SRF material no vale).
- M3: M1 + M2.
Medida: Brier de 3 clases frente al emitido y a la base usada, en los 22 días puntuados.

## Criterio
Con 27 y 22 días nada «aprueba»: es lectura ordenada. Se dirá qué variante ordena mejor y con qué incertidumbre. Ningún cambio en main.
