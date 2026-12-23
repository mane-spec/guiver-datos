# Preregistro · trading bias fijo del domingo (23-dic-2026, pruebas 219-226)

Escrito antes de calcular nada. Hilo «Mejorar el trading bias».

## Qué se ha entendido antes (paso 1 y 2 de las skills)

- El trading bias lo escribe el modelo de lenguaje en la Parte 3 (sección 10 de `parte3.md`): para cada activo, un sesgo, la capa de la que depende y los días de OBJ en que se concentra. No lo calcula el motor y el sistema nunca lo ha evaluado.
- Mapa de transmisión que escribió Mario: Russell ← funding, crédito y tipos cortos; Nasdaq ← duration, MOVE y FedWatch; AUD/JPY y NZD/JPY ← carry y apetito por riesgo; USD/JPY ← diferencial de tipos; EUR/USD ← XEURBI y sesgo de la Fed.
- Caso por caso (39 sesgos, 5 semanas): las capas de las que cuelgan los sesgos de riesgo son detectores de estrés, así que solo saben decir «bajista». De 17 sesgos con dirección en Nasdaq, Russell, AUD/JPY y NZD/JPY, 16 fueron bajistas. El dólar y el euro cuelgan de FedWatch, que sí tiene dos lados, y son los que acertaron.
- Los sesgos se atan a un día con evento, pero Mario hace swing en la semana y elige el domingo.
- Todos salen «condicional, convicción baja»: no distinguen una semana de otra.

## Qué se prueba

Una regla mecánica por grupo de activos, calculada solo con datos hasta el viernes y fija toda la semana. Horizonte: de la apertura del lunes al cierre del viernes, con las velas de Mario (VT Markets). Periodo: 2022-2026 (todo lo que permite el nivel previsto de funding), en dos mitades: 2022-23 y 2024-26.

| N.º | Activo | Regla (sesgo alcista / bajista) | Por qué esa |
|---|---|---|---|
| 219 | AUD/JPY, NZD/JPY | lado de la lectura del domingo (v1.2: ciclo de la Fed y saldo de sorpresas) | es la capa «carry y apetito por riesgo» ya montada |
| 220 | Nasdaq 100, Russell 2000 | el mismo lado de la lectura del domingo | rival de lo que hace hoy el informe |
| 221 | Nasdaq 100, Russell 2000 | lo que hace hoy el informe, en mecánico: bajista si hay estrés (2 años +10 pb en 5 sesiones, o HY +15 pb en 5 sesiones, o tensión de funding prevista ≥ 50 %, o MOVE subiendo ≥ 5 % en 5 sesiones); si no, alcista | comprobar si «capas en estrés» anticipa bolsa floja |
| 222 | USD (índice), EUR/USD, USD/JPY | 2 años en 5 sesiones: ≥ +5 pb, dólar alcista; ≤ −5 pb, bajista; entre medias, sin sesgo | sustituto declarado de «FedWatch semana contra semana» (FedWatch no tiene histórico) |
| 223 | los mismos | 2 años en 20 sesiones, umbral ±10 pb | misma idea con el ciclo más lento |
| 224 | los mismos | tendencia del propio activo en 13 semanas (signo) | rival simple: ¿acierta por la tendencia y no por los tipos? |
| 225 | Bonos corto (2 años) y largo (10 años) | misma regla 222 aplicada a la rentabilidad de la semana siguiente | es lo que hace hoy el informe |
| 226 | Nasdaq, Russell | tendencia del propio activo en 13 semanas | rival simple |

Sustitutos declarados: el 2 años por FedWatch; la tensión prevista sale del modelo de nivel repetido (nivel2.py), no del informe.

## Cómo se puntúa (criterio de Mario: sesgo y tamaño, no porcentaje de acierto)

- Rendimiento medio semanal siguiendo el sesgo (con su signo) y, al lado, lo que da ir siempre en el mismo sentido (siempre alcista en bolsa y pares de riesgo; siempre el sentido medio del periodo no vale como referencia porque se conoce después).
- Diferencia de rendimiento entre semanas «alcista» y «bajista» (alcista − bajista), con su t.
- Se enseña también cuántas semanas sube en cada estado, solo como información.

**Aprobado:** alcista − bajista positivo en las dos mitades y t ≥ 2 en el conjunto. **Pista:** positivo en las dos mitades sin llegar a t 2. **No vale:** signo contrario en alguna mitad.

Si en un activo no aprueba ninguna regla, el trading bias de ese activo dirá «sin sesgo propio» y dará su base histórica; no se inventa un bajista.

## Límites que ya se saben

- Son ocho reglas sobre unos nueve activos: con tantas comparaciones, una t de 2 aislada es pista, no prueba.
- Las bolsas y los pares de riesgo están muy correlacionados: no son pruebas independientes.
- 2022-23 fue un ciclo de subidas; 2024-26 no. Solo hay dos regímenes.

## Añadido antes de calcular (dato del hilo «Combinar la Fed y la financiación», 428 semanas)

La lectura del domingo solo separa en sus dos estados fuertes («a favor» y «en contra»). Por eso las pruebas 219 y 220 se dan de dos formas: con el lado (los cuatro estados) y solo con los estados fuertes (a favor − en contra). El listón es el mismo.
