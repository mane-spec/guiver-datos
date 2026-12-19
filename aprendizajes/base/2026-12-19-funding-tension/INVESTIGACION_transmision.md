# Qué dice internet sobre cuándo se transmite la tensión de funding (búsqueda del 19-dic-2026, 6 agentes)

## Lo que se encontró
- **Nadie publica una regla que diga cuándo la tensión de repo llega a la bolsa o al crédito.** La literatura oficial mide la transmisión por el balance de los dealers hacia la liquidez de Treasuries y del crédito, a semanas (OFR WP 25-05: un shock de +5 pb en repo recorta ~10 % la financiación no-Tesoro de los dealers expuestos durante 2–3 meses).
- **La Fed distingue tensión benigna de tensión seria por la persistencia y por el calendario**: la presión en liquidaciones del Tesoro, impuestos y fechas de reporte es benigna; preocupa el repo «persistente o sustancialmente» por encima del techo (Perli, nov-2025 y mar-2026). Logan (31-oct-2025): TGCR − IORB es la medida más limpia.
- **Cuánto pesa cada causa** (nota FEDS 26-ago-2026, diario 2014–26): 100.000 M de emisión neta de cupones suben el repo ~3,9 pb; de letras ~1,3 pb; de tenencias de dealers ~6 pb. Con reservas + RRP por debajo del 10 % del PIB el efecto de los cupones se multiplica por diez.
- **Basis trade**: haría falta +40–50 pb de repo para forzar su desapalancamiento (Dallas Fed, jul-2025); en marzo de 2020 el detonante fueron los márgenes, no el repo.
- **Opciones**: la estructura del VIX invertida suele ir seguida de rebote (Cboe; Fassas). El FMI (WP/26/145) ve que añadir el VIX no cambia nada al explicar el repo. Nadie condiciona un shock de funding al estado previo de las opciones.
- **Qué la cancela**: los estudios de evento ven que las actuaciones de la Fed bajan el repo rápido, y no ven efecto significativo en bolsa (Du, Forbes y Luzzetti 2024, 39 anuncios de QT). En dic-2025, anunciar el fin del QT no calmó el repo; las compras de reservas sí.
- **Cronología 2019–2026** de actuaciones y discursos (fin del QT 1-dic-2025, compras de reservas desde 12-dic-2025 a 40.000 M, 25.000 M desde 14-abr-2026, 10.000 M desde 14-may, 0 desde 14-ago, reanudadas el 11-dic-2026; SRF de mañana desde 26-jun-2025 y sin límite desde 11-dic-2025): en resultados_ronda_bc.json y en el informe del agente.

## Fuentes de datos gratis comprobadas
OFR FSI (CSV diario con subíndices Funding y Credit), OFR Short-term Funding Monitor (tipos y volúmenes de triparty, DVP, GCF), OFR Hedge Fund Monitor (repo patrocinado FICC), NY Fed (tipos, operaciones, primary dealers), Cboe (VIX, VIX9D, VIX3M, VVIX, SKEW, COR3M, VXTLT), FRED, DTS del Tesoro, CFTC TFF. Sin serie pública gratuita: swap spreads, cross-currency basis, FRA-OIS, MOVE, VIX de crédito.

## Aviso para el sistema
fiscaldata ha migrado las subastas a APIs nuevas y **ha congelado las antiguas en oct-2026** (auctions_query y upcoming_auctions devuelven 0 filas desde noviembre). datos.py usa las antiguas. El calendario futuro sí está en https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.xml (sin importes). Falta localizar la ruta nueva.
