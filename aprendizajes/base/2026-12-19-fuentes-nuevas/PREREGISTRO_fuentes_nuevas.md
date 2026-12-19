# Fuentes nuevas para el lado del día completo (19-dic-2026, 13:05 Madrid, ANTES de bajar los datos)

Mario eligió «las dos cosas»: montar el informe con lo que funciona y probar fuentes nuevas para prever on/off. Fuentes
(autorizadas por esa elección; oficiales o abiertas, con User-Agent de bot):
- CFTC, Traders in Financial Futures (solo futuros), archivos históricos anuales: posición neta de fondos apalancados
  y de gestoras en E-mini S&P 500, Nasdaq-100 mini, yen, dólar australiano y VIX, en % del interés abierto. Fecha del
  martes, publicada el viernes: se usa desde el viernes de publicación.
- Cboe, ratios put/call diarios (total, acciones, índices, VIX) de sus CSV históricos.
- GDELT 2.0 (API DOC): tono medio diario y volumen de noticias sobre riesgo (guerra, crisis, recesión, aranceles,
  bancos centrales), en inglés, desde 2017.

Objetivo y criterio: los del anexo 7 de 2026-12-19-lado-variables (día completo, signo de la nota v2.1, pesos 2/1/0,5),
con la información al cierre de la víspera; el posicionamiento CFTC, además, el domingo para la semana.
Candidatas (fijadas aquí): (1–5) neto de fondos apalancados en % del OI, nivel frente a su último año, por mercado;
(6–10) cambio semanal de ese neto; (11) neto de gestoras en E-mini; (12–15) put/call total, acciones, índices y VIX
(media de 5 días frente a su último año); (16) tono de noticias de riesgo (media de 3 días frente a su último año);
(17) volumen de noticias de riesgo (ídem); (18) cambio del tono en 1 día.
Periodo: el más largo que dé cada fuente dentro de 2012–2026, prueba por años con ventana de 6 años; se informa también
2020–2026. Aprueba con p < 0,05 / 18, mejora en las dos mitades y acierto por encima de la constante. Si una fuente no se
puede bajar, se dice y no se sustituye por otra sin anotarlo.
