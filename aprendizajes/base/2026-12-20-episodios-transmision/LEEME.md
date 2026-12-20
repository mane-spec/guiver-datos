# Momento del episodio de tensión y transmisión (20-dic-2026)

Preregistro en PREREGISTRO.md (escrito y con los casos contados antes de mirar resultados). Script: `python3 -I episodios.py <aprendizajes/base> registro/referencia_dias_v21.csv resultados.json`. Se corrió una sola vez.

Muestra no vista: oct-2021 a dic-2023, tensión P-065, sin días de FOMC. 15 episodios (día 1); solo 5 tuvieron segundo día o más (7 días).

| S&P 500 de D−1 a D+2 | Off | Rentabilidad media |
|---|---|---|
| Día 1 del episodio (15) | 13 % (2 de 15) | +1,47 % |
| Días 2 o más (5 episodios) | 60 % | +0,56 % |
| Días de calendario parecidos sin tensión (64) | 58 % | −0,21 % |

- Día 1 frente a días ≥ 2: +47 puntos, IC 90 % [0, +87]. No cumple el criterio (b): el intervalo toca 0 con 5 episodios.
- Día 1 frente al calendario sin tensión: 13 % frente a 58 % (Fisher p 0,003). Cumple el criterio (c).
- Con la etiqueta v2.1: 27 % frente a 60 % (IC [−8, +80]); control 51 %.

Veredicto según el preregistro: **no aprueba** H1 completa, por falta de casos en los días ≥ 2. La parte del **día 1 se repite** en un periodo no visto, con otra definición de tensión y en un mercado bajista (2022): el primer día de tensión la bolsa sube de D a D+2. Lo de que la tensión «se transmite» del día 2 en adelante sigue sin demostrar.

Siguiente: llevar las dos reglas a la sombra desde el 3-ene sin tocarlas: día 1 de episodio → no dar off (se espera on o plano de D a D+2); días ≥ 2 → off por encima de lo normal; SRF ≥ 1.000 M → on o plano (H2, solo medible en vivo).
