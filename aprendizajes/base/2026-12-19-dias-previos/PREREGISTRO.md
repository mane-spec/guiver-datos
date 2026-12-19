# ¿Los días previos a un dato tiran hacia risk-off? (Mario, 19-dic-2026 01:07)
Mario: «antes del dato no es 50/50: la semana va descontando poco a poco, sesgando hacia el risk-off».
Esto es distinto de lo ya medido (si la semana anticipa la sorpresa o el lado del día del dato). Aquí la pregunta es si los DÍAS PREVIOS son más bajistas de lo normal.
- Datos: etiqueta v2.1 por día (2007–2026; cesta 50 % forex y 50 % bolsa), fechas de IPC y empleo de la biblioteca.
- Días previos: D-1, D-2 y D-3 hábiles antes de cada IPC o empleo, sin contar los días que son ellos mismos otro dato o FOMC.
- Se compara con todos los días sin dato ni en sus 3 días previos.
- Medida: % de días bajistas (off + lateral bajista) y % alcistas.
- También por contexto de la biblioteca: manda la inflación y se descuentan subidas (el caso de Mario), frente al resto.
- Criterio: hay sesgo off si los días previos son ≥ 5 puntos más bajistas que los normales con p < 0,05 (prueba de proporciones). También hay que comprobarlo en dos mitades (2007–2016 y 2017–2026).

## Resultado
- Todos los días previos (n=1317): 29,5 % bajistas frente a 30,6 % de los días normales. **No hay sesgo off en general.**
- Por contexto:
  - Con la inflación al mando y subidas descontadas (n=139): 31,7 %. Nada.
  - **Con miedo de fondo (n=338): 41,7 % bajistas y 28,4 % alcistas.** Frente a los días normales en general, 30,6 % (p<0,001). Frente a los días normales del mismo periodo (±10 sesiones de datos con miedo), 35,0 % (n=1047, p≈0,03).
  - Se mantiene en las dos mitades: 40,8 % en 2007–16 y 43,3 % en 2017–26.
- **Pasa el criterio, pero solo en contexto de miedo.** El efecto propio de ser víspera es de unos +7 puntos sobre el periodo.
- Ojo: la etiqueta «miedo» de la biblioteca se puso mirando atrás.

## Preregistro 2: regla objetiva de «miedo» (19-dic, 01:20)
Se prueban tres reglas, conocidas la víspera:
- A: VIX de cierre de la víspera ≥ 20.
- B: VIX ≥ su percentil 70 de los 250 días anteriores.
- C: VIX/VIX3M ≥ 0,95 (curva plana o invertida).

Para cada regla se comparan dos grupos de días con la regla activa:
- días previos (D-1 a D-3 antes de un IPC o un empleo);
- días normales (sin dato y que no son previos).

Medida: % bajistas en cada grupo.

Criterio: la diferencia es ≥ 5 puntos con p < 0,05, y en las dos mitades (2007–16 y 2017–26) va en el mismo sentido y es ≥ 3 puntos. Si pasa más de una regla, se queda la más simple (A).

## Resultado del preregistro 2
- Ninguna regla objetiva pasa. Con el VIX ≥ 20, la víspera del dato sale −2,3 puntos frente a los días normales. En 2017–26 incluso son más alcistas (25 % bajistas frente a 33 %). Con el percentil 70 da −1,1 y con la curva VIX/VIX3M −3,3.
- Conclusión: el sesgo off con «miedo de fondo» del primer análisis venía de la etiqueta de la biblioteca, puesta MIRANDO ATRÁS: la IA probablemente llamó «miedo» a épocas en las que el mercado caía. Con una medida objetiva conocida la víspera, desaparece. **No se usa.**
