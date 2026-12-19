# Cómo calcula v6.9 las probabilidades y la base

Fuente: `sistema/motor/motor.py` del proyecto REPORTES POR PARTES (METODO = "v6.9"). Las constantes y las fórmulas se han copiado del código. El método está congelado desde el 18-nov-2026 (`sistema/config-vigente.md`).

## 1. Quién decide qué
- **El analista** (Parte 3, modelo de lenguaje) decide qué factores aplican, con su dato y su fecha. Solo puede usar identificadores del catálogo.
- **El motor** decide cuánto vale cada factor y aplica la regla de grupo, los topes, el modo tensión, la fórmula, la mezcla con la base, el techo, el suelo del neutral y el redondeo.
- Algunos días el analista sobrescribió a mano lo que daba el motor: 4-nov, 6-nov, 9-dic y 10-dic. Están en la columna `motor_antes_ajuste`.

## 2. Catálogo de factores y puntos
**Fondo de la semana** (id: grupo, lado, puntos en modo normal)
- liquidez: `gli_contraccion_acelerada` off 1 · `gli_expansion_acelerada` on 1. Solo cuentan con una captura del GLI hecha por el usuario (P-003).
- funding: `sofr_ge_iorb` off 1 · `gc_ge_iorb` off 1 · `srf_material` off 1 · `fails_subiendo_sobre_media` off 0,5 · `xeurbi_le_m5_ampliando3` off 0,5 · `sofr_le_iorb_m5_gc_estable` on 1.
- tipos: `move_110_135` off 1 · `move_80_110_subiendo10` off 0,5 · `move_lt_80` on 1 · `move_gt_135` off 3 (solo en modo tensión) · `fedwatch_hawkish` off 1 · `fedwatch_dovish_credito_ampliando` off 1 · `fedwatch_dovish_credito_estable` on 1.
- crédito: `hy_ge_15` off 1 · `hy_5_15` off 0,5 · `ccc_ge_40` off 1 · `tension_bancaria` off 1 · `hy_le_m10` on 1. Este último no puntúa si la rentabilidad del HY sube (P-037).

**Dispersión del día** (suma lo mismo a on y a off)
- Subastas: `sub_10y_30y` 2 · `sub_20y` 1,5 · `sub_5y_7y` 1 · `tips_10y_mas` 1 · `sub_2y_3y` 0,5 · `tips_5y` 0,5. Si hay varias el mismo día, la mayor cuenta entera y el resto a la mitad.
- Datos y eventos: `settle_cupones_nnc10` 0,5 · `macro1` 2 (CPI, empleo, FOMC, PCE) · `macro2` 1 (PPI, ventas, ISM, JOLTS, PIB, actas, bancos) · `megacaps` 1 (máximo 1 por día) · `qra` 1 · `oferta_acciones` 1 (máximo 1 por día).

**Dirección del día** (lado, puntos, condición)
- `settle_neto_absorcion20` off 2: exige presión de funding o sensibilidad a settlements.
- `settle_neto_inyeccion20` on 1: siempre.
- `fin_mes` off 1 · `fin_trimestre` off 2 · `tax_date` off 1: solo con presión de funding.
- `buyback_liquidez` on 1.
- `subasta_cupon_condiciones_2de3` off 1: exige 2 de 3 entre previas flojas, MOVE y FedWatch hawkish. Con MOVE, si cinco sesiones antes estaba por debajo de 100 basta con llegar a 100; si ya estaba en 100 o más, hace falta 110.
- `tips_condiciones` off 0,5: exige MOVE y FedWatch hawkish.
- `actas_repricing_hawkish` off 1 si el 2Y sube ≥ 10 pb desde la reunión · `actas_repricing_dovish` on 2 si baja ≥ 10 pb.
- `dato_hawkish` off 1 · `dato_dovish` on 1 · `subasta_floja_settlement` off 1 · `subasta_solida_settlement` on 1. Estas cuatro solo se usan en las reglas intrasemanales.

## 3. Reglas del día
- **Catalizador de caja (P-021).** `sofr_ge_iorb` y `gc_ge_iorb` solo cuentan los días con un catalizador de caja: `settle_neto_absorcion20`, `fin_mes`, `fin_trimestre` o `tax_date`.
- **Festivo de bonos (P-022).** Si los bonos cierran, el fondo es 0 y el día se queda en la base.
- **Regla de grupo.** Dentro de cada grupo y lado, el factor de más puntos cuenta entero y el resto a la mitad.
- **Topes en modo normal:** 1 por grupo, 2 en el lado off y 2 en el lado on.
- **Topes en modo tensión:** 4 por grupo, 6 en el lado off y 2 en el lado on. Además, los factores de funding valen el doble.
- **Modo tensión.** Se activa con presión de funding confirmada más al menos una segunda capa en el fondo (P-012): `move_110_135`, `move_gt_135`, `hy_ge_15`, `ccc_ge_40`, `fails_subiendo_sobre_media`, `xeurbi_le_m5_ampliando3`, `srf_material` o `tension_bancaria`. También se activa por MOVE.
- **Puntos del día.** pts_off = dispersión + dirección off + fondo off. pts_on = dispersión + dirección on + fondo on.

## 4. Fórmula
Con la base b = (on, neu, off) en tanto por uno:
- S_off = ln(b_off / b_neu) + 0,2·pts_off
- S_on = ln(b_on / b_neu) + 0,2·pts_on
- modelo = (e^S_on, 1, e^S_off) / (1 + e^S_on + e^S_off)
- mezcla = w·modelo + (1 − w)·base. El peso w depende de la confianza y del modo:

| Confianza | w en modo normal | w en modo tensión |
|---|---|---|
| alta | 0,60 | 0,80 |
| media | 0,50 | 0,70 |
| baja | 0,40 | 0,60 |

- **Confianza baja** si el día tiene un evento sin verificar o solo con fuente SECONDARY (P-008).
- **Techo (solo en modo normal).** Si on u off pasa de 0,60, el exceso se suma al neutral.
- **Redondeo.** on y off se redondean a puntos enteros (paso 1, P-014) y neutral = 100 − on − off.
- **Suelo del neutral (solo en modo normal).** Mientras el neutral quede por debajo de 20, se resta 1 al lado mayor.
- **Empates (P-014).** Si on = off pero la mezcla inclina hacia un lado, ese lado gana 1 punto y el otro pierde 1.

## 5. Base
- Recalibración: base_k = (N_k + 10·prior_k) / (N + 10), con prior 30/40/30 y peso de 10 sesiones.
- N_k acumula la semilla (19 sesiones, on 3, neu 11, off 5) más el `recuento` de cada semana registrada. Los días «nc» no entran.
- on y off se redondean a múltiplos de 5 y neutral = 100 − on − off. Desde P-013 se recalibra cada semana.
- Bases usadas: 25/50/25 (cortes del 31-oct, 7-nov, 14-nov y 22-nov) · 20/60/20 (29-nov) · 25/55/20 (6-dic y 13-dic).
- `base_vigente` en el historial: 20/60/20, con fecha de recalibración el 13-dic.
- Aviso: la semana del 13-dic se emitió con 25/55/20, aunque el historial ya guardaba 20/60/20 tras recalibrar. No consta por qué.

## 6. Evaluación (REV)
- **Cesta (P-026).** Para cada activo, z = signo·x/σ, recortado a ±3. La σ es la de 20 sesiones o, si falta, la de respaldo:

| Canal | Activos (σ de respaldo) |
|---|---|
| renta_variable | rut 1,4 · rsp 0,9 (sin RSP, S&P) · ndx 1,3 |
| crédito | hy 5 pb · ccc 15 pb (signo −) |
| tipos_colateral | move 4 % (signo −) |
| dólar_carry | dxy 0,4 (signo −) · audjpy 0,7 · usdjpy 0,5 |
| refugio | vix 6 % (signo −) · oro_cobre 1,2 (signo −) |

  - La nota del canal es la media de sus activos y la nota del día es la media de los canales.
  - **Día fuerte (on u off):** |nota| ≥ 0,75 y al menos 3 canales con |canal| ≥ 0,25 del mismo lado.
  - **Neutral:** el resto. Es lateral alcista si la nota ≥ +0,25, lateral bajista si ≤ −0,25 y lateral plano entre medias.
  - **nc:** sin crédito o con menos de 3 canales. Desde P-038 se da una lectura provisional que no puntúa.
- **Brier.** Σ(p − o)², comparado con la base y con 30/40/30.
- **Tramo.** Se toma de la cesta. Solo si la cesta no trae tramo se usa el S&P (≥ ±0,25 %), que es lo que dice el texto de la nota.
- **Dirección.** Lado = on si on > off; off si off > on; eq si son iguales.
- **Pistas.** Nasdaq ±0,7 %, Russell ±0,8 % y AUD/JPY ±0,3 %, con las mismas probabilidades emitidas.
- **Funding (P-065).** Un día es tenso si SOFR − IORB ≥ +5 pb o si sube ≥ +2 pb en el día. La tensión prevista es el catalizador de caja o la ventana de presión. La transmisión es el número de días tensos que acaban off en la cesta.
- **Capas.** Se compara la señal de la semana anterior con la medida sobre REV. Acierto = la misma lectura; a medias = una de las dos es MIXTA; fallo = lecturas opuestas.
