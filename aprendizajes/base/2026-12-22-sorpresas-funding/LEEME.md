# Ver venir más días tensos de financiación (22-dic-2026)
Orden: `base.py` → `senal.py` → `nivel.py` → `comprobar_nivel.py`, `extra.py`, `capas_f.py`.

**1. Corrección de la comparación anterior.** El informe se aproximaba solo con cupones (27 de 42 avisos, 16 sorpresas). Rehecho con su regla real, letras incluidas (coincide 30 de 32 días con lo emitido): 64 avisos, 29 aciertos, 35 falsas alarmas y 14 sorpresas. De los avisos con cupones ≥ 20.000 M$, 22 de 29 fueron tensos; del resto (letras o ventana), 7 de 35. En 2025, 10 de 24 y 9 de 30.

**2. Las 14 sorpresas:** 8 son la cola de un día grande anterior; 2, la víspera hábil de impuestos; 1, un fin de mes que no se marcó por no haber presión confirmada; 3, subidas de 2 pb sin causa visible.

**3. Reglas fijas (arrastre, víspera, fin de mes sin condición):** ninguna acierta la mitad de los días que añade. Descartadas.

**4. Nivel previsto** (último SOFR − IORB + cupones + letras + calendario, 250 sesiones):

| | Avisos | Aciertos | Falsas | Sorpresas | Errores |
|---|---|---|---|---|---|
| Último año · informe | 64 | 29 | 35 | 14 | 49 |
| domingo ≥ 50 % | 41 | 25 | 16 | 18 | 34 |
| domingo ≥ 30 % | 79 | 31 | 48 | 12 | 60 |
| mañana ≥ 30 % | 68 | 36 | 32 | 7 | 39 |
| 2025 · informe | 54 | 19 | 35 | 23 | 58 |
| domingo ≥ 50 % | 39 | 28 | 11 | 14 | 25 |
| domingo ≥ 30 % | 49 | 32 | 17 | 10 | 27 |
| mañana ≥ 30 % | 45 | 31 | 14 | 11 | 25 |

- Brier del domingo frente a la tabla 11/24/57: último año 0,110 frente a 0,120 (intervalo 90 % de la mejora, −0,012 a 0,031: no concluyente); 2025, 0,093 frente a 0,142.
- **Veredicto del preregistro:** el domingo NO aprueba (en el último año con ≥ 50 % coge menos días, y con ≥ 30 % comete más errores). La mañana con ≥ 30 % sí cumple en los dos periodos, pero el criterio se escribió para el domingo: es una lectura aparte.
- 2019, que no se había mirado (IOER en vez de IORB, 125 de 290 días tensos): Brier 0,203 (domingo) y 0,154 (mañana) frente a 0,297 de la frecuencia. El informe habría cogido 25 y el nivel del domingo (≥ 50 %) 101, con 57 falsas alarmas.
- Coeficientes fijados en dic-2025 y sin reajustar: 23 de 36 el domingo (≥ 50 %) y 35 de 69 por la mañana (≥ 30 %). Con ventana de 125 sesiones la mañana empeora (31 de 71).
- Primer día de cada racha, último año (26): informe 21, domingo ≥ 30 % 20, mañana 22. La mejora viene sobre todo de la continuación.
- El 14-abr, el 12-jun, el 21-ago, el 23-oct, el 2-nov y el 25-nov siguen sin verse ni por la mañana. El 2-nov y el 25-nov eran colas que el modelo daba por acabadas.

**5. Otras capas (12 cruces, corte p < 0,05/12):** con el MOVE del viernes sobre su mediana de un año, el HY se abre ≥ 10 pb en un día el 10 % de los días frente al 4 % (último año 11 de 124 y 3 de 140) y el 2 años sube ≥ 8 pb el 13 % frente al 7,5 % (14 de 119 y 5 de 136). Empleo e IPC: 2 años 23 % frente al 8 %, pero en el último año 2 de 26. El salto del MOVE no lo anuncia nada de lo probado. El crédito +15 pb semanal no aprueba para el propio crédito; como empuje del funding queda como pista (último año, real 29 % y previsto 36 %: el nivel ya lo recoge; 2025, 24 % y 15 %).

**Límites:** 2024–2026 ya estaban vistos para otras preguntas; las reglas se escribieron tras mirar las sorpresas; no se descuentan los buybacks; los coeficientes son de un régimen con el SRF sin tope. La prueba limpia es `registro/sombra/nivel.csv` desde el 22-dic-2026.
**Código en el sistema:** rama `nivel-previsto-funding` (sin fusionar).
