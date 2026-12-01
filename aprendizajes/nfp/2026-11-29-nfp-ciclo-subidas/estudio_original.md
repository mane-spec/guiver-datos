# NFP más baja que la anterior en ciclos de subidas: el día del dato y la semana previa

- **Fecha del estudio:** 29-nov-2026 (chat del proyecto «REPORTES POR PARTES»).
- **Pregunta del usuario:** cuando la NFP sale más baja que la anterior, ¿se evita el risk-off porque bajan las expectativas de subidas de tipos? Y después: ¿qué pasa en los días previos y en la semana en conjunto?
- **Estado:** solo análisis. El método v6.9 está congelado hasta la revisión del ~20-dic-2026, así que esto **no puntúa en el motor**. Sirve como precedente y como idea para esa revisión.

## Conclusión corta
1. **La hipótesis no se confirma.** En ciclos de subidas, una NFP más baja que la anterior ha tendido a ser risk-off: S&P 500 −0,34 % de media el día y caída de 0,5 % o más en el 35 % de los casos. Con una NFP igual o más alta: +0,37 % y 16 %.
2. **El primer eslabón casi nunca se activa.** La rentabilidad del 2Y solo bajó el día del dato en el 46 % de los casos, con una media de −0,6 pb. Cuando sí cayó 5 pb o más (5 casos), solo el 6-ene-2023 fue risk-on (+2,3 %). Los otros cuatro cayeron: 2-sep-2022, 10-mar-2023 (coincide con SVB), 7-jul-2023 y 4-ago-2023.
3. **Lectura:** con la Fed subiendo, el mercado lee una NFP floja más como miedo al crecimiento que como alivio de tipos. Lo de «las malas noticias son buenas» existe, pero son los días memorables, no lo normal.
4. **Semana previa:** algo más floja de lo normal en ciclos de subidas. Las 4 sesiones previas dan −0,13 % (en pausa +0,48 %, en bajadas +0,18 %). **La víspera es el día más débil:** −0,26 % de media y caída de 0,5 % o más en el 31 % de los casos.
5. **La semana previa no anticipa el dato.** Antes de una NFP floja el S&P hizo −0,15 %; antes de una fuerte, −0,09 %. El 2Y incluso subió antes de las flojas (+2,1 pb) y bajó antes de las fuertes (−2,5 pb).
6. **Algo de reversión:**
   - Si el 2Y subió en la semana previa, tiende a bajar el día del dato (correlación −0,37).
   - Si la bolsa subió un 1 % o más antes, la semana siguiente hizo −0,67 %. Si cayó un 1 % o más antes, la siguiente hizo +0,51 %. Son 17 casos de cada tipo: tomarlo como pista.
7. **Semana completa (previa + día del dato) en ciclos de subidas:** −0,49 % con NFP floja y +0,28 % con NFP fuerte. Lo decide el viernes, no los días previos.

## Tablas (ciclos de subidas)

| Día de la NFP | NFP < anterior (n=37) | NFP ≥ anterior (n=25) |
|---|---|---|
| S&P 500, media | −0,34 % | +0,37 % |
| Caída de 0,5 % o más | 35 % | 16 % |
| Δ 2Y, media | −0,6 pb | +5,2 pb |
| El 2Y baja | 46 % | 20 % |
| Nasdaq 100, media | −0,51 % | +0,43 % |

| Semana previa (n=62) | Media del S&P 500 |
|---|---|
| 4 sesiones antes | −0,13 % |
| Día −4 / −3 / −2 | +0,01 % / +0,08 % / +0,04 % |
| Víspera (día −1) | −0,26 % (31 % con caída de 0,5 % o más) |

**Casos de 2026 con primera lectura (Investing):**

| Fecha | NFP frente a la anterior | S&P 500 | Nota |
|---|---|---|---|
| 6-mar | −92k / 126k | −1,3 % | |
| 5-jun | 172k / 179k | −2,6 % | |
| 2-jul | 57k / 129k | 0,0 % | Nasdaq −1,6 % |
| 7-ago | −23k / 20k | +0,6 % | |
| 2-oct | 29k / 133k | +0,7 % | |

## Método
- **Muestra:** 111 publicaciones de NFP de 2016 a 2026. Se excluye el covid (mar-2020 a jun-2021).
- **Fechas:** las fechas de publicación son las fechas de vintage de PAYEMS en ALFRED.
- **NFP:** FRED PAYEMS, variación mensual con los datos **revisados actuales**, no la primera lectura. «Más baja» significa más baja que la del mes anterior. No se compara con el consenso, porque no hay un histórico accesible: Investing solo da 10 meses.
- **Mercado:** FRED SP500 (empieza el 28-nov-2016; antes se usa NASDAQ100), NASDAQ100 y DGS2. Día del dato: cierre de la víspera contra el cierre del día. Semana previa: cierre 5 sesiones antes contra la víspera. Semana posterior: cierre del día contra 5 sesiones después.
- **Régimen** (DFEDTARU, media mensual): «subidas» si el tipo subió en los 3 meses previos o sube en los 3 siguientes. Desde agosto de 2026 se considera subidas (subidas en sep y oct, y FedWatch hawkish). «Bajadas» si es al revés; si no, «pausa».

## Límites
- Sin la sorpresa frente al consenso, que es lo que mueve el precio de verdad.
- Los datos revisados pueden cambiar la clasificación. Ejemplo: el 4-feb-2022 la primera lectura fue fuerte y la revisada sale floja.
- No se miran salarios ni la tasa de paro, que a menudo mueven más el 2Y.
- Muestras pequeñas.
- La semana de la NFP coincide con fin e inicio de mes, ISM, JOLTS y ADP, así que no se aísla el efecto de la NFP.

## Cómo reutilizarlo
- **Cuándo:** semanas OBJ con NFP y la Fed en modo subidas (FedWatch hawkish).
- **Qué apoya:** tratar una NFP floja como riesgo de caídas, no como apoyo, y la víspera como día algo flojo.
- **Dónde aplicarlo:** si se usa, solo en `riesgo_activos` (por activo), nunca en el motor principal, hasta que la revisión lo apruebe.
- **Primer caso de uso:** semana OBJ 30-nov–4-dic-2026. Jueves 3-dic = víspera (33 % off, confianza baja); viernes 4-dic = NFP (40 % off).

**Pendiente para mejorarlo:** repetir el estudio con la sorpresa frente al consenso y con la primera lectura (exportación del histórico de Investing, o vintages de ALFRED), y añadir salarios y tasa de paro.

## Archivos
- `1_dia.py`, `2_regimen.py`, `3_semana.py`: los cálculos. Se ejecutan desde esta carpeta con `python3`; usan pandas.
- `datos/`: las series descargadas de FRED (filas literales en ventanas alrededor de cada fecha) y las tablas resultado (`tabla_nfp_v2.csv`, `tabla_semana.csv`).
