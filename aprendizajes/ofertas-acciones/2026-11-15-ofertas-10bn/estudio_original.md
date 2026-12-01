# Estudio de eventos: ¿las megaofertas de acciones (≥ ~10.000 M USD) presionan a la bolsa de EE. UU. y a la tecnología?
*Fecha del estudio: 15-nov-2026. Horizonte: desde la fijación del precio y el primer día de cotización hasta 3 sesiones después. Datos: cierres diarios de FRED.*

## 1. Veredicto
**No hay pruebas de un factor direccional de aversión al riesgo (risk-off) en el horizonte semanal. Peso recomendado en el motor: 0 puntos.**

- En la ventana principal (t−2..t+3), las 12 ofertas de ≥10.000 M USD dan un exceso medio del Nasdaq-100 de **−0,62 %, con t = −0,62**. La **mediana es +0,19 %**. El índice cayó en el **33 %** de los casos, menos que el 42 % de cualquier semana en 2012-2026. Todo el promedio negativo procede de **SoftBank Corp (dic-2018)**, que coincidió con la subida de tipos de la Fed y el desplome de diciembre de 2018. Sin ese evento, el exceso medio es **+0,29 %**.
- No hay relación con el tamaño. La mayor oferta de la historia, SpaceX (75.000 M USD, jun-2026), coincidió con un Nasdaq-100 a **+2,0 %** (+1,2 % de exceso). SK hynix (26.500 M) dio +1,1 % y Aramco (25.600 M) +2,1 %. Las ofertas *pequeñas* (5.000-8.000 M: Uber, Arm, Medline, Cerebras) salen más negativas que las grandes. Si la absorción de liquidez fuera la causa, debería ocurrir lo contrario, así que ese dato apunta a ruido o a factores macro coincidentes.
- **La única regularidad es el día de debut (día t), y se revierte.** Ese día el Nasdaq-100 cae de media **−0,67 %** (t = −2,30; 9 de 12 negativos, p binomial ≈ 0,04). El efecto es mayor en pequeñas compañías (−1,18 %, t = −2,96) y semiconductores (−1,15 %). En t..t+3 el NDX acumula **+0,13 %**, es decir, la caída se recupera en 3 sesiones. Además es frágil: sin SoftBank Corp y T-Mobile la t baja a −1,46 en el NDX. También pesa el problema de las comparaciones múltiples: se han mirado más de 40 estadísticos. Como mucho es un efecto de *timing* intradía o de un día, no un factor semanal.
- **No hay concentración en tecnología.** Semis, Nasdaq-100, índice amplio y pequeñas compañías tienen excesos casi idénticos en la ventana (−0,59 / −0,62 / −0,60 / −0,77 %). La caída del día t es mayor en pequeñas compañías que en el NDX, lo que encaja con beta de riesgo general y no con un drenaje específico de tecnología.
- **Oro (indicador aproximado):** −0,97 % de media en la ventana (t = −1,47, 60 % negativos, n = 10). No hay compra refugio, más bien una debilidad leve y no significativa. Ojo: el indicador es imperfecto (sección 6).
- **Condición «sector débil antes» (NDX t−5..t−1 < 0):** n = 5, exceso medio −1,43 % pero **mediana +0,48 %**. De nuevo, la media se debe solo a SoftBank Corp. LGES (ene-2022) y SpaceX (jun-2026) llegaron con el NDX cayendo y rebotaron (+3,5 % y +2,0 %). No hay efecto condicional útil.
- **Muestra:** 12 eventos de ≥10.000 M USD (8 en EE. UU. y 4 en el extranjero) más 4 por debajo del umbral y GM 2010 como extensión. Es una muestra **pequeña y ruidosa**: con la volatilidad semanal del NDX (σ ≈ 2,9 % en 6 sesiones), 12 eventos solo detectan efectos medios mayores de ±1,6 % (2σ/√n). Por tanto, **no se puede descartar un efecto pequeño (< 1 %)**, pero los datos no lo respaldan y, si existe, no merece peso direccional.

**Recomendación para el motor:**

- **0 puntos direccionales** por «megaoferta en la semana».
- Si se quiere conservar algo, que sea una **nota cualitativa no puntuable**: «posible presión de un día alrededor del debut, sobre todo en pequeñas compañías y semis; históricamente se revierte en ≤3 sesiones».
- Como mucho, un ajuste táctico de **≤0,25 puntos** limitado al día t. No supera la barra de 0,5 puntos que se exige a los factores direccionales.
- Si en el futuro coincidieran varias megaofertas en la misma semana (por ejemplo, OpenAI y Anthropic juntas), conviene tratarlo como **riesgo de oferta o colateral dentro del bloque de liquidez**: drenaje de cash, márgenes y financiación de suscripciones. Eso no está respaldado por este estudio, que solo analiza ofertas aisladas.

## 2. Muestra de eventos
t = primer día de cotización en EE. UU. Para los listados fuera de EE. UU. (Tokio, Riad y Seúl), t es la sesión de EE. UU. del mismo día de calendario, que ocurre *después* del debut local.

| # | Evento | Tipo | Precio fijado | t (1.ª sesión) | Tamaño (M USD) | Grupo | Fuente / verificación |
|---|---|---|---|---|---|---|---|
| 1 | Facebook | IPO Nasdaq | 17-may-2012 | 18-may-2012 | ~16.000 | ≥10 bn EE. UU. | Fechas y tamaño de conocimiento general (no re-verificados en esta sesión) |
| 2 | AIG (venta del Tesoro) | Secundaria | 10-sep-2012 | 11-sep-2012 | 20.700 (incluido greenshoe) | ≥10 bn EE. UU. | Nota del Tesoro de EE. UU. tg1704 (11-sep-2012); Cleary Gottlieb |
| 3 | Alibaba | IPO NYSE | 18-sep-2014 | 19-sep-2014 | ~21.800 (25.000 con greenshoe) | ≥10 bn EE. UU. | Conocimiento general |
| 4 | Japan Post (3 entidades) | IPO Tokio | — | 04-nov-2015 | ~12.000 | ≥10 bn extranjero | Conocimiento general |
| 5 | SoftBank Corp | IPO Tokio | — | 19-dic-2018 | ~23.500 | ≥10 bn extranjero | Conocimiento general. **Coincide con la FOMC del 19-dic-2018** |
| 6 | Saudi Aramco | IPO Tadawul | 05-dic-2019 | 11-dic-2019 | ~25.600 | ≥10 bn extranjero | Conocimiento general |
| 7 | PNC vende BlackRock | Secundaria | 12-may-2020 | 13-may-2020 | ~13.300 (31,6 M acciones; precio ≈420 USD estimado) | ≥10 bn EE. UU. | 8-K de PNC en la SEC (pricing 12-may, greenshoe 13-may, cierre 15-may) |
| 8 | SoftBank vende T-Mobile | Secundaria | 23-jun-2020 | 24-jun-2020 | 14.770 (143,4 M acciones × 103 USD) | ≥10 bn EE. UU. | Business Wire / T-Mobile, 23-jun-2020 |
| 9 | Rivian | IPO Nasdaq | 09-nov-2021 | 10-nov-2021 | ~11.900 | ≥10 bn EE. UU. | Conocimiento general. **Mismo día que el IPC del 10-nov-2021 (6,2 %)** |
| 10 | LG Energy Solution | IPO Seúl | — | 27-ene-2022 | ~10.700 | ≥10 bn extranjero | Conocimiento general. **Día siguiente a la FOMC del 26-ene-2022** |
| 11 | SpaceX | IPO Nasdaq | 11-jun-2026 | 12-jun-2026 | 75.000 (135 USD × 555,6 M acciones) | ≥10 bn EE. UU. | chronicle.lu / AFP; IFR; Microventures |
| 12 | SK hynix ADR | Oferta de ADR en EE. UU. | 09-jul-2026 | 10-jul-2026 | 26.500 (149 USD por ADR) | ≥10 bn EE. UU. | Al Jazeera, NST, Fortune (10-jul-2026) |
| 13 | Uber | IPO NYSE | 09-may-2019 | 10-may-2019 | 8.100 | < umbral | Conocimiento general. **Escalada arancelaria con China esa semana** |
| 14 | Arm | IPO Nasdaq | 13-sep-2023 | 14-sep-2023 | ~4.900 | < umbral | Conocimiento general |
| 15 | Medline | IPO Nasdaq | 16-dic-2025 | 17-dic-2025 | 6.260 | < umbral | IPOScoop |
| 16 | Cerebras | IPO Nasdaq | 13-may-2026 | 14-may-2026 | 5.550 | < umbral | Microventures, Dealroom |
| 17 | GM | IPO NYSE | 17-nov-2010 | 18-nov-2010 | ~20.100 | Extensión (2010) | Conocimiento general. Solo NDX y VIX |

**Descartados o no encontrados:**

- **Visa:** excluida por indicación.
- **Haleon:** escisión sin oferta en efectivo; las colocaciones de Pfizer y GSK son menores de 10.000 M.
- **Ventas del Tesoro de GM en 2012-2013:** menores de 10.000 M.
- **Resto de tramos de AIG en 2012** (marzo, mayo, agosto y diciembre): entre 5.000 y 7.600 M.
- **Ant Group:** cancelada en 2020.
- **OpenAI, Anthropic, Databricks y Stripe:** a 15-nov-2026 no consta ninguna IPO cerrada en las fuentes consultadas. Para 2026, la lista de ii.co.uk y Microventures solo recoge SpaceX y SK hynix por encima de 10.000 M.
- **CoreWeave (2025):** unos 1.500 M, muy por debajo del umbral.

## 3. Datos y método
**Lo que sí se obtuvo** (FRED, CSV vía WebFetch, cierres diarios):

| Concepto | Serie FRED | Notas |
|---|---|---|
| Nasdaq-100 | `NASDAQ100` | Todos los eventos |
| S&P 500 | `SP500` | FRED solo publica los últimos 10 años: disponible desde nov-2016 (8 de 12 eventos *core* no tienen dato) |
| Mercado amplio EE. UU. | `NASDAQNQUSB` (Nasdaq US Benchmark) | Sustituye al S&P 500 en toda la muestra. Desde may-2011 |
| Pequeñas compañías | `NASDAQNQUSS` (Nasdaq US Small Cap) | Sustituye a Russell 2000 y RSP |
| Semiconductores | `NASDAQNQUSB10102010` (Nasdaq US Benchmark Semiconductors) | Sustituye a SOX, SMH y SOXX |
| Oro | `NASDAQQGLDI` (Credit Suisse Nasdaq Gold FLOWS103) | Indicador aproximado; ver limitaciones. Sin dato para FB y AIG (2012) |
| VIX | `VIXCLS` | Cambio en puntos |
| Línea base incondicional | NDX semanal 2012-2026 (775 semanas, `fq=Weekly`) |  |

**Lo que no se pudo obtener:**

- **Stooq:** bloqueado (robots).
- **Yahoo Finance:** bloqueado (robots).
- **Terminal:** sin acceso directo a internet (curl denegado).
- **RSP, IWM, GLD, QQQ, SMH y SOXX:** no disponibles, por eso se usan los sustitutos de FRED.
- **`GOLDAMGBD228NLBM`:** la serie LBMA dejó de publicarse en FRED en 2022, así que no hay oro spot diario.
- **S&P 500 antes de nov-2016:** no disponible en FRED.

**Definiciones** (t = primer día de cotización; P = cierre):

- Ventana principal t−2..t+3 = P(t+3)/P(t−3) − 1, es decir, 6 sesiones.
- Prefinanciación t−5..t−1 = P(t−1)/P(t−6) − 1.
- Día t = P(t)/P(t−1) − 1.
- Post t..t+3 = P(t+3)/P(t−1) − 1.
- Calendario de sesiones = días con dato del NDX (los índices Nasdaq de FRED repiten el valor en festivos; esos días se descartan).
- **Línea base por evento:** deriva media de las ~250 sesiones previas, calculada como log(P(t−6)/P(t−6 − ~1 año)) / nº de sesiones estimado (días naturales × 252/365), escalada a 6 o 5 sesiones. Exceso = rentabilidad − línea base. Es una aproximación a la «media de ventanas solapadas de las 250 sesiones previas»: matemáticamente casi equivalente para la media, pero no da la dispersión por evento.
- **Línea base de frecuencia de caídas:** semanas negativas del NDX en 2012-2026 = **41,7 %** (σ semanal 2,61 %; σ escalada a 6 sesiones 2,86 %; media 6 sesiones +0,42 %). Comprobación con el año diario previo a Facebook (250 ventanas de 6 sesiones): 44,8 % negativas, σ 3,4 %.
- **t-stat:** media / (desviación típica de la muestra / √n). También z frente a la σ incondicional.

## 4. Resultados por evento (%; ΔVIX en puntos)
| Evento | t | t-5..t-1 NDX | t-2..t+3 NDX | exceso NDX | día t NDX | t..t+3 NDX | Amplio (NQUSB) | Small caps | Semis | exceso Semis | Oro (QGLDI) | ΔVIX ventana | S&P 500 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Facebook IPO | 2012-05-18 | -4.10 | -1.30 | -1.50 | -1.22 | +1.52 | -1.04 | -1.88 | -4.37 | -4.35 | n/d | +0.36 | n/d |
| AIG follow-on (Tesoro EEUU) | 2012-09-11 | +0.58 | +0.90 | +0.30 | -0.12 | +2.40 | +2.42 | +3.12 | -0.42 | -0.75 | n/d | -1.09 | n/d |
| Alibaba IPO | 2014-09-19 | +0.25 | +0.66 | +0.09 | -0.07 | -0.21 | -0.35 | -2.14 | +0.22 | -0.39 | -1.32 | +0.54 | n/d |
| Japan Post (3 entidades, Tokio) | 2015-11-04 | +1.72 | +0.14 | -0.12 | -0.03 | -1.35 | +0.13 | +2.05 | -0.99 | -0.92 | -4.19 | +1.45 | n/d |
| SoftBank Corp IPO (Tokio) | 2018-12-19 | -3.17 | -10.55 | -10.62 | -2.29 | -9.12 | -9.69 | -10.23 | -9.45 | -9.21 | +1.54 | +14.44 | -9.57 |
| Saudi Aramco (Tadawul) | 2019-12-11 | +1.21 | +2.06 | +1.55 | +0.58 | +2.59 | +1.36 | +1.16 | +4.45 | +3.75 | +0.73 | -1.48 | +1.45 |
| PNC vende BlackRock (secundaria) | 2020-05-13 | +2.04 | +1.21 | +0.82 | -1.23 | +2.41 | +0.76 | +0.57 | +1.42 | +1.04 | -0.85 | +1.32 | +0.82 |
| SoftBank vende T-Mobile (secundaria) | 2020-06-24 | +2.62 | -0.47 | -1.08 | -2.03 | -2.44 | -1.40 | -0.39 | -1.43 | -2.23 | +1.19 | -3.34 | -1.44 |
| Rivian IPO | 2021-11-10 | +1.55 | -1.04 | -1.77 | -1.44 | -0.19 | -0.37 | -1.22 | +1.19 | +0.33 | +0.89 | +0.01 | -0.31 |
| LG Energy Solution (Seúl) | 2022-01-27 | -5.82 | +3.52 | +3.25 | -1.20 | +5.98 | +3.03 | +1.19 | +2.78 | +2.22 | -1.50 | -7.94 | +3.09 |
| SpaceX IPO | 2026-06-12 | -3.16 | +2.02 | +1.21 | +0.64 | +0.76 | +0.49 | +0.86 | +1.97 | +0.37 | -4.15 | -1.43 | +0.45 |
| SK hynix ADR (EEUU) | 2026-07-10 | -0.28 | +1.13 | +0.48 | +0.33 | -0.76 | +0.80 | -0.16 | +4.15 | +3.01 | -2.04 | -0.46 | +0.91 |
| Uber IPO | 2019-05-10 | -1.83 | -1.79 | -2.07 | +0.05 | -1.05 | -1.28 | -2.23 | -4.57 | -4.70 | +0.54 | -2.88 | -1.15 |
| Arm IPO | 2023-09-14 | -0.15 | -1.75 | -2.35 | +0.82 | -1.02 | -1.09 | -1.77 | -2.76 | -4.20 | +0.49 | +0.31 | -0.97 |
| Medline IPO | 2025-12-17 | -2.09 | +1.05 | +0.69 | -1.93 | +1.31 | +0.76 | +0.29 | +2.20 | +1.31 | -0.50 | -1.66 | +0.75 |
| Cerebras IPO | 2026-05-14 | +2.68 | -1.71 | -2.44 | +0.73 | -1.87 | -1.05 | -3.01 | -3.59 | -5.17 | -2.46 | -0.32 | -0.80 |
| GM IPO (2010, fuera de muestra) | 2010-11-18 | -4.01 | -0.70 | -1.16 | +1.66 | +0.79 | n/d | n/d | n/d | n/d | n/d | +0.43 | n/d |

## 5. Resultados agregados
### 5.1 Ventana principal t−2..t+3 (rentabilidad en %)
| Grupo | n | NDX media | NDX mediana | Exceso NDX (t) | % negativos NDX | Amplio exceso (t) | Small exceso (t) | Semis exceso (t) | Oro media (t) | ΔVIX media (pts) |
|---|---|---|---|---|---|---|---|---|---|---|
| ≥10 bn total | 12 | −0,14 | +0,78 | **−0,62 (−0,62)** | 33 % | −0,60 (−0,66) | −0,77 (−0,79) | −0,59 (−0,59) | −0,97 (−1,47), n = 10 | +0,20 |
| ≥10 bn EE. UU. | 8 | +0,39 | +0,78 | −0,18 (−0,46) | 38 % | −0,16 (−0,40) | −0,42 (−0,69) | −0,37 (−0,48) | −1,05 (−1,30), n = 6 | −0,51 |
| ≥10 bn extranjero | 4 | −1,21 | +1,10 | −1,48 (−0,48) | 25 % | −1,46 (−0,53) | −1,45 (−0,50) | −1,04 (−0,36) | −0,85 (−0,67) | +1,62 |
| < umbral (5-8 bn) | 4 | −1,05 | −1,73 | −1,54 (−2,06) | 75 % | −0,99 (−2,01) | −1,89 (−2,38) | −3,19 (−2,11) | −0,48 (−0,69) | −1,14 |
| Todos (17) | 17 | −0,39 | +0,14 | −0,87 (−1,21) | 47 % | −0,69 (−1,03) | −1,05 (−1,40) | −1,24 (−1,42) | −0,83 (−1,65), n = 14 | −0,10 |

**Frente a la línea base:**

- Base incondicional: NDX +0,42 % en 6 sesiones, 41,7 % de ventanas negativas.
- Grupo ≥10 bn: z frente a la σ incondicional = **−0,75**. Hubo 4 de 12 ventanas negativas; P(≥4 | p = 0,417) = 0,81, así que no hay exceso de caídas.
- Sin SoftBank Corp: exceso NDX **+0,29 %** (t = +0,67).
- S&P 500 (solo 8 eventos *core* desde 2016): exceso −0,89 % (t = −0,67), mediana +0,19 %.

### 5.2 Prefinanciación t−5..t−1 (¿venden antes para pagar la suscripción?)
| Grupo | NDX media | NDX mediana | Exceso (t) | % negativos |
|---|---|---|---|---|
| ≥10 bn (12) | −0,55 | +0,42 | −0,94 (−1,20) | 42 % |
| ≥10 bn EE. UU. (8) | −0,06 | +0,42 | −0,54 (−0,64) | 38 % |
| Todos (17) | −0,70 | −0,15 | −1,10 (−1,77) | 53 % |

Hay una ligera debilidad previa en la media, pero la mediana es ≈0 o positiva. La media se debe a LGES (−5,8 %, sell-off de enero de 2022), Facebook (−4,1 %, crisis europea de mayo de 2012), SpaceX (−3,2 %) y SoftBank Corp (−3,2 %). No hay un patrón sistemático de venta para financiar la oferta.

### 5.3 Día t (debut) y reversión t..t+3
| Grupo | NDX día t (t-stat) | % neg. | Amplio día t | Small día t (t) | Semis día t | NDX t..t+3 |
|---|---|---|---|---|---|---|
| ≥10 bn (12) | **−0,67 (−2,30)** | 75 % | −0,65 (−2,26) | −1,18 (−2,96) | −1,15 (−1,89) | **+0,13** |
| ≥10 bn EE. UU. (8) | −0,64 (−1,90) | 75 % | — | — | — | +0,44 |
| Sin SoftBank Corp ni T-Mobile (10) | −0,38 (−1,46) | 70 % | −0,36 (−1,49) | −0,88 (−2,17) | −0,74 (−1,16) | — |
| < umbral (4) | −0,08 | 25 % | — | — | — | −0,66 |

Línea base diaria: NDX +0,03-0,07 % por sesión, σ ≈ 1,2-1,5 %, ≈ 46-48 % de días negativos. Es la única señal con una t superior a 2. Pero:

- se revierte en ≤3 sesiones;
- pierde significación al quitar 2 eventos con shocks macro (FOMC dic-2018 y rebrote de COVID en jun-2020);
- sale de una búsqueda múltiple.

Si es real, se parece más a un **ajuste de cartera puntual** (venta de otros valores, sobre todo pequeñas compañías, para liquidar la asignación) que a una retirada de liquidez del sistema.

### 5.4 Condición: sector débil antes (NDX t−5..t−1 < 0), muestra ≥10 bn
|  | n | Eventos | NDX ventana media / mediana | Exceso NDX media / mediana | Semis exceso media | Oro media | ΔVIX media |
|---|---|---|---|---|---|---|---|
| Débil antes | 5 | FB, SoftBank Corp, LGES, SpaceX, SK hynix | −1,04 / **+1,13** | −1,43 / **+0,48** | −1,59 | −1,54 (n = 4) | +0,99 |
| No débil | 7 | AIG, BABA, Japan Post, Aramco, BLK, TMUS, RIVN | +0,50 / +0,66 | −0,03 / +0,09 | +0,12 | −0,59 | −0,37 |

La media del grupo «débil» se debe solo a SoftBank Corp (−10,6 %). Los otros 4 tienen excesos de −1,5, +3,3, +1,2 y +0,5. No hay un efecto condicional estable; si acaso, ofertas lanzadas tras una caída previa suelen coincidir con rebotes.

## 6. Limitaciones (honestidad metodológica)
1. **n pequeño:** 12 eventos de ≥10.000 M y solo 8 en EE. UU. La potencia es baja: solo se detectan efectos medios mayores de ~1,6 % en 6 sesiones.

2. **Factores macro coincidentes:** varios eventos coinciden con shocks:

   - FOMC dic-2018 (SoftBank Corp);
   - IPC nov-2021 (Rivian);
   - FOMC ene-2022 (LGES);
   - aranceles mayo-2019 (Uber);
   - COVID jun-2020 (T-Mobile).



   No se controla con un modelo de mercado porque la variable de interés *es* el mercado.



3. **Indicadores aproximados:**

   - S&P 500 solo desde 2016; se sustituye por el Nasdaq US Benchmark.
   - Sin RSP, IWM ni SOX exactos; se usan índices Nasdaq equivalentes.
   - **El oro es QGLDI, una estrategia de venta de calls cubiertas sobre oro.** Sigue al oro a la baja, pero limita las subidas fuertes y se erosiona en nivel. Los cambios de 6 días son razonables pero no exactos, y no hay dato antes de nov-2012.



4. **Línea base:** se usa la deriva del año previo, no la distribución exacta de las 250 ventanas por evento. La frecuencia de caídas de referencia procede de semanas de NDX 2012-2026 (41,7 %) y de la comprobación con el año diario previo a Facebook (44,8 %).

5. **Extracción de datos:** los CSV de FRED se leyeron a través de un modelo intermedio (WebFetch) que devolvía las filas literalmente. Los valores se contrastaron por solapamiento entre consultas (p. ej., las filas de mayo-2019 coinciden en consultas distintas), pero puede haber algún error aislado de transcripción.

6. **Ofertas fuera de EE. UU.:** para Aramco, Japan Post, SoftBank Corp y LGES solo se mide el contagio a EE. UU.; el canal de liquidez es distinto (inversores locales y soberanos).

7. **Fechas y tamaños de conocimiento general:** Facebook, Alibaba, Japan Post, SoftBank Corp, Aramco, Rivian, LGES, Uber, Arm y GM no se re-verificaron en esta sesión. Sí se verificaron con fuentes AIG, PNC/BlackRock, T-Mobile, SpaceX, SK hynix, Medline y Cerebras.

## 7. Implicaciones para el sistema de liquidez
- Las megaofertas aisladas **no son un canal medible de drenaje de liquidez semanal** para el NDX ni para el mercado amplio. Ni siquiera la mayor de la historia (SpaceX, 75.000 M) lo fue: el NDX subió un 2 %.
- Una oferta de 10.000-75.000 M es pequeña frente a los flujos semanales de los mercados monetarios, el TGA o el RRP, que mueven cientos de miles de millones. Encaja con el marco Howell: lo que mueve la liquidez es el balance de los bancos centrales, el colateral y la refinanciación, no la oferta de una empresa concreta.
- **Uso sugerido:** marcar en el calendario las megaofertas como *riesgo puntual del día t* (pequeñas compañías y semis), con **0 puntos** en la escala direccional. Revisar si en 2026-2027 se acumulan varias ofertas de más de 50.000 M en pocas semanas; ese escenario de oferta agregada no está en la muestra.

## Fuentes
- FRED (St. Louis Fed): series `NASDAQ100`, `SP500`, `VIXCLS`, `NASDAQNQUSB`, `NASDAQNQUSS`, `NASDAQNQUSB10102010`, `NASDAQQGLDI`, en [https://fred.stlouisfed.org/graph/fredgraph.csv](https://fred.stlouisfed.org/graph/fredgraph.csv)
- AIG: [Tesoro de EE. UU., tg1704](https://home.treasury.gov/news/press-releases/tg1704); [Cleary Gottlieb](https://www.clearygottlieb.com/news-and-insights/news-listing/u-s-treasury-in-largest-secondary-equity-offering-in-u-s-history11)
- PNC/BlackRock: [8-K de PNC en la SEC](https://www.sec.gov/Archives/edgar/data/713676/000071367620000089/a8-k515blackrock.htm)
- T-Mobile: [Business Wire, 23-jun-2020](https://www.businesswire.com/news/home/20200623005955/en/)
- SpaceX: [chronicle.lu](https://chronicle.lu/category/international-news/61739-musks-spacex-prices-record-75bn-ipo-at-135-a-share); [IFR](https://www.ifre.com/equities/2441591/spacex-rewrites-ipo-playbook-with-record-us75bn-listing); [Microventures](https://microventures.com/2026-ipo-check-in)
- SK hynix: [Al Jazeera](https://www.aljazeera.com/economy/2026/7/10/south-koreas-sk-hynix-raises-26-5bn-in-record-breaking-us-ipo); [NST](https://www.nst.com.my/amp/business/corporate/2026/07/1484990/sk-hynix-raises-us265-billion-us-offering-after-pricing-adrs)
- Medline: [IPOScoop](https://www.iposcoop.com/?p=37289)
- Cerebras: [Dealroom](https://dealroom.co/news/128936-cerebras-raises-5-55b-in-biggest-us-ipo-of-2026/)
- Lista de IPOs de 2026: [ii.co.uk](https://www.ii.co.uk/analysis-commentary/10-biggest-ipos-wall-street-2026-ii540739)

*Archivos de trabajo: `data/events_raw.txt`, `data/FB.txt`, `data/ndx_weekly.txt`, `scripts/analisis.py` y `resultados.json`, en el mismo directorio que este informe.*
