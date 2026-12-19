# Lectura de contexto por capas: plantilla y ejemplo (borrador, 19-dic-2026)

Petición de Mario (19-dic): que la IA lea el contexto completo con todo lo que sabe, aunque sea de memoria. Primero el contexto general (ciclo de tipos, liquidez, geopolítica, riesgos, IA, economía global en expansión o retroceso), luego los catalizadores y luego el contexto del USD. No se trata de puntuar a Mario.

**Cómo leer las cifras.** Los porcentajes salen de la biblioteca de 669 datos (2006–2026), construida mirando atrás. Dan una orientación, no son probabilidades garantizadas. Con n < 10 son solo indicios.
- «% alcista» = días on o lateral alcista entre los días con lado, sin contar los planos.
- USD = fuerza del dólar frente a la media de las otras 7 divisas, en puntos de %.
- Código: `aprendizajes/base/2026-12-18-biblioteca/capas.py` y `capas_resultados.json`, rama estudio-base.

---

## Plantilla (una por semana, el domingo)

**Capa 1. Contexto general**
| Capa | Estado esta semana | Qué cambia según la biblioteca |
|---|---|---|
| Ciclo de tipos / qué se descuenta | subidas · recortes · nada | |
| Qué manda | inflación · crecimiento · estabilidad financiera · mixto | |
| Liquidez | abundante · normal · escasa | |
| Geopolítica | calma · tensión · shock | |
| Economía global | expansión · recuperación · desaceleración · recesión | |
| Riesgo de fondo (incluida la IA) | complacencia · normal · miedo | |
| USD | al alza · lateral · a la baja (3 meses) | |

**Capa 2. Catalizadores de la semana.** Para cada dato:
- consenso;
- si sale caliente → lado, divisas y % histórico en este contexto;
- si sale frío → lo mismo;
- los 2–3 casos pasados más parecidos;
- intensidad esperada (motor).

**Capa 3. Contexto del USD.** Diferencial de tipos, tendencia, narrativa y lo que haría el dólar en cada rama.

---

## Tabla de la biblioteca: cómo cambia cada capa el lado del dato

**Empleo (NFP)**
| Capa | Si sale **caliente** | Si sale **frío** |
|---|---|---|
| Base (todos) | ~73 % alcista | ~40 % alcista |
| Se descuentan subidas | 73 % (n=11) | **33 %** (n=12) |
| Se descuentan recortes | 43 % (n=7) | **22 %** (n=9) |
| Manda el crecimiento | 79 % (n=39) | 38 % (n=29) |
| Geopolítica en calma | **95 %** (n=19) | 53 % (n=17) |
| Geopolítica en tensión | 68 % (n=40) | **29 %** (n=31) |
| Economía en desaceleración | 66 % (n=29) | **28 %** (n=25) |
| Riesgo de fondo: miedo | 50 % (n=16) | **19 %** (n=16) |
| Riesgo de fondo: complacencia | 74 % (n=27) | 75 % (n=12) |

**IPC**
| Capa | Si sale **caliente** | Si sale **frío** |
|---|---|---|
| Base (todos) | ~55 % alcista | ~73 % alcista |
| Manda la inflación | 53 % (n=17) | **83 %** (n=18); USD −0,44 |
| Manda la estabilidad financiera | — | **17 %** (n=6) |
| Geopolítica en tensión | 58 % (n=19) | **82 %** (n=33) |
| Riesgo de fondo normal | 53 % (n=17) | **96 %** (n=23) |
| Riesgo de fondo: miedo | 50 % (n=10) | 50 % (n=12) |

Lo que enseña:
- Un **empleo frío** casi siempre es off cuando hay miedo, tensión geopolítica, desaceleración o se descuentan movimientos de la Fed. Solo es on con complacencia.
- Un **IPC frío** es on casi siempre, salvo con miedo o cuando manda la estabilidad financiera.
- Un **IPC caliente** se queda cerca del 50 % en casi cualquier contexto: el lado depende más del día.

---

## Ejemplo real: semana del 4 al 8 de enero de 2027 (contexto a 19-dic-2026; corregido tras el consejo 20)

**Primero lo importante:** esto es un **plan de reacción**, no una previsión. Antes de cada dato el lado está ~50/50, porque no se sabe si saldrá caliente o frío. Lo que da el mapa es qué lado es probable **una vez sale el dato**, según el contexto. Los % salen de la biblioteca (mirando atrás) y se encogen hacia la base. Lo realista en vivo está más cerca del 60–65 %.

Fuentes: búsqueda web del 19-dic, en parte agregadores secundarios. Hay que comprobarlo el domingo 3-ene; el consenso todavía no existe.

**Capa 1. Contexto general**
| Capa | Estado | Por qué |
|---|---|---|
| Ciclo de tipos | **subidas** | La Fed subió el 9-dic hasta 4,00–4,25 % y el mercado da ~80 % a otra subida el 27-ene. El BCE, el BoJ, el BoC y el RBNZ también suben. |
| Qué manda | **inflación** | Subyacente 2,9 % y subiendo; la Fed la prioriza. El crecimiento gana peso: empleo −6.000, PMI en mínimos desde marzo. |
| Liquidez | **normal** (endureciéndose) | QT terminado, sin compras de reservas desde agosto, 10 años ~5 %. |
| Geopolítica | **tensión** | Irán ataca petroleros y el Brent está en ~90 $. Aranceles 301. Presión de Trump sobre la Fed. |
| Economía global | **desaceleración** | PMI compuesto de EE. UU. y de la eurozona 51,3, Reino Unido 50,5, China 50,0; todos bajando. |
| Riesgo de fondo (IA) | **normal o miedo** (dudoso) | Caída del 10-dic por la financiación de la IA, rebote del 17-dic, VIX ~20. |
| USD | **al alza, estirado** | DXY ~105,5–106, +6 % en 3 meses. |

**Capa 2. Día a día**
| Día | Catalizador | Si sale caliente / fuerte | Si sale frío / débil | Confianza |
|---|---|---|---|---|
| Lun 4 | ISM manufacturero (16:00 Madrid) | sin histórico en la biblioteca: lectura cualitativa | sin histórico | baja; día de intensidad baja |
| Mar 5 | JOLTS | sin histórico | sin histórico | baja |
| Mié 6 | ADP e ISM servicios | sin histórico; ojo con los precios del ISM (inflación al mando) | sin histórico | baja |
| Jue 7 | Peticiones de paro | sin histórico | sin histórico | baja |
| **Vie 8** | **Empleo (14:30)** | **más bien ON: 66–77 % alcista** (10–11 análogos; base 73 %) | **más bien OFF: 36–40 % alcista, es decir, ~60–64 % off** (12–14 análogos; base 40 %) | media |

Regla para combinar las capas (fija, `combinar.py`):
- Se toman los casos pasados del mismo dato con la misma sorpresa que coinciden en al menos 4 de las 7 capas.
- Su % se encoge hacia la base con peso 10.
- Se calcula con «riesgo normal» y con «miedo»; el rango cubre los dos.

Análogos (empleo frío):
- 2015-09-04, 2015-10-02, 2016-06-03, 2018-05-04, 2018-10-05, 2019-03-08, 2021-12-03, 2022-04-01…
- Cuatro de cada diez fueron alcistas.

Celdas sueltas que contradicen, para no esconderlas:
- Empleo frío con la inflación al mando: 57 % alcista (n=7).
- Empleo caliente con miedo: 50 % (n=16).

**Capa 3. USD**
- El diferencial favorece al dólar: Fed 4,00–4,25 % frente a BCE 2,75 %, BoJ 1,5 % y SNB 0 %. USD/JPY en 161–162, con riesgo de intervención hacia 170.
- Empleo frío: en los análogos el USD se mueve poco (−0,26 a +0,06). Frente a EUR puede ceder; frente a JPY y CHF el refugio lo frena. No hay un sentido claro.
- Empleo caliente: refuerza la subida de enero, pero en los análogos el USD no sube de media (−0,3 a +0,02). Al ir ya estirado, tiene poco recorrido.

**Comodines de la semana** (pueden decidir el día sin que haya dato):
- Irán y el petróleo.
- Intervención en el yen.
- Ataques a la Fed.
- Liquidez baja la primera semana del año.

**Días previos al dato (estudio del 19-dic):** antes del IPC o del empleo, la semana no tira hacia off en general (29,5 % de días bajistas frente a 30,6 % normal), tampoco con la inflación al mando. **Con miedo de fondo sí:** los 3 días previos salen bajistas el 42 % y alcistas el 28 %, frente a un 35 % bajista en días normales de ese mismo periodo. Se mantiene en 2007–16 y en 2017–26. Si el domingo 3-ene el riesgo de fondo es «miedo» (VIX alto, IA, Irán), del lunes 4 al jueves 7 hay que inclinarse a off.

**Resumen:** el día clave es el **viernes 8**. Antes del dato no se toma lado. Si el empleo sale frío, probable off (~60 %): JPY y CHF frente a AUD y NZD. Si sale caliente, probable on (~70 %). Esta rama da menos, porque refuerza a una Fed que sube.
