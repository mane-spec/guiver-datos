# Candidata de probabilidades con lo aprendido (22-dic-2026)
Escrito antes de calcular. Mario pide que cambien las probabilidades on/neutral/off, sin borrar nada de su sistema.

**Regla candidata (se añade después de la v6.9.1, no la sustituye por dentro):**
1. Se calcula la v6.9.1 sin los puntos de liquidez (grupo funding, absorción neta, fin de mes o trimestre, tax date) y sin el modo tensión que nace del funding. De ahí salen la masa de movimiento (on + off) y el reparto de partida. La liquidez ya no empuja a off por defecto.
2. El reparto on/off se encoge a la mitad (en log-odds) hacia el histórico, 54 % on: el lado de la v6.9 no ha ganado a la moneda.
3. La liquidez vuelve a entrar solo como contagio, en las 3 sesiones siguientes a un día marcado («riesgo de off») o a un último SOFR conocido tenso: desplaza el log-odds a off según lo medido **del 11-dic-2025 al 23-oct-2026** (cesta v2.1, solo con lo sabido el domingo, encogido con 20 días). Si el último SRF conocido es ≥ 5.000 M$, el desplazamiento es el medido en esos casos (puede ir a on).
**Variante C0:** solo 1 y 2, sin contagio.

**Prueba:** días publicados del 2-nov al 11-dic-2026 (no usados para ajustar), con el resultado de la REV; nc con su lectura provisional. Frente a la v6.9.1 publicada, la moneda, siempre 54 % on y la recalibración ya hecha (encoger a la mitad sin tocar nada más).
**Se mira:** Brier del lado (pesos del motor), aciertos de lado con laterales, Brier de 3 clases (secundario) y calibración.
**Pasa si** baja el Brier del lado frente a la v6.9.1 y no queda peor que la moneda. Con ~28 días no se puede demostrar ventaja: pasar significa «no peor y mejor calibrada», no «prevé el lado».
**Ya visto:** los resultados de estos días se conocen de estudios anteriores; la idea nace de haberlos mirado. No es una prueba limpia.
