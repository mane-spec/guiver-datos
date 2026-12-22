# Ver venir más días tensos de financiación (22-dic-2026)
Escrito después de revisar las 14 sorpresas del último año y de oír al consejo (5 asesores), y antes de calcular D y F.
**Aviso:** 2024, 2025 y 2026 ya se han mirado para A, B, C y E. Lo de aquí es exploratorio con reglas fijadas; la prueba limpia es el registro en vivo de 2027.

## Qué se compara
Día tenso = definición única del motor. Todo con lo conocido el domingo (SOFR hasta el jueves; calendario, subastas e importes de la semana).
- **Informe:** su marca reconstruida (letras incluidas) y su probabilidad con la tabla 11/24/57.
- **D, nivel previsto:** la previsión de SOFR − IORB del día se construye sesión a sesión desde el último conocido: nivel(t) = m + r·(nivel(t−1) − m) + a·cupones + b·letras + c·fin de mes + d·salida de fin de mes (primer día) + e·impuestos. Neto en 10.000 M$, m = mediana de 20 sesiones. Mínimos cuadrados con las 250 sesiones conocidas. Sin otras variables. La probabilidad de tenso sale de simular con los residuos del mismo periodo (2.000 caminos). Aviso si ≥ 50 % y, al lado, ≥ 30 %.
- **D2:** la marca del informe más D: aviso si marca o D ≥ 50 %.
- **Grado:** marca del informe separada en cupones ≥ 20.000 M$ o no, y último nivel ≥ 0 o no. Descriptivo.
- **E, aviso de la mañana:** D recalculado con el SOFR del día anterior. Se puntúa aparte.
## Nota
Aciertos, falsas alarmas, sorpresas, errores totales (una falsa alarma cuenta igual que una sorpresa), Brier y AUC. Referencias: no avisar nunca, frecuencia y último nivel conocido. Periodos: dic-2025 a dic-2026, 2025 hasta el 10-dic, y 2024. Bootstrap por semanas.
**Aprueba** si en los dos periodos con tensión (2025 y último año) mejora el Brier de la tabla del informe y coge más días tensos sin aumentar los errores totales.
## F, las otras capas
Día de estrés: crédito, HY ≥ +10 pb en el día; MOVE, ≥ +5 % en el día; expectativas, 2 años ≥ +8 pb en el día. Conocido el domingo: día de empleo, IPC, FOMC o el siguiente a este; MOVE del viernes sobre su mediana de 250 sesiones; HY +15 pb en la semana anterior. Una tabla por capa: frecuencia con y sin cada condición, y en las dos mitades. 12 cruces en total: se exige el mismo signo en las dos mitades y p < 0,05/12.
