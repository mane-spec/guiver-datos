# Preregistro del método de tensión de funding con opciones (19-dic-2026)

Escrito antes de calcular nada. Mario dijo «sí» a preregistrar el método (regla mecánica + persistencia ajustada al último año) y pidió incluir las opciones. Diseño pasado por el consejo (5 asesores, 5 revisores); sus correcciones están incorporadas.

## Qué es exploratorio y qué decide

- 2023–oct-2026 YA SE HA VISTO (funding.py). Todo lo que salga de ahí es **exploratorio**: sirve para descartar, no para aprobar.
- La prueba que decide es el registro en vivo desde el 20-dic-2026, con esta especificación congelada. Se revisa cuando haya 10 episodios nuevos de tensión R1 (un episodio = racha de días tensos seguidos), no por fecha.
- Nov–dic 2026 no se usa: faltan las subastas de esos meses y ya se han visto sus etiquetas.

## Información (igual para el método y para las referencias)

- Domingo: tipos hasta el jueves anterior; opciones, RRP y SRF hasta el viernes. Vale para los cinco días de la semana.
- Víspera: tipos de D−2; opciones de D−1.
- «Último tenso» = etiqueta del último día con tipos conocidos.

## Método A (sin parámetros ajustados)

Celda = regla mecánica del día (fin o inicio de mes, o liquidación neta de cupones ≥ 20.000 M; sí/no) × último tenso (sí/no). Probabilidad = (tensos de la celda + 10 × f250) / (días de la celda + 10), contando las 250 sesiones con etiqueta conocida; f250 es la frecuencia de esas 250. Los valores 250 y 10 se fijan aquí y no se tocan.

## Método B (opciones) y control B0

- B0: logística con logit(pA) como desplazamiento y solo constante. B: lo mismo más dos variables de opciones. Así H2 mide las opciones y no la recalibración.
- pA recortada a [0,005; 0,995]. L2 con C = 0,3 sobre las variables (no sobre la constante). Reajuste el primer día de cada mes con todos los días anteriores de etiqueta conocida. Hasta que el entrenamiento tenga 30 días tensos, B = B0 = A; esos días no cuentan en H2.
- Variables (dos, con mecanismo y signo escritos): log(VIX/VIX3M) y cambio del log VIX en 5 sesiones. Mecanismo: un repunte de volatilidad trae márgenes y desapalancamiento, que piden efectivo; signo esperado positivo. El signo contrario es posible (el miedo lleva efectivo a fondos monetarios, que lo prestan en repo), así que el contraste es a dos colas.
- Exploratorio aparte, sin decidir nada: VIX9D/VIX, VVIX y SKEW, una a una. Placebo: las dos variables desfasadas 250 sesiones.

## Referencias

Con la misma información: F (frecuencia expansiva), F250 (frecuencia de 250 sesiones), M (frecuencia expansiva por regla mecánica), P (frecuencia expansiva por último tenso).

## Hipótesis (objetivo R1, información del domingo)

- H1: A tiene mejor Brier que cada una de las cuatro referencias, p < 0,025 frente a cada una (bootstrap por bloques de 20 sesiones), y la mejora frente a la mejor es positiva en 2025 y en 2026 (basta el signo). 2023 se informa aparte: no tiene días tensos.
- H2: B tiene mejor Brier que B0, p < 0,025 a dos colas, en los días en que B está activo, y la mejora es positiva en 2025 y en 2026.
- En el histórico, cumplirlas da «pasa a vivo», no «aprobado». Si H1 falla, se publica la regla mecánica y la persistencia tal cual. Si H2 falla, las opciones no entran en el método y se anotan como «no demostrado» (la potencia es baja: unos 20 episodios).

## Secundarias (descriptivas)

- Lo mismo con la víspera y con R2 y R3.
- Entrada en tensión: Brier solo en los días cuyo último tenso es «no».
- Avisos con umbral fijo P ≥ 30 %: precisión y cobertura, de A, B y la regla mecánica.
- Calibración por tramos de A.
