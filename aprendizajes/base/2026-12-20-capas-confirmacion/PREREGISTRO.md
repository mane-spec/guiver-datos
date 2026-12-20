# Preregistro: las capas de la Parte 3 medidas como confirmación (20-dic-2026, antes de calcular)

Mario: el MOVE (y fails, crédito, banca, XEURBI) no deciden solos ni por nivel fijo; son capas que confirman o contradicen el riesgo de funding. El filtro anterior midió otra cosa (cada variable sola adelantando el repunte del día siguiente). Aquí se mide el papel que tienen en el informe (parte3.md §6 y P-012).

- Muestra: ene-2024 a oct-2026 (régimen actual; antes no hay días de presión con la regla del informe y no hay HY diario en FRED).
- Día de presión: regla del informe (SOFR ≥ IORB y TGCR ≥ IORB). Secundario: P-065.
- Capas que confirman, leídas el propio día D con el dato disponible:
  - MOVE (sustituto VXTLT de Cboe; el MOVE es de ICE): «subiendo» = ≥ +10 % frente a cinco sesiones antes, o en el tercio alto de sus últimas 250 sesiones (zona de tensión dentro de su régimen). Si el 10 años está más bajo que cinco sesiones antes, es refugio y no confirma.
  - Fails: las dos patas de Treasuries (entregar y recibir) suben frente a la semana anterior y la última está sobre la media de 8 semanas (dato con 9 días de retraso).
  - Crédito: HY ≥ +15 pb o CCC ≥ +40 pb frente a cinco sesiones antes.
  - SRF material: ≥ 1.000 M ese día.
  - Banca y XEURBI: sin dato; fuera.
- Resultado, en D+1 a D+5: (a) proporción de sesiones con presión (misma regla); (b) si hay algún día de tensión fuerte (SOFR − IORB ≥ +10 pb o SRF ≥ 1.000 M); (c) media de SOFR − IORB en D+1..D+5 menos el de D.
- Hipótesis principal (una cola, α 5 %): en los días de presión con al menos una capa confirmando, (a) es mayor que en los días de presión sin confirmar. Diferencia con bootstrap de bloques de 20 sesiones, y regresión con controles: SOFR − IORB de D y número de días de calendario (fin o inicio de mes, cupones ≥ 20.000 M) en D+1..D+5.
- Descriptivo: cada capa por separado; MOVE «deterioro confirmado» (subiendo sin refugio y con fails o SRF) frente a MOVE subiendo solo y frente a no subiendo; MOVE subiendo con refugio; lo mismo con P-065; y en días sin presión, si una capa confirmando adelanta que aparezca presión en D+1..D+5.
- Potencia: unos 80 días de presión agrupados en pocos episodios; se da el número de episodios y se dice si no alcanza.
- Límite declarado: el canal lento de Howell (MOVE adelanta ~5 meses al multiplicador de colateral) no se puede contrastar con datos diarios de 3 años; no se mide aquí.
