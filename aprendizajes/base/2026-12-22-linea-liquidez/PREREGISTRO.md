# Línea «liquidez on/off por día» para el informe (22-dic-2026)
Escrito antes de calcular. Mario eligió «Sí, con todo» en la tarjeta del 22-dic.
- **Día off de liquidez (definición única):** SOFR ≥ IORB y además P-065 (SOFR − IORB ≥ +5 pb o subida ≥ +2 pb en el día).
- **Previsión el domingo:** método A del 19-dic, sin variables nuevas: frecuencia de las últimas 250 sesiones en la celda «día marcado (fin o inicio de mes, o liquidación neta de cupones ≥ 20.000 M) × último día conocido (jueves) off», encogida con 10 hacia la frecuencia general.
- **Prueba:** 2023–oct-2026, Brier frente a frecuencia móvil de 250, persistencia y regla mecánica; por año y en el régimen desde dic-2025. Aviso: ese periodo ya se ha visto con definiciones parecidas, es una comprobación y no una prueba limpia.
- **Si no gana a la frecuencia móvil** con mejora en 2025 y en 2026, la línea sale solo como estado y calendario, sin probabilidad.
- **Tabla congelada para el motor:** las 4 celdas con las 250 sesiones que acaban el 30-oct-2026. No se retoca antes de 10 episodios nuevos.
- **Comprobación aparte:** las semanas de nov–dic con el datos2.json que usó el informe.
