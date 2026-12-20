# Prueba de cada regla con 2–3 años (20-dic-2026) — preregistro

Pedido de Mario (20-dic): «vale» a probar cada regla con 2 o 3 años antes de montar la versión candidata. Escrito antes de ver resultados.

Muestra: ene-2024 a oct-2026 (no hubo días tensos con la regla del informe antes de 2024). Mitades para el signo: ene-2024–may-2025 y jun-2025–oct-2026.
Unidad: día D de la semana siguiente al corte del viernes. Solo lo que se sabe el viernes de corte (SOFR y TGCR del jueves; FRED hasta el jueves o viernes).

Objetivos (dos salidas separadas):
- Liquidez: presión el día D con la regla del informe (SOFR ≥ IORB y TGCR ≥ IORB) y tensión P-065 (SOFR − IORB ≥ +5 pb o sube ≥ +2 pb).
- Cesta: día off fuerte con la etiqueta v2.1 (registro/referencia_dias_v21.csv). OJO: es la etiqueta reconstruida (forex, bolsa, crédito), no la cesta de 5 canales P-026; los números de la cesta son orientativos.

Reglas (actual frente a propuesta):
1. SOFR ≥ IORB (fondo): (a) toda la semana; (b) actual P-021, solo días con catalizador de caja; (c) propuesta: catalizador de caja y además SOFR ≥ IORB o SOFR − IORB subiendo ≥ 2 pb en la semana. Referencia: solo catalizador. Objetivo liquidez.
2. FedWatch hawkish. SUSTITUTO (no hay histórico de FedWatch): (a) nivel, 2 años − EFFR ≥ 0 (el mercado no descuenta bajadas); (b) propuesta, cambio de 2 años − EFFR en la semana ≥ +10 pb. Objetivo cesta off.
3. Crédito HY ≥ +15 (cambio del OAS del HY en 5 sesiones al corte): (a) actual; (b) propuesta, ≥ +15 y la rentabilidad total del HY también sube (razón mala, P-037 aplicado a la ampliación). Objetivo cesta off.
4. Base: (a) la actual recalibrada (fórmula del motor, semilla 30/40/30); (b) frecuencia de la etiqueta v2.1 en los 2 años anteriores; (c) fija 20/60/20. Brier de 3 clases en la cesta v2.1.

Medida: P(objetivo | regla activa) frente a P(objetivo | inactiva) (diferencia y razón), cuántos días activa, y AUC del conjunto. Intervalo del 90 % con bootstrap por semanas (2.000). Una regla «pasa» si la diferencia tiene el signo esperado en las dos mitades y su intervalo no cruza 0. La propuesta sustituye a la actual solo si pasa y su diferencia no es menor que la de la actual.
Con unas 140 semanas, cualquier cosa por debajo de unos 8–10 puntos de diferencia no se distinguirá.
