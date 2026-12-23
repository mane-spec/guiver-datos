# Trading bias: por qué falla, qué se probó y qué se propone (23-dic-2026, pruebas 219-226, consejo 50)

Hilo «Mejorar el trading bias». Mario: «esto es sobre todo lo que hay que mejorar porque falla más que una escopeta de feria».

Nada de esto está en main. El cambio está en la rama `trading-bias-fijo` de guiver-datos, a la espera de su sí.

## 1. Cómo funciona hoy (entender antes de medir)

- Lo escribe el modelo de lenguaje en la Parte 3 (sección 10 de `parte3.md`) y lo copia el informe final. No lo calcula el motor y el sistema nunca lo había evaluado.
- Para cada activo da un sesgo, la capa de la que depende y los días de la semana en que se concentra.
- Mapa de transmisión escrito por Mario: Russell ← funding, crédito y tipos cortos; Nasdaq ← duration, MOVE y FedWatch; AUD/JPY y NZD/JPY ← carry; USD/JPY ← diferencial de tipos; EUR/USD ← XEURBI y Fed.
- La lectura del domingo (sesgo semanal para los 11 pares) no entra en este apartado: el modelo escribe el trading bias sin verla.

## 2. Por qué falla, caso por caso (39 sesgos, 5 semanas reales)

| Causa | Qué se ve en los casos |
|---|---|
| Las capas de riesgo solo saben decir «bajista» | De 17 sesgos con dirección en Nasdaq, Russell, AUD/JPY y NZD/JPY, 16 fueron bajistas. Son detectores de estrés: no tienen lado alcista. El Nasdaq y el Russell subieron 3 de las 5 semanas y acertó 2 de 9 |
| El dólar y el euro cuelgan de una capa con dos lados | FedWatch puede decir hawkish o dovish. Dólar 4 de 4 y EUR/USD 4 de 5 |
| El sesgo va atado a un día con evento | Mario elige el domingo y hace swing en la semana. El 23-nov, bajista «el 24 y el 27» y la semana subió +5 % |
| Todos salen «condicional, convicción baja» | No distingue una semana de otra. El único «firme» (Russell, 30-nov) falló |
| Nadie lo evaluaba | No había forma de que el sistema aprendiera de sus fallos |

Comprobación en mecánico de lo que hace hoy el informe (prueba 221, 259 semanas de 2022-26): «bajista si hay estrés» (2 años +10 pb, o HY +15 pb, o tensión de funding prevista, o MOVE +5 %) **no anticipa una bolsa floja**.

| Activo | Semanas sin estrés | Semanas con estrés | Diferencia |
|---|---|---|---|
| Nasdaq 100 | +0,22 % | +0,20 % | +0,02 (t 0,0) |
| Russell 2000 | +0,18 % | +0,04 % | +0,14 (t 0,4) |

Tras un HY +15 pb en cinco sesiones, el Nasdaq subió 17 de 22 semanas (+1,52 % de media; solo hay casos en 2024-26). Es lo contrario de lo que se escribía.

El fallo no está en las capas (prevén bien la tensión de financiación), sino en usarlas para dar la dirección de la bolsa.

## 3. Qué se probó (criterio escrito antes, en `PREREGISTRO.md`)

259 semanas, de la apertura del lunes al cierre del viernes, con las velas de Mario. Aprobado = alcista − bajista positivo en 2022-23 y en 2024-26 y t ≥ 2 en conjunto. Pista = positivo en las dos mitades sin llegar a t 2.

| Prueba | Activo | Regla | Alcista − bajista | Resultado |
|---|---|---|---|---|
| 219 | AUD/JPY | lado de la lectura del domingo | +0,34 % (t 1,9) | pista |
| 219 | NZD/JPY | lado de la lectura del domingo | +0,35 % (t 1,9) | pista |
| 220 | Russell 2000 | lado de la lectura del domingo | +0,62 % (t 1,7) | pista |
| 220 | Nasdaq 100 | lado de la lectura del domingo | +0,48 % (t 1,3) | pista |
| 221 | Nasdaq, Russell | capas en estrés → bajista | +0,02 y +0,14 | no vale |
| 222 | Dólar, EUR/USD | 2 años en 5 sesiones | +0,03 y +0,08 | no separa |
| 223 | Dólar (índice) | 2 años en 20 sesiones, ±10 pb | +0,24 % (t 1,7) | pista |
| 223 | EUR/USD | 2 años en 20 sesiones, ±10 pb | +0,29 % (t 1,8) | pista |
| 223 | USD/JPY | 2 años en 20 sesiones | signo contrario en 2024-26 | no vale |
| 224, 226 | todos | tendencia propia de 13 semanas | signo contrario en alguna mitad | no vale |
| 225 | Bonos 2 y 10 años | 2 años en 5 y 20 sesiones | signo contrario | no vale |

Ninguna aprueba. Los cuatro activos de riesgo juntos con la lectura: +0,45 % (t 2,0). Por año, a favor frente a sin viento: 2023 +0,65 y +0,21; 2024 +0,61 y −0,19; 2025 +0,21 y +0,31 (al revés); 2026 +0,62 y −0,19; 2022 solo tiene 3 semanas a favor.

**Lo que cambió la propuesta:** el lado «off» de la lectura no es bajista, es plano.

| Activo | Lado on: media, semanas al alza | Lado off: media, semanas al alza | Siempre comprado |
|---|---|---|---|
| Nasdaq 100 | +0,50 %, 57 de 97 | +0,03 %, 88 de 162 | +0,21 % |
| Russell 2000 | +0,49 %, 54 de 97 | −0,13 %, 79 de 162 | +0,10 % |
| AUD/JPY | +0,43 %, 64 de 97 | +0,09 %, 89 de 162 | +0,22 % |
| NZD/JPY | +0,40 %, 58 de 97 | +0,06 %, 92 de 162 | +0,19 % |

Ponerse corto en «off» rinde menos que estar siempre comprado en Nasdaq, AUD/JPY y NZD/JPY. Por eso los estados son «viento a favor» y «sin viento», no alcista y bajista.

Tamaño (`salida_tamano.txt`): con viento a favor el peor momento típico de la semana es −0,49 % en AUD/JPY y −0,45 % en NZD/JPY; sin viento, −0,86 % y −0,62 %. Caídas de 1 % o más: 12 y 13 de 97 semanas frente a 33 de 162.

Con el 2 años hasta el jueves, como llega en el paquete, la regla del dólar baja a +0,22 % (t 1,5 y 1,4) y coincide con la del viernes 208 de 259 semanas (`salida_dolar_jueves.txt`).

## 4. Las 5 semanas reales (`salida_casos5.txt`)

| Activo | Informe | Regla nueva (lado de la lectura o 2 años) |
|---|---|---|
| Nasdaq 100 | 1 de 5 | 4 de 5 |
| Russell 2000 | 1 de 4 | 4 de 5 |
| AUD/JPY | 3 de 4 | 4 de 5 |
| NZD/JPY | 3 de 4 | 3 de 5 |
| Dólar | 4 de 4 | 2 de 3 |
| EUR/USD | 4 de 5 | 2 de 3 |

Juega con ventaja: los cortes de la lectura se ajustaron con datos que incluyen estas semanas. Y está contado con signo (off = bajista), que no es como se propone usar. Son 5 semanas: no prueban nada por sí solas.

## 5. Consejo 50 (5 asesores y 5 revisores)

- **Coinciden:** quitar el «bajista por capas de estrés»; el lado off es plano, así que «viento a favor / sin viento»; dar la media y el tamaño por estado; marcarlo como pista; no sustituir el sesgo del dólar que escribe el informe, poner la regla del 2 años al lado.
- **Discrepan:** uno pedía dejar el dólar tal cual sin pista; otro, usar NZD/JPY en estados fuertes como vehículo preferente (los revisores lo ven como un subgrupo elegido después de mirar).
- **Puntos ciegos:** las semanas no son independientes (el lado va en rachas) y las t están infladas; los «on» se concentran en 2024-26; el backtest va de lunes a viernes y no mide las entradas dentro de la semana; los «días en que se concentra» siguen sin evaluar; la ventana de 20 sesiones gana a la de 5 mirando después; con +0,45 % por semana, confirmarlo en vivo llevaría años.
- **Veredicto:** bien con tres cambios: sin «bajista», con el tamaño al lado y sin tocar el dólar.

## 6. Qué queda montado en la rama `trading-bias-fijo` (sin fusionar)

- `motor.py`: `resultado.trading_bias`, fijo desde el domingo. Nasdaq, Russell, AUD/JPY y NZD/JPY: «viento a favor» o «sin viento» según la lectura, con media, semanas al alza, peor momento típico y caídas fuertes. Dólar y EUR/USD: el sesgo lo sigue escribiendo el informe y al lado va la pista del 2 años. USD/JPY, bonos y oro: «sin sesgo propio». Se guarda en el historial (`trading_bias_emitido`) para poder evaluarlo.
- `parte3.md` (sección 10) y `final.md`: la dirección de los cuatro activos de riesgo se copia del motor; una capa de estrés encendida ya no basta para escribir «bajista», va como riesgo de caída condicional en su día.
- Comprobación y autoprueba OK. Dos semanas reales repetidas: todas las cifras idénticas salvo el campo nuevo. No cambia ninguna probabilidad.

## 7. Límites

- Nada aprueba: es una pista, la misma que sostiene la lectura del domingo. Si la lectura se retira por su regla de revisión, este apartado se queda sin dirección.
- Los cuatro activos de riesgo son casi una sola apuesta.
- El lado diario dentro de la semana sigue sin poder preverse.
- El paquete no trae Russell, NZD/JPY, índice dólar ni EUR/USD: hacen falta para evaluarlo en el repo (lo lleva el hilo «Completar el reporte apartado por apartado»).
- Oro sin medir.

## 8. Archivos

`PREREGISTRO.md`, `bias_bt.py` y `salida_bias_bt.txt` (las ocho pruebas), `casos5.py` y `salida_casos5.txt` (5 semanas reales), `tamano.py`, `tamano.json` y `salida_tamano.txt` (tamaño por estado), `salida_dolar_jueves.txt`, `semanas_bias.csv` (la tabla semanal). Para repetirlo hacen falta la rama `estudio-base` (base de funding: `senal.py` y `nivel2.py`), las velas de Mario y FRED.
