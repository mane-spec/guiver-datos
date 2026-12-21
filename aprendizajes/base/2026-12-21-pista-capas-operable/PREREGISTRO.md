# Pista «previsto + ≥ 2 capas» en ventana operable (preregistro, 21-dic-2026)
Consejo 36: antes de llevar la pista a la sombra, comprobar que se puede operar. Escrito antes de ver resultados. Mismos días, capas (con el MOVE real, 2021–26) y regla de pista que 2026-12-21-tension-prevista-capas.
Comprobado al leer capas.py (antes de medir): la ventana original ya es cierre de D → cierre de D+2 y ninguna capa usa el SOFR de D (la tensión P-065 de D no es capa). ON RRP y repo/SRF salen el mismo día; VIX, MOVE, 10 años y HY se ven al cierre.
Pruebas (S&P, mismo control emparejado bolsa/VIX/mitad, Monte Carlo 10.000):
1) Entrada un día tarde: cierre de D+1 → cierre de D+3, frente a todos los no previstos y frente a no previstos con ≥ 2 capas.
2) Sin el SOFR: igual que la original pero comprobando que ninguna capa depende de él (ya cumplido) → no se repite.
3) Por episodio: solo el primer día de cada grupo de días señalados separados por ≤ 3 sesiones.
4) Magnitud (descriptivo): media y mediana del S&P en la ventana, peor 25 %, frente al control.
Criterio para que la pista entre en la sombra: la prueba 1 frente a todos los no previstos con diferencia ≤ −10, p < 0,05 y mismo signo en 2021 y 2022–26; la 3 con el mismo signo. Si la 1 falla, entra solo como aviso de cierre de D (salida en D+2) y se dice así.
