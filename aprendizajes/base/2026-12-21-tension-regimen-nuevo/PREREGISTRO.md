# Tensión redefinida para el régimen desde dic-2025 y risk-on/off (preregistro, 21-dic-2026)
Mario: «sí» a redefinir la tensión para el régimen nuevo (SRF sin tope desde 11-dic-2025, compras de reservas desde 12-dic-2025). Motivo: con SOFR ≥ IORB, el aviso de risk-on no dio ventaja en dic-2025–dic-2026 (6 % frente a 7 %) y sí en 2025. Escrito antes de ver resultados.
Definiciones (primer día en que se cumple tras un día sin cumplirse; sin FOMC):
- T0 (la de antes): SOFR ≥ IORB.
- T1 SRF usado: repo de la Fed aceptado ≥ 1.000 M en el día (se conoce el mismo día).
- T2 cola del SOFR: p99 del SOFR − IORB ≥ +10 pb (se conoce en D+1).
- T3 TGCR ≥ IORB (medida de Logan; se conoce en D+1).
Causa: «cantidad» / «balance» (10 años +3 pb en D), como en 2026-12-21-riesgo-transmision.
Salida: etiqueta v2.1 de la cesta, algún día on / off en D+1..D+3; también on/off contando laterales (on+lateral alcista / off+lateral bajista), porque Mario cuenta los laterales como su lado. Y AUDJPY de cierre D a D+3 (H.10).
Control: días sin la condición, mismo calendario y misma bolsa (sobre/bajo media 200), mismo periodo.
Periodos: A) régimen nuevo dic-2025 → dic-2026 (el que importa; exploratorio por tamaño); B) ene-2019 → nov-2025 como referencia.
Criterio de pista en A: |dif| ≥ 10 puntos y p < 0,05 (permutación 10.000), y mismo signo en B no exigido (régimen distinto). Con 4 definiciones × 2 lados, cualquier p > 0,0125 se marca como «no concluyente». Probabilidades encogidas hacia lo normal (prior fuerza 20). Caso a caso de A en casos_regimen_nuevo.csv.

## Anexo 2 (21-dic, 18:05, antes de ver): ¿balance de la Fed o emisión/tipos?
Mario: «sí» a comprobarlo. Solo T0 en el periodo A (22 casos), salida lado off con laterales en D+1..D+3.
1) Reservas (WRESBAL semanal, último dato ≤ D): casos con reservas bajo/sobre la mediana del periodo A, y con reservas bajando/subiendo en 4 semanas. Descriptivo (n pequeño).
2) Control por tipos: repetir la comparación emparejando además por el 10 años (sube ≥ 3 pb en D sí/no) y, aparte, por el 10 años en 5 sesiones (sube ≥ 10 pb sí/no). Si el lado off sigue ≥ 10 puntos por encima con p < 0,05, no es solo tipos/emisión.

## Anexo 3 (21-dic, 18:50, antes de ver): escala de riesgo de los cruces
Mario: «¿los cruces flojos se mueven, aunque sea ligeramente, a favor del riesgo?». Escala: beta semanal (viernes a viernes, 2019–2025) de cada cruce H.10 frente al S&P; de más a menos riesgo. Tras T0 (SOFR ≥ IORB), cierre D → D+3: % de veces que cada cruce se mueve en el sentido off (signo contrario a su beta) y mediana del movimiento en «unidades de riesgo» (retorno × signo de la beta), frente a días sin tensión del mismo calendario y bolsa. Periodos A (dic-2025→) y B (2019–nov-2025). Descriptivo por cruce; prueba solo para el grupo flojo (beta en el tercio bajo) agregado.

## Anexo 4 (21-dic, 19:10, antes de ver): placebo de fechas y balance de los dealers
Consejo 39: la fecha de corte se eligió tras ver los datos; Mario: «vamos a ello».
1) Placebo de ventanas: misma comparación (T0, lado off con laterales en D+1..D+3, control mismo calendario y bolsa) en cada ventana de 12 meses que empieza el día 1 de cada mes, de ene-2019 a dic-2025. ¿Cuántas ventanas anteriores a dic-2025 dan una diferencia ≥ la de dic-2025? Si ≥ 10 % de ellas, el giro no es especial.
2) Balance de los dealers (NY Fed, semanal, se usa el último dato publicado: fecha + 8 días ≤ D): financiación en repo de los dealers (PDSORA-UTSETTOT) y fails (PDFTD+PDFTR), cada uno sobre/bajo su mediana de 52 semanas. Casos T0 de A (lado off) y de B (día on), por grupo. Descriptivo. Swap spreads: sin serie gratuita oficial, no se mide. SLR: interruptor de régimen, no dato.
