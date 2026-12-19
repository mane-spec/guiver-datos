# Preregistro: ronda amplia sobre la transmisión de la tensión (19-dic-2026, antes de bajar los datos nuevos)

Mario pidió una búsqueda muy amplia en internet y probar lo que salga. Seis agentes buscaron (literatura, opciones, indicadores de profesionales, fuentes de datos, qué cancela la tensión, crítica). Resumen en LEEME. Reglas que se mantienen: no se saltan bloqueos ni se finge ser un navegador; las fuentes nuevas son oficiales (OFR, NY Fed, FRED, Tesoro) y Cboe.

Pista de partida (sentido ya fijado): en día tenso, la bolsa cae más de D a D+2 cuando el VIX/VIX3M de la víspera está por debajo de su mediana de 250 sesiones.

## A. Comprobaciones de la pista con los datos ya bajados (pasa o no pasa)

La pista sigue viva solo si pasa A1, A2 y A3.
- A1 Rebote: logística de «bolsa D a D+2 negativa» sobre tenso, tranquilo, tenso × tranquilo, rendimiento de la bolsa de D−5 a D−1 y log VIX de D−1. Pasa si la interacción sigue positiva con p < 0,10 (bootstrap por bloques).
- A2 Episodios: solo el primer día de cada episodio (días tensos separados por más de 5 sesiones). Pasa si la diferencia tranquilo − nervioso sigue siendo ≥ +9 puntos (la mitad de la observada) y también quitando abril de 2025 y quitando cada año por turno (mismo signo en todos).
- A3 Ventana limpia: solo D+1 a D+2. Pasa si la diferencia de diferencias sigue con el mismo signo y p < 0,10.
- Informativas: umbral fijo VIX/VIX3M < 0,90 frente a > 1,00; mediana de 125 y 500 sesiones; fin o inicio de mes (±2 sesiones) frente al resto; rendimiento medio además del porcentaje; placebo de 1.000 sorteos de 174 días falsos con la misma distribución por año y por día del mes.

## B. Réplica hacia atrás (la prueba que confirma), datos nuevos: IOER de FRED

- Muestra: abr-2018 a jul-2021, nunca mirada. Día tenso = SOFR − IOER ≥ +5 pb o sube ≥ +2 pb.
- Hipótesis (α 0,05, una cola, sentido fijado): en días tensos, más caídas de bolsa de D a D+2 con opciones tranquilas que con nerviosas, y la diferencia de diferencias frente a los días de calma es positiva. Se informa con y sin marzo–abril de 2020.
- Si no se replica, la pista se anota como «solo 2021–26» y no entra en el método.

## C. Variables nuevas para la transmisión (α 0,025 cada una, una cola; días tensos P-065, jul-2021 a dic-2026)

- C1 Tensión fuera de calendario: días tensos que no son fin o inicio de mes ni liquidación de cupones ≥ 20.000 M (hasta oct-2026) → más caídas de D a D+2 que la tensión de calendario. Viene de la Fed (Perli 2026: la presión en fechas señaladas es benigna).
- C2 Fricción de balance de dealers: GCF − triparty (OFR) de la víspera por encima de su mediana de 250 sesiones → más caídas. Viene de la nota FEDS de ago-2026 y del OFR WP 25-05.
- C3 Subíndice Funding del OFR FSI de la víspera por encima de su mediana de 250 sesiones → más caídas.
- Resultado secundario en las tres: el diferencial HY (BAMLH0A0HYM2) se amplía en 5 sesiones.
- Descriptivo, sin contraste (pocos casos): qué pasa en los 3 días siguientes a cada actuación de la Fed de la cronología (fin del QT, compras de reservas, cambios del SRF) dentro de episodios tensos.

Van unas 155 pruebas en el proyecto; todo lo que pase aquí va al registro en vivo, no al informe.
