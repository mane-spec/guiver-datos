# Preregistro: filtro econométrico de variables para el on/off de liquidez (20-dic-2026, antes de calcular)

Mario: meter todas sus capas en el on/off de liquidez y después «un análisis econométrico» que compruebe variable por variable si aporta, para filtrar.

- Objetivo: día tenso P-065 (SOFR − IORB ≥ +5 pb o sube ≥ +2 pb). Secundario: regla del informe (SOFR y TGCR ≥ IORB). Muestra jul-2021 a oct-2026, diaria.
- Cada variable se mide con lo que se sabe la víspera: tipos de D−2, operaciones y mercados de D−1, reservas con 2 días, datos semanales de dealers y fails con 9 días. Calendario y liquidaciones son del propio día D (se conocen antes).
- Variables por capa del informe (las que tienen dato público diario o semanal):
  - Funding: SOFR − IORB, TGCR − IORB, cola del SOFR (percentil 99 − IORB), EFFR − IORB, uso del SRF, saldo del RRP, repo bilateral − triparty (OFR), repo patrocinado (cambio en 20 sesiones).
  - Cash/settlements: liquidación neta de cupones del día, liquidación neta de letras del día, cambio de la TGA en 5 sesiones, fin o inicio de mes, fin de trimestre, fecha de impuestos (15 de mar, abr, jun, sep, dic).
  - Auctions/duration: cupones subastados en las 5 sesiones previas.
  - Reservas y dealers: reservas (WRESBAL, cambio en 4 semanas), posiciones netas de dealers en Treasuries, financiación repo de dealers.
  - Fails: fails de entrega de Treasuries de los dealers (nivel frente a su media de 26 semanas).
  - Crédito: subíndice Credit del OFR FSI (cambio en 5 sesiones), BAA − 10 años (cambio en 5 sesiones).
  - FedWatch (sustituto): 2 años − EFFR, cambio en 5 sesiones.
  - MOVE (sustituto): VXTLT; y opciones de bolsa: VIX/VIX3M.
  - Sin dato público: Banca, XEURBI y el MOVE original. Quedan fuera y se dice.
- Tres comprobaciones por variable, sobre una logística con controles de persistencia (último día conocido tenso y proporción de tensos en 20 sesiones); para las variables que no son de calendario se añade el control de calendario y cupones:
  1. Aporte propio: coeficiente con p a dos colas por bootstrap de bloques de 20 sesiones; corrección de Benjamini-Hochberg al 10 % sobre todas las variables.
  2. Estabilidad: mismo signo en 2021–24 y en 2025–26.
  3. Fuera de muestra: entrenando hasta el año anterior, en 2024, 2025 y 2026, el Brier con la variable es mejor que sin ella en el conjunto.
- Veredicto: **se queda** si pasa las tres; **dudosa** si pasa dos; **fuera** si pasa una o ninguna. Es un filtro, no una aprobación: lo que se quede va al método y se valida en vivo.
- Crédito y fails entran aquí en bruto (suben o bajan). La distinción de Mario entre razón buena y mala se medirá aparte cuando él fije el criterio.
