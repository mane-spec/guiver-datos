# Línea «liquidez on/off por día» (22-dic-2026)
Aprueba el criterio fijado en `PREREGISTRO.md`; está en el motor desde el commit de91cda de `main`.

- **2023–oct-2026** (956 días, 85 off): Brier 0,0697 frente a 0,0779 de la frecuencia móvil, 0,0774 de la persistencia y 0,0790 de la regla mecánica. Mejora en 2025 (0,147 frente a 0,156) y en 2026 (0,101 frente a 0,125).
- **Tabla congelada:** 11 % (día normal), 22 % (jueves anterior tenso), 47 % (fin o inicio de mes, o cupones netos ≥ 20.000 M).
- **Semanas del 23-nov al 18-dic:** los 4 días marcados fueron off. Se escaparon 24-nov, 25-nov y 2-dic.
- **Límites:** el periodo ya se había visto con definiciones parecidas, así que no es una prueba limpia. La celda del 20–30 % falló en la calibración (69 % real, solo 13 días). Con una tabla de 4 valores no se distinguen dos días marcados entre sí.
- La transmisión del informe (35 % frente a 18 %, 25 casos) viene de H1b del protocolo de la sombra, no de este estudio.

Uso: `python3 -I linea.py <aprendizajes/base> <carpeta semanas>`. Las semanas de REPORTES POR PARTES no están en el repo.
