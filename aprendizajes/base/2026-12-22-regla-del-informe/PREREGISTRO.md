# H1 medida con la regla del propio informe (preregistro, 22-dic-2026, antes de ver)
Motivo (paso 2 de revisar-sistema-mario, caso a caso del 26-oct al 10-dic): H1 del protocolo de la sombra usa «SOFR ≥ IORB» a secas. El sistema de Mario no define así la tensión:
- Parte 1, §9 (presión de funding): SOFR ≥ IORB **y** (TGCR o BGCR ≥ IORB **o** SRF material).
- P-065 (motor, parche): tenso = SOFR − IORB ≥ +5 pb o subida ≥ +2 pb en el día.
En el régimen nuevo el SOFR vive pegado al IORB (0 a +2 pb), así que «SOFR ≥ IORB» marca días que el informe llama calma. Mario (22-dic): una tensión se cancela según el SRF, el SOFR y el ON RRP.
Definiciones (primer día en que se cumple tras un día sin cumplirse; sin FOMC; como regimen.py):
- R1 presión del informe: SOFR ≥ IORB y (TGCR ≥ IORB o SRF ≥ 1.000 M).
- R2 tenso P-065: SOFR − IORB ≥ +5 pb, o subida ≥ +2 pb frente a la sesión anterior.
- Corte de Mario (cancelación), dentro de R1: SRF ≥ 1.000 M en D (la red absorbe) frente a SRF < 1.000 M.
Salida, control, periodos y prueba: idénticos a 2026-12-21-tension-regimen-nuevo (cesta v2.1 en D+1..D+3, on_lat y off_lat; control mismo calendario y bolsa; A dic-2025→dic-2026, B 2019–nov-2025; permutación 10.000; encogida con prior 20).
Criterio: con 2 definiciones × 2 lados (+ el corte, descriptivo), «aprueba» solo con |dif| ≥ 10 y p < 0,0125. Se dirá n en cada cifra. Si R1 o R2 no repiten el +33 de T0, H1 del protocolo se reescribe con la regla del informe antes del 3-ene (necesita el sí de Mario).
