#!/usr/bin/env python3
"""
Motor determinista del sistema de liquidez global (método de probabilidades v6).

El modelo de lenguaje decide QUÉ factores aplican (con su dato y fecha) y este
código decide CUÁNTO valen, aplica regla de grupo, topes, modo tensión, fórmula,
mezcla con la base, techo, suelo del neutral y redondeo. Así el cálculo es
idéntico cada semana y el simulador puede reproducirlo.

Uso:
  python3 motor.py selftest
  python3 motor.py prob     <datos3.json>                 # añade "resultado" a datos3.json
  python3 motor.py gli      <gli_input.json> <obj_lunes>  # imprime/guarda tabla GLI proxy G3
  python3 motor.py evaluar  <datos3.json> <datos3_semana_anterior.json>
  python3 motor.py base     <historial.json>              # recalibración (cada 8 semanas)
  python3 motor.py fechas   <AAAA-MM-DD>                  # CORTE -> REV, OBJ, COMP
  python3 motor.py episodios <carpeta> <historial.json> [salida.json]  # funding: subidas, sensibilidad, capa cash
  python3 motor.py neto      <datos2.json> [REV|OBJ]       # flujo neto por día (Σ NNC − buybacks), P-004
  python3 motor.py estado    init|siguiente|hecho|fallo|latido|candado|reanudar|minimo <estado.json> …
  python3 motor.py resumen1  <datos1.json>                # texto de {DATOS1_RESUMEN} para la Parte 2
  python3 motor.py validar   <parte> <carpeta> <marcadores.json>
  python3 motor.py validar_final <carpeta> <marcadores.json>      # documento final de la semana
  python3 motor.py registrar <historial.json> <carpeta> [evaluacion.json]
  python3 motor.py aprender  <historial.json> [salida.json]  # aciertos de dirección, calibración y pesos aprendidos (P-020)
  python3 motor.py rellenar  <plantilla.md> <valores.json> <salida.md>
"""
import json, math, re, sys, datetime as dt
from collections import defaultdict

METODO = "v6.9"   # v6.9.1 (20-dic-2026, correcciones sin cambiar probabilidades: evaluar con lo publicado, P-065 en el repo, aprendizaje sin excluir días por causa, factores del día) · + P-038 (evaluación provisional sin crédito, no puntúa) · v6.8 + P-037 (HY: el estrechamiento solo cuenta si baja la rentabilidad total) · v6.6 + P-035 (día de actas del FOMC: repricing del 2Y desde la reunión) · v6.5 + P-008 (evento de calendario solo SECONDARY → día en confianza baja) + P-017 (escenario del neto en el borde de 20 bn) · v6.4 + P-030 (el motor evalúa las condiciones de las subastas; MOVE ≥ 100 si venía de < 100, ≥ 110 si ya estaba en ≥ 100) · v6.3 + P-021 (funding solo con catalizador) + P-022 (festivo de bonos = base) · aprendizaje A1 (P-020) solo evalúa y propone; no cambia probabilidades · v6.2 + tensión con 2.ª capa (P-012) + base semanal (P-013) + probabilidades exactas sin empates (P-014)
BASE_INICIAL = (20, 50, 30)          # on / neutral / off (%)
PRIOR = (30, 40, 30)
PESO_PRIOR_SESIONES = 10
SEMANAS_RECALIBRACION = 1          # P-013: la base se recalibra cada semana (misma fórmula, prior con peso 10)
PASO = 1                           # P-014: probabilidades exactas (puntos enteros); el autotest del v6 usa paso 5
# P-012: el modo tensión por funding exige además una de estas capas confirmando estrés con dato actual
CONFIRMA_TENSION = ("move_110_135", "move_gt_135", "hy_ge_15", "ccc_ge_40", "fails_subiendo_sobre_media",
                    "xeurbi_le_m5_ampliando3", "srf_material", "tension_bancaria")

# ---------------------------------------------------------------- catálogos v6
# Fondo de la semana: id -> (grupo, lado, puntos normal)
FONDO = {
    # Liquidez global: solo con captura del usuario y confluencia dirección + aceleración (P-003)
    "gli_contraccion_acelerada":          ("liquidez", "off", 1.0),
    "gli_expansion_acelerada":            ("liquidez", "on",  1.0),
    # Funding
    "sofr_ge_iorb":                       ("funding", "off", 1.0),
    "gc_ge_iorb":                         ("funding", "off", 1.0),
    "srf_material":                       ("funding", "off", 1.0),
    "fails_subiendo_sobre_media":         ("funding", "off", 0.5),
    "xeurbi_le_m5_ampliando3":            ("funding", "off", 0.5),
    "sofr_le_iorb_m5_gc_estable":         ("funding", "on",  1.0),
    # Tipos y duration
    "move_110_135":                       ("tipos", "off", 1.0),
    "move_80_110_subiendo10":             ("tipos", "off", 0.5),
    "move_lt_80":                         ("tipos", "on",  1.0),
    "move_gt_135":                        ("tipos", "off", 3.0),   # solo existe en modo tensión
    "fedwatch_hawkish":                   ("tipos", "off", 1.0),
    "fedwatch_dovish_credito_ampliando":  ("tipos", "off", 1.0),
    "fedwatch_dovish_credito_estable":    ("tipos", "on",  1.0),
    # Crédito y banca
    "hy_ge_15":                           ("credito", "off", 1.0),
    "hy_5_15":                            ("credito", "off", 0.5),
    "ccc_ge_40":                          ("credito", "off", 1.0),
    "tension_bancaria":                   ("credito", "off", 1.0),
    "hy_le_m10":                          ("credito", "on",  1.0),
}

# Dispersión del día (suma a los dos lados): id -> (puntos, es_subasta_cupon)
DISPERSION = {
    "sub_10y_30y":          (2.0, True),
    "sub_20y":              (1.5, True),
    "sub_5y_7y":            (1.0, True),
    "tips_10y_mas":         (1.0, True),
    "sub_2y_3y":            (0.5, True),
    "tips_5y":              (0.5, True),
    "settle_cupones_nnc10": (0.5, False),
    "macro1":               (2.0, False),   # CPI, Employment Situation, decisión FOMC, PCE
    "macro2":               (1.0, False),   # PPI, ventas minoristas, ISM, JOLTS, PIB, actas FOMC, earnings 6 grandes bancos
    "megacaps":             (1.0, False),   # máximo 1 por día en total
    "qra":                  (1.0, False),   # anuncio de refinanciación trimestral (Policy Statement), solo ese día (P-002)
    "oferta_acciones":      (1.0, False),   # P-036: oferta de acciones ≥ 10 bn USD (IPO o colocación), día de fijación de precio o primer día de cotización; máx. 1 por día
}

# Dirección del día: id -> (lado, puntos, condición)
#   condición: None = siempre · "funding" = presión de funding confirmada
#              "funding_o_sensible" = presión confirmada O sensibilidad a settlements demostrada (P-004)
DIRECCION = {
    "subasta_cupon_condiciones_2de3": ("off", 1.0, "subasta_2de3"),   # P-030: 2 de 3 (previas flojas / MOVE / FedWatch hawkish), lo evalúa el motor
    "tips_condiciones":               ("off", 0.5, "tips_move_hawkish"),  # P-030: MOVE y FedWatch hawkish, lo evalúa el motor
    # P-004: el flujo se mide en NETO del día (NNC de todas las familias − buybacks que liquidan)
    "settle_neto_absorcion20":        ("off", 2.0, "funding_o_sensible"),  # absorción neta ≥ +20 bn
    "settle_neto_inyeccion20":        ("on",  1.0, None),                   # inyección neta (pay down) ≥ 20 bn
    "fin_mes":                        ("off", 1.0, "funding"),
    "fin_trimestre":                  ("off", 2.0, "funding"),
    "tax_date":                       ("off", 1.0, "funding"),
    "buyback_liquidez":               ("on",  1.0, None),
    # actualización intrasemanal (simulador y reglas; la Parte 3 no la incluye ex ante)
    "subasta_floja_settlement":       ("off", 1.0, None),
    "subasta_solida_settlement":      ("on",  1.0, None),
    # P-035: día de actas del FOMC. Repricing del 2Y entre el cierre del día de la decisión y el último cierre antes de las actas
    # (estudio 2016–2026, 85 actas): ≥ +10 pb → S&P off 32 % (base 21 %); ≤ −10 pb → S&P on 46 % y Nasdaq on 60 % (base 29 %)
    "actas_repricing_hawkish":        ("off", 1.0, "actas_hawkish"),
    "actas_repricing_dovish":         ("on",  2.0, "actas_dovish"),
    "dato_hawkish":                   ("off", 1.0, None),   # P-005: dato de EE. UU. que sube las expectativas de tipos
    "dato_dovish":                    ("on",  1.0, None),   # P-005: dato que las baja, con crédito estable
}
UMBRAL_NETO_BN = 20.0

PESOS = {  # (normal, tensión)
    "alta":  (0.60, 0.80),
    "media": (0.50, 0.70),
    "baja":  (0.40, 0.60),
}

# ---------------------------------------------------------------- utilidades
def r5(x):
    return int(math.floor(x / 5.0 + 0.5) * 5)

def redondea(x, paso=PASO):
    return int(math.floor(x / paso + 0.5) * paso)

def regla_grupo(valores, tope):
    """El factor de más puntos cuenta entero, los demás a la mitad; tope por grupo."""
    if not valores:
        return 0.0
    v = sorted(valores, reverse=True)
    return min(v[0] + 0.5 * sum(v[1:]), tope)

# ---------------------------------------------------------------- fondo
def puntos_fondo(fondo_ids, por_funding, por_move):
    tension = por_funding or por_move
    tope_grupo = 4.0 if tension else 1.0
    tope_off = 6.0 if tension else 2.0
    tope_on = 2.0
    grupos = defaultdict(list)
    traza, avisos = [], []
    for item in fondo_ids:
        fid = item["id"] if isinstance(item, dict) else item
        if fid not in FONDO:
            avisos.append(f"factor de fondo desconocido: {fid} (ignorado)")
            continue
        grupo, lado, pts = FONDO[fid]
        # P-037: el HY solo «mejora» si baja el coste total de financiarse; si el OAS estrecha porque los Treasuries suben más, 0 puntos
        if fid == "hy_le_m10" and isinstance(item, dict) and item.get("rent_delta_pb") is not None and item["rent_delta_pb"] > 0:
            avisos.append(f'hy_le_m10 sin puntos: el OAS estrecha pero la rentabilidad del HY sube {item["rent_delta_pb"]:+.0f} pb (P-037, estrechamiento malo)')
            traza.append({"id": fid, "grupo": grupo, "lado": lado, "pts": 0.0, "nota": "estrechamiento malo (P-037)"})
            continue
        if fid == "move_gt_135" and not tension:
            avisos.append("move_gt_135 sin modo tensión: incoherente (MOVE>135 activa tensión)")
        if grupo == "funding" and por_funding:
            pts *= 2.0
        grupos[(grupo, lado)].append(pts)
        traza.append({"id": fid, "grupo": grupo, "lado": lado, "pts": pts})
    lado_tot = {"off": 0.0, "on": 0.0}
    por_grupo = {}
    for (grupo, lado), vals in grupos.items():
        g = regla_grupo(vals, tope_grupo)
        por_grupo[f"{grupo}/{lado}"] = g
        lado_tot[lado] += g
    off = min(lado_tot["off"], tope_off)
    on = min(lado_tot["on"], tope_on)
    return {"off": off, "on": on, "por_grupo": por_grupo, "traza": traza,
            "topes": {"grupo": tope_grupo, "off": tope_off, "on": tope_on},
            "antes_de_tope": lado_tot, "avisos": avisos}

# ---------------------------------------------------------------- día
# P-030 (versión del usuario, 2026-11-15): condición de MOVE de las subastas. Referencia = cierre de cinco sesiones antes.
# Si venía de < 100, basta con llegar a 100; si ya estaba en 100 o más, hace falta 110.
MOVE_UMBRAL_BAJO, MOVE_UMBRAL_ALTO = 100.0, 110.0
ACTAS_UMBRAL_PB = 10.0   # P-035: |Δ2Y| desde la reunión para que el día de actas tenga dirección

def condicion_move(series):
    s = [x for x in (series or {}).get("move", []) if x.get("valor") is not None]
    if len(s) < 6: return {"ok": False, "nota": "MOVE sin 6 cierres: condición no confirmada"}
    ult, ref = s[-1], s[-6]
    umbral = MOVE_UMBRAL_BAJO if ref["valor"] < MOVE_UMBRAL_BAJO else MOVE_UMBRAL_ALTO
    return {"ok": ult["valor"] >= umbral, "valor": ult["valor"], "fecha": ult["fecha"], "ref": ref["valor"],
            "ref_fecha": ref["fecha"], "umbral": umbral}

def contexto_subastas(d3):
    ids = {f["id"] if isinstance(f, dict) else f for f in d3.get("fondo", [])}
    return {"move": condicion_move(d3.get("series")), "hawkish": "fedwatch_hawkish" in ids}

def _cond_subasta(cond, e, ctx):
    """P-030: devuelve (cumple, detalle) para las condiciones de subasta, con los datos de datos3."""
    ctx = ctx or {}
    mv = (ctx.get("move") or {}).get("ok", False)
    hk = bool(ctx.get("hawkish"))
    pf = bool(e.get("previas_flojas")) if isinstance(e, dict) else False
    det = {"previas_flojas": pf, "move": mv, "fedwatch_hawkish": hk, "umbral_move": (ctx.get("move") or {}).get("umbral")}
    if cond == "subasta_2de3": return (pf + mv + hk) >= 2, det
    return mv and hk, det

def _cumple(cond, por_funding, sensible):
    if cond is None: return True
    if cond == "funding": return por_funding
    return por_funding or sensible

def puntos_dia(dia, por_funding, sensible=False, ctx=None):
    avisos = []
    sub, otros, mega, oferta = [], 0.0, 0.0, 0.0
    for e in dia.get("dispersion", []):
        eid = e["id"] if isinstance(e, dict) else e
        if eid not in DISPERSION:
            avisos.append(f"dispersión desconocida: {eid}")
            continue
        pts, es_sub = DISPERSION[eid]
        if eid == "megacaps":
            mega = 1.0
        elif eid == "oferta_acciones":
            oferta = 1.0
        elif es_sub:
            sub.append(pts)
        else:
            otros += pts
    sub_tot = regla_grupo(sub, 99) if sub else 0.0  # 2 subastas: la mayor entera, la otra a la mitad
    disp = sub_tot + otros + mega + oferta
    d_off = d_on = 0.0
    traza = []
    for e in dia.get("direccion", []):
        eid = e["id"] if isinstance(e, dict) else e
        if eid not in DIRECCION:
            avisos.append(f"dirección desconocida: {eid}")
            continue
        lado, pts, cond = DIRECCION[eid]
        if cond in ("actas_hawkish", "actas_dovish"):   # P-035
            d2 = e.get("d2y_pb") if isinstance(e, dict) else None
            ok = d2 is not None and (d2 >= ACTAS_UMBRAL_PB if cond == "actas_hawkish" else d2 <= -ACTAS_UMBRAL_PB)
            if not ok:
                traza.append({"id": eid, "pts": 0.0, "nota": f"Δ2Y desde la reunión {d2} pb: no llega a ±{ACTAS_UMBRAL_PB:.0f} pb (P-035)"})
                continue
            if lado == "off": d_off += pts
            else: d_on += pts
            traza.append({"id": eid, "lado": lado, "pts": pts, "d2y_pb": d2})
            continue
        if cond in ("subasta_2de3", "tips_move_hawkish"):
            ok, det = _cond_subasta(cond, e, ctx)
            if not ok:
                traza.append({"id": eid, "pts": 0.0, "nota": "condiciones de subasta no cumplidas: 0 (P-030)", "condiciones": det})
                continue
            if lado == "off": d_off += pts
            else: d_on += pts
            traza.append({"id": eid, "lado": lado, "pts": pts, "condiciones": det})
            continue
        if not _cumple(cond, por_funding, sensible):
            nota = "sin presión de funding confirmada: 0" if cond == "funding" else "sin presión de funding ni sensibilidad a settlements: 0"
            traza.append({"id": eid, "pts": 0.0, "nota": nota})
            continue
        if lado == "off":
            d_off += pts
        else:
            d_on += pts
        traza.append({"id": eid, "lado": lado, "pts": pts})
    return disp, d_off, d_on, traza, avisos

# ---------------------------------------------------------------- fórmula
def probabilidades(pts_off, pts_on, tension, confianza="alta", base=BASE_INICIAL, paso=PASO):
    bon, bneu, boff = [b / 100.0 for b in base]
    s_off = math.log(boff / bneu) + 0.2 * pts_off
    s_on = math.log(bon / bneu) + 0.2 * pts_on
    den = 1 + math.exp(s_on) + math.exp(s_off)
    modelo = (math.exp(s_on) / den, 1 / den, math.exp(s_off) / den)
    w = PESOS[confianza][1 if tension else 0]
    mezcla = [w * modelo[i] + (1 - w) * b for i, b in enumerate((bon, bneu, boff))]
    techo = False
    if not tension:
        for i in (0, 2):
            if mezcla[i] > 0.60:
                mezcla[1] += mezcla[i] - 0.60
                mezcla[i] = 0.60
                techo = True
    on, off = redondea(mezcla[0] * 100, paso), redondea(mezcla[2] * 100, paso)
    neu = 100 - on - off
    suelo = False
    if not tension:
        while neu < 20:
            if off >= on: off -= paso
            else: on -= paso
            neu = 100 - on - off
            suelo = True
    # P-014: nunca on = off si el cálculo sin redondear inclina hacia un lado (el que va por delante gana un paso)
    empate = False
    if on == off:
        if mezcla[0] > mezcla[2] + 1e-9: on += paso; off -= paso
        elif mezcla[2] > mezcla[0] + 1e-9: off += paso; on -= paso
        else: empate = True
    return {"on": on, "neu": neu, "off": off, "empate_sin_direccion": empate,
            "S_off": round(s_off, 4), "S_on": round(s_on, 4),
            "modelo": [round(x * 100, 2) for x in modelo],
            "peso_modelo": w, "mezcla": [round(x * 100, 2) for x in mezcla],
            "techo": techo, "suelo_neutral": suelo}

GLI_IDS = ("gli_contraccion_acelerada", "gli_expansion_acelerada")

def filtrar_gli(d3):
    """P-003: el GLI solo puntúa con la captura del usuario. Devuelve (fondo_limpio, descartados)."""
    fuente = (d3.get("gli") or {}).get("puntua", {}).get("fuente")
    fondo, fuera = [], []
    for f in d3.get("fondo", []):
        fid = f["id"] if isinstance(f, dict) else f
        if fid in GLI_IDS and fuente != "captura":
            fuera.append(f)
        else:
            fondo.append(f)
    return fondo, fuera

# P-021: la presión de funding solo inclina el día que tiene un catalizador de caja (absorción neta, fin de mes,
# fin de trimestre o tax date). P-022: en un festivo de bonos (renta variable abierta) no hay catalizador ni dato de
# crédito: el día se queda en la base.
FUNDING_CON_CATALIZADOR = ("sofr_ge_iorb", "gc_ge_iorb")
CATALIZADORES_CAJA = ("settle_neto_absorcion20", "fin_mes", "fin_trimestre", "tax_date")

def fondo_del_dia(fondo, dia):
    ids = [f["id"] if isinstance(f, dict) else f for f in fondo]
    if dia.get("bonos_abierto") is False:
        return [], "festivo de bonos: sin catalizador ni dato de crédito, el día se queda en la base (P-022)"
    dir_ids = {e["id"] if isinstance(e, dict) else e for e in dia.get("direccion", [])}
    if dir_ids & set(CATALIZADORES_CAJA):
        return ids, "con catalizador de caja: cuenta todo el fondo"
    fuera = [i for i in ids if i in FUNDING_CON_CATALIZADOR]
    return [i for i in ids if i not in FUNDING_CON_CATALIZADOR], ("sin catalizador de caja: la presión de funding no inclina este día (P-021)" if fuera else "")

EVENTOS_CALENDARIO = ("macro1", "macro2", "megacaps", "qra", "oferta_acciones")

def eventos_secundarios(dia):
    """P-006/P-008: eventos de calendario que puntúan y solo tienen fuente SECONDARY (sin IR ni calendario oficial)."""
    out = []
    for e in dia.get("dispersion", []):
        if isinstance(e, dict) and e.get("id") in EVENTOS_CALENDARIO and "SECONDARY" in str(e.get("estado", "")).upper():
            out.append(e["id"])
    return out

def escenarios_borde(d3, margen=5.0):
    """P-017: si un día puntúa por neto ≥ 20 bn (o ≤ −20) con cifra SECONDARY/ESTIMATED a menos de `margen` del umbral,
    probabilidad del día sin ese factor (el escenario en que el neto real quede al otro lado del umbral)."""
    out = {}
    for dia in d3.get("dias", []):
        for e in dia.get("direccion", []):
            if not isinstance(e, dict) or e.get("id") not in ("settle_neto_absorcion20", "settle_neto_inyeccion20"): continue
            n, est = e.get("neto_bn"), str(e.get("estado", "")).upper()
            if n is None or not ("SECONDARY" in est or "ESTIMATED" in est) or abs(abs(n) - UMBRAL_NETO_BN) >= margen: continue
            alt = json.loads(json.dumps(d3))
            for d in alt["dias"]:
                if d.get("fecha") == dia.get("fecha"):
                    d["direccion"] = [x for x in d.get("direccion", []) if (x.get("id") if isinstance(x, dict) else x) != e["id"]]
            p = next((x["prob"] for x in calcular(alt)["dias"] if x["fecha"] == dia.get("fecha")), None)
            out[dia.get("fecha")] = {"id": e["id"], "neto_bn": n, "estado": e.get("estado"), "sin_factor": p}
    return out

# ---------------------------------------------------------------- v6.10: la liquidez no inclina el día (22-dic-2026; contagio en sombra)
# Se añade sobre la v6.9.1, que se sigue calculando y guardando en dias[].prob_v691. Tres pasos:
#  1) los puntos de liquidez (funding, absorción neta, fin de mes o trimestre, tax date) dejan de empujar a off por sí solos;
#  2) el reparto on/off se encoge a la mitad hacia el histórico (54 % on);
#  3) EN SOMBRA, sin publicar (sí del usuario, 22-dic-2026): la liquidez vuelve como contagio en las 3 sesiones siguientes a la tensión;
#     va aparte en dias[].prob_v610_contagio y se evalúa al lado. Se midió con la etiqueta de los estudios, del 11-dic-2025 al 23-oct-2026
#     (51 días: 53 % off frente al 45 %). Si el último SRF es ≥ 5 bn, la Fed la está absorbiendo y no empuja a off (pocos casos).
# Con la cesta del informe (P-026) el contagio no mejora: 53 semanas hasta el 18-dic-2026, Brier de lado 0,254 sin él y 0,256 con él
# (moneda 0,250); 2024-25, 0,254 y 0,256. La v6.10 no prevé el lado: corrige el exceso de off.
V610 = "v6.10"
FECHA_V610 = "2026-12-31"      # cortes anteriores se repiten con la v6.9.1
V610_ENCOGE, V610_OFF_HISTORICO = 0.5, 0.46
V610_CONTAGIO, V610_ABSORBE, V610_SRF_BN = 0.235, -0.061, 5.0
V610_FONDO_FUERA = tuple(k for k, v in FONDO.items() if v[0] == "funding")
V610_DIA_FUERA = ("settle_neto_absorcion20", "fin_mes", "fin_trimestre", "tax_date")

def _sin_liquidez(d3):
    i_ = lambda x: x["id"] if isinstance(x, dict) else x
    return {**d3, "fondo": [f for f in d3.get("fondo", []) if i_(f) not in V610_FONDO_FUERA],
            "modo_tension": {**(d3.get("modo_tension") or {}), "por_funding": False, "forzar": False},
            "dias": [{**d, "direccion": [e for e in d.get("direccion", []) if i_(e) not in V610_DIA_FUERA]} for d in d3.get("dias", [])]}

def _reparto_v610(p, empuje):
    """Mismo total de días con movimiento; cambia cuánto va a on y cuánto a off."""
    m = p["on"] + p["off"]
    if m <= 0 or p["on"] <= 0 or p["off"] <= 0: return p
    h = math.log(V610_OFF_HISTORICO / (1 - V610_OFF_HISTORICO))
    z = h + V610_ENCOGE * (math.log(p["off"] / p["on"]) - h) + empuje
    off = round(m / (1 + math.exp(-z)))
    return {"on": m - off, "neu": p["neu"], "off": off}

def calcular(d3):
    v610 = d3.get("probabilidades") == V610
    if v610: d3 = _sin_liquidez(d3)
    fondo_ok, gli_fuera = filtrar_gli(d3)
    if gli_fuera:
        d3 = {**d3, "fondo": fondo_ok}
    mt = d3.get("modo_tension", {})
    presion, por_move, forzar = bool(mt.get("por_funding")), bool(mt.get("por_move")), bool(mt.get("forzar"))
    ids_fondo = {f["id"] if isinstance(f, dict) else f for f in d3.get("fondo", [])}
    # P-012: la presión de funding (regla del usuario, sin cambios) sigue puntuando; el MODO tensión exige una 2.ª capa
    por_funding = presion and (forzar or bool(ids_fondo & set(CONFIRMA_TENSION)))
    tension = por_funding or por_move
    base = tuple(d3.get("base", BASE_INICIAL))
    conf_global = d3.get("confianza", "alta")
    fondo = puntos_fondo(d3.get("fondo", []), por_funding, por_move)
    fondo_items = {f["id"]: f for f in d3.get("fondo", []) if isinstance(f, dict) and "id" in f}
    out_dias, avisos = [], list(fondo["avisos"])
    cache_fondo = {}
    if presion and not por_funding:
        avisos.append("presión de funding confirmada sin segunda capa que confirme estrés: modo normal (P-012)")
    if gli_fuera:
        avisos.append("factor GLI descartado: solo puntúa con captura del usuario (P-003)")
    sensible = bool((d3.get("sensibilidad_settlement") or {}).get("activa"))
    ctx_sub = contexto_subastas(d3)
    for dia in d3.get("dias", []):
        disp, d_off, d_on, traza, av = puntos_dia(dia, presion, sensible, ctx_sub)
        avisos += [f'{dia.get("fecha")}: {a}' for a in av]
        conf = conf_global if dia.get("evento_verificado", True) else "baja"
        sec = eventos_secundarios(dia)   # P-006/P-008: evento de calendario verificado solo con fuente secundaria
        if sec:
            conf = "baja"
            avisos.append(f'{dia.get("fecha")}: evento con fuente solo secundaria ({", ".join(sec)}): el día pasa a confianza baja (P-008)')
        ids_dia, nota_fondo = fondo_del_dia(d3.get("fondo", []), dia)
        clave = tuple(sorted(ids_dia))
        if clave not in cache_fondo: cache_fondo[clave] = puntos_fondo([fondo_items.get(i, {"id": i}) for i in ids_dia], por_funding, por_move)   # P-037: conserva los campos del factor
        fd = cache_fondo[clave]
        p_off = disp + d_off + fd["off"]
        p_on = disp + d_on + fd["on"]
        pr = probabilidades(p_off, p_on, tension, conf, base)
        if v610: pr = {**pr, **_reparto_v610(pr, dia.get("empuje_contagio") or 0.0)}
        if pr["empate_sin_direccion"]:
            avisos.append(f'{dia.get("fecha")}: ' + ("los factores no inclinan el día a ningún lado: la diferencia entre on y off sale solo del reparto histórico; dilo así en el informe" if v610 else
                          "on = off sin ninguna inclinación en el cálculo: explicar en el informe por qué el día no tiene dirección"))
        if not tension and pr["off"] >= 55 and d_off == 0:
            avisos.append(f'{dia.get("fecha")}: risk-off ≥55 % sin tensión ni dirección del Paso 2: revisar puntos')
        out_dias.append({"fecha": dia.get("fecha"), "dia": dia.get("dia"),
                         "dispersion": disp, "dir_off": d_off, "dir_on": d_on,
                         "fondo_off": fd["off"], "fondo_on": fd["on"], "fondo_traza": fd["traza"], "fondo_nota": nota_fondo,
                         "pts_off": p_off, "pts_on": p_on,
                         "modo": "tensión" if tension else "normal",
                         "confianza": conf, "prob": {k: pr[k] for k in ("on", "neu", "off")},
                         "calculo": pr, "traza_direccion": traza})
    # resúmenes
    res = {"metodo": METODO, "motor_version": METODO, "base": list(base), "modo": "tensión" if tension else "normal",
           "presion_funding": presion, "tension_por_funding": por_funding,
           "sensibilidad_settlement": sensible, "condiciones_subasta": ctx_sub, "fondo": fondo, "dias": out_dias, "avisos": avisos}
    if out_dias:
        res["dia_mas_on"] = max(out_dias, key=lambda d: (d["prob"]["on"], -d["prob"]["off"]))["fecha"]
        res["dia_mas_off"] = max(out_dias, key=lambda d: (d["prob"]["off"], -d["prob"]["on"]))["fecha"]
        res["dia_mas_dispersion"] = min(out_dias, key=lambda d: d["prob"]["neu"])["fecha"]
    return res

def sensibilidad_tension(d3):
    """Probabilidades de cada día si se activara el modo tensión por funding."""
    alt = json.loads(json.dumps(d3))
    alt.setdefault("modo_tension", {})["por_funding"] = True
    alt["modo_tension"]["forzar"] = True     # hipótesis: tensión activada aunque falte la 2.ª capa
    ids = {f["id"] if isinstance(f, dict) else f for f in alt.get("fondo", [])}
    for fid in ("sofr_ge_iorb", "gc_ge_iorb"):
        if fid not in ids:
            alt["fondo"].append({"id": fid, "dato": "hipótesis de sensibilidad"})
    return {d["fecha"]: d["prob"] for d in calcular(alt)["dias"]}

def reglas_actualizacion(d3):
    """Reglas intrasemanales.
    - Subasta de cupón 5Y+: {subasta, fecha_subasta, dia_settlement} → probabilidad del día del settlement si sale floja o sólida.
    - Dato de EE. UU. (P-005): {tipo: "macro", evento, dia, consenso, anterior, hawkish_si, dovish_si} → probabilidad del día
      si el dato sale hawkish (sube expectativas de tipos) o dovish."""
    out = []
    for regla in d3.get("reglas_actualizacion", []):
        if regla.get("tipo") == "macro":
            dia_obj, casos = regla.get("dia"), (("hawkish", "dato_hawkish"), ("dovish", "dato_dovish"))
        else:
            dia_obj, casos = regla.get("dia_settlement"), (("floja", "subasta_floja_settlement"), ("solida", "subasta_solida_settlement"))
        res = {}
        for caso, fid in casos:
            alt = json.loads(json.dumps(d3))
            for dia in alt.get("dias", []):
                if dia.get("fecha") == dia_obj:
                    dia.setdefault("direccion", []).append({"id": fid})
            c = calcular(alt)
            res[caso] = next((d["prob"] for d in c["dias"] if d["fecha"] == dia_obj), None)
        out.append({**regla, **res})
    return out

# ---------------------------------------------------------------- evaluación REV
# ---------------------------------------------------------------- P-026: cesta por canales de liquidez
# Cada activo: (campo en evaluacion_rev.dias, signo de riesgo, σ diaria de respaldo si no hay historia de 20 sesiones).
CESTA = {
    "renta_variable": [("rut_pct", 1, 1.4), ("rsp_pct", 1, 0.9), ("ndx_pct", 1, 1.3)],
    "credito":        [("hy_pb", -1, 5.0), ("ccc_pb", -1, 15.0)],
    "tipos_colateral": [("move_pct", -1, 4.0)],
    "dolar_carry":    [("dxy_pct", -1, 0.4), ("audjpy_pct", 1, 0.7), ("usdjpy_pct", 1, 0.5)],
    "refugio":        [("vix_pct", -1, 6.0), ("oro_cobre_pct", -1, 1.2)],
}
CESTA_SUSTITUTOS = {"rsp_pct": "spx_pct"}      # sin RSP, el S&P 500 ocupa su sitio
CESTA_UMBRAL_FUERTE, CESTA_UMBRAL_CANAL, CESTA_MIN_CANALES = 0.75, 0.25, 3

def clasificar_cesta(d, sigmas=None, provisional=False):
    """Nota del día = media de canales (cada canal = media de z de sus activos, z = signo·x/σ, recortado a ±3).
    Fuerte si |nota| ≥ 0,75 y ≥ 3 canales apuntan igual (|canal| ≥ 0,25); lateral alcista/bajista si |nota| ≥ 0,25.
    Con menos de 3 canales con dato, o sin el canal de crédito: 'nc'."""
    sigmas = sigmas or {}
    canales, usados = {}, {}
    for c, activos in CESTA.items():
        zs = []
        for campo, sg, s0 in activos:
            x, cp = d.get(campo), campo
            if x is None and campo in CESTA_SUSTITUTOS: cp = CESTA_SUSTITUTOS[campo]; x = d.get(cp)
            if x is None: continue
            sig = sigmas.get(cp) or s0
            zs.append(max(-3.0, min(3.0, sg * x / sig))); usados.setdefault(c, []).append(cp)
        if zs: canales[c] = round(sum(zs) / len(zs), 3)
    if "credito" not in canales and not provisional:   # el crédito es obligatorio: sin él (PENDING) el día espera (P-038: provisional sin él)
        return {"resultado": "nc", "nota": None, "canales": canales, "activos": usados, "motivo": "falta el canal de crédito (HY/CCC)"}
    if len(canales) < CESTA_MIN_CANALES:
        return {"resultado": "nc", "nota": None, "canales": canales, "activos": usados, "motivo": f"solo {len(canales)} canales con dato"}
    nota = round(sum(canales.values()) / len(canales), 3)
    a_on = sum(1 for v in canales.values() if v >= CESTA_UMBRAL_CANAL)
    a_off = sum(1 for v in canales.values() if v <= -CESTA_UMBRAL_CANAL)
    if nota >= CESTA_UMBRAL_FUERTE and a_on >= CESTA_MIN_CANALES: o = "on"
    elif nota <= -CESTA_UMBRAL_FUERTE and a_off >= CESTA_MIN_CANALES: o = "off"
    else: o = "neu"
    tramo = None
    if o == "neu":
        tramo = "lateral alcista" if nota >= CESTA_UMBRAL_CANAL else "lateral bajista" if nota <= -CESTA_UMBRAL_CANAL else "lateral"
    return {"resultado": o, "nota": nota, "canales": canales, "canales_on": a_on, "canales_off": a_off,
            "tramo": tramo, "activos": usados, "faltan": [c for c in CESTA if c not in canales]}

def sigmas_de_series(series, n=20):
    """σ de 20 sesiones de los cambios diarios, a partir de datos3.series (hy/ccc en pb, move en %)."""
    out = {}
    def sd(v):
        if len(v) < 10: return None
        m = sum(v) / len(v); return (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5
    for k, campo, pct in (("hy", "hy_pb", False), ("ccc", "ccc_pb", False), ("move", "move_pct", True)):
        sr = [x for x in (series or {}).get(k, []) if (x.get("pb") if not pct else x.get("valor")) is not None]
        vals = [x["valor"] if pct else x["pb"] for x in sr]
        ch = [((vals[i] / vals[i-1] - 1) * 100 if pct else vals[i] - vals[i-1]) for i in range(1, len(vals))][-n:]
        s = sd(ch)
        if s: out[campo] = round(s, 3)
    return out

def clasificar(spx, hy, move):
    off = [spx is not None and spx <= -0.5, hy is not None and hy >= 5, move is not None and move >= 3]
    on = [spx is not None and spx >= 0.5, hy is not None and hy <= -5, move is not None and move <= -3]
    if sum(off) >= 2: return "off"
    if sum(on) >= 2: return "on"
    if None in (spx, hy, move): return "nc"
    return "neu"

def brier(p, o):
    obs = {"on": (1, 0, 0), "neu": (0, 1, 0), "off": (0, 0, 1)}[o]
    q = (p["on"] / 100, p["neu"] / 100, p["off"] / 100)
    return sum((q[i] - obs[i]) ** 2 for i in range(3))

# Pistas adicionales de evaluación (no cambian la clasificación principal ni la base):
# umbral diario en % para risk-on/off; iniciales, se revisan con datos.
PISTAS = {"nasdaq100": ("Nasdaq 100", "ndx_pct", 0.7), "russell2000": ("Russell 2000", "rut_pct", 0.8),
          "audjpy": ("AUD/JPY", "audjpy_pct", 0.3)}

def clasificar_pista(x, umbral):
    if x is None: return "nc"
    return "off" if x <= -umbral else "on" if x >= umbral else "neu"

def evaluar_pistas(d3, prev, base_prev):
    out = {}
    media = lambda v: round(sum(v) / len(v), 4) if v else None
    for k, (nombre, campo, u) in PISTAS.items():
        b_e, b_b, cuenta, dias = [], [], {"on": 0, "neu": 0, "off": 0, "nc": 0}, []
        for d in d3.get("evaluacion_rev", {}).get("dias", []):
            o = clasificar_pista(d.get(campo), u); cuenta[o] += 1
            p = prev.get(d["fecha"])
            fila = {"fecha": d["fecha"], "valor": d.get(campo), "resultado": o}
            if o != "nc" and p:
                fila["brier"] = round(brier(p, o), 4); b_e.append(fila["brier"])
                b_b.append(brier(dict(zip(("on", "neu", "off"), base_prev)), o))
            dias.append(fila)
        out[k] = {"nombre": nombre, "umbral_pct": u, "recuento": cuenta, "brier_emitido": media(b_e),
                  "brier_base": media(b_b), "dias_puntuados": len(b_e), "dias": dias}
    return out

def evaluar(d3, d3_prev, publicadas=None, sesgos_prev=None):
    """publicadas (v6.9.1): {fecha: {on, neu, off}} con lo que se publicó de verdad (historial.prob_emitidas). Si el analista
    ajustó a mano después del motor y datos3 quedó con lo del motor, manda lo publicado (caso del 10-dic-2026)."""
    prev = {d["fecha"]: d["prob"] for d in d3_prev.get("resultado", {}).get("dias", [])}
    fuente_prob = {f: "datos3" for f in prev}
    for f, q in (publicadas or {}).items():
        q = {k: q[k] for k in ("on", "neu", "off") if k in q}
        if len(q) == 3 and (f in prev or not prev):
            if prev.get(f) != q: fuente_prob[f] = "publicada (distinta de datos3)"
            prev[f] = q
    prev_m7 = {d["fecha"]: d["prob_m7"] for d in d3_prev.get("resultado", {}).get("dias", []) if d.get("prob_m7")}
    r_m7, bl_m7 = [], []
    ints = {k: [] for k in ("emitido", "motor7", "base", "304030")}            # 19-dic-2026: intensidad + lado
    lad = {k: [] for k in ("emitido", "motor7", "50_50", "58_42")}; pesos_lado = {k: [] for k in lad}
    base_prev = d3_prev.get("resultado", {}).get("base", list(BASE_INICIAL))
    filas, b_emit, b_base, b_prior = [], [], [], []
    r_emit, r_base, bl_emit, bl_base = [], [], [], []
    cuenta = {"on": 0, "neu": 0, "off": 0, "nc": 0}
    ser = [x for x in (d3.get("series") or {}).get("sofr_iorb", []) if x.get("pb") is not None]
    dfund = {ser[i]["fecha"]: ser[i]["pb"] - ser[i - 1]["pb"] for i in range(1, len(ser))}
    sig = {**sigmas_de_series(d3.get("series")), **(d3.get("evaluacion_rev", {}).get("sigmas") or {})}
    for d in d3.get("evaluacion_rev", {}).get("dias", []):
        o_ant = clasificar(d.get("spx_pct"), d.get("hy_pb"), d.get("move_pct"))
        ce = clasificar_cesta(d, sig)                      # P-026: manda la cesta
        if ce["resultado"] == "nc" and "crédito" in ce.get("motivo", ""):   # P-038: lectura provisional con los canales que hay
            pv = clasificar_cesta(d, sig, provisional=True)
            if pv["resultado"] != "nc": ce["provisional"] = pv
        o = ce["resultado"]
        cuenta[o] += 1
        fila = {**d, "resultado": o, "cesta": ce, "clasif_anterior": o_ant}
        if o in ("on", "off"):
            fila.update(causa_dia(o, dfund.get(d["fecha"]), d.get("causa"), d.get("causa_motivo")))
        p = prev.get(d["fecha"])
        if o != "nc" and p:
            fila["prob_emitida"] = p
            if fuente_prob.get(d["fecha"], "").startswith("publicada"): fila["prob_fuente"] = fuente_prob[d["fecha"]]
            fila["brier"] = round(brier(p, o), 4)
            t = objetivo_lateral(o, ce.get("tramo"))
            pb = dict(zip(("on", "neu", "off"), base_prev))
            fila["rps"], fila["brier_lat"] = round(rps3(p, t), 4), round(brier_lat(p, t), 4)
            r_emit.append(fila["rps"]); bl_emit.append(fila["brier_lat"]); r_base.append(rps3(pb, t)); bl_base.append(brier_lat(pb, t))
            q = prev_m7.get(d["fecha"])
            if q:
                fila["prob_m7"] = q; fila["rps_m7"], fila["brier_lat_m7"] = round(rps3(q, t), 4), round(brier_lat(q, t), 4)
                r_m7.append(fila["rps_m7"]); bl_m7.append(fila["brier_lat_m7"])
            lr = lado_real(o, ce)
            cand = {"emitido": p, "motor7": q, "base": pb, "304030": dict(zip(("on", "neu", "off"), PRIOR))}
            for k, pp in cand.items():
                if pp and (k != "motor7" or q): ints[k].append(brier_intensidad(pp, o))
            if lr:
                fila["lado_real"], fila["peso_lado"] = lr
                for k, pp in {"emitido": p, "motor7": q, **{r: {"on": 100 * v, "neu": 0, "off": 100 * (1 - v)} for r, v in LADO_REFERENCIAS.items()}}.items():
                    if pp: lad[k].append(lr[1] * brier_lado(pp, lr[0])); pesos_lado[k].append(lr[1])
            b_emit.append(fila["brier"])
            b_base.append(brier(dict(zip(("on", "neu", "off"), base_prev)), o))
            b_prior.append(brier(dict(zip(("on", "neu", "off"), PRIOR)), o))
        filas.append(fila)
    media = lambda v: round(sum(v) / len(v), 4) if v else None
    prev_dias = {d["fecha"]: {**d, "prob": prev.get(d["fecha"], d.get("prob"))} for d in d3_prev.get("resultado", {}).get("dias", [])}
    return {"dias": filas, "prob_distinta_de_datos3": sorted(f for f, v in fuente_prob.items() if v.startswith("publicada")), "recuento": cuenta, "brier_emitido": media(b_emit),
            "brier_base": media(b_base), "brier_304030": media(b_prior),
            "dias_puntuados": len(b_emit), "rps_emitido": media(r_emit), "rps_base": media(r_base),
            "brier_lat_emitido": media(bl_emit), "brier_lat_base": media(bl_base),
            "rps_motor7": media(r_m7), "brier_lat_motor7": media(bl_m7), "dias_motor7": len(r_m7),
            "intensidad": {k: media(v) for k, v in ints.items()} | {"dias": len(ints["emitido"]), "dias_motor7": len(ints["motor7"])},
            "lado": {k: (round(sum(v) / sum(pesos_lado[k]), 4) if v else None) for k, v in lad.items()} | {"dias": len(lad["emitido"]), "dias_motor7": len(lad["motor7"])},
            "pistas": evaluar_pistas(d3, prev, base_prev),
            "direccion": evaluar_direccion(filas, prev_dias), "funding": evaluar_funding(d3, d3_prev, filas), "liquidez": evaluar_liquidez(d3, d3_prev), "riesgo": evaluar_riesgo(filas, d3_prev), "v610": evaluar_v610(filas, d3_prev),
            "escenarios": evaluar_escenarios(d3, d3_prev, filas), "sesgos": evaluar_sesgos(sesgos_prev, d3, filas)}

# ---------------------------------------------------------------- P-065: acierto de funding y transmisión (solo evaluación)
# Aprobada por el usuario el 6-dic-2026; vivía solo en parches (registro/parches/P-065.patch del proyecto) y entra al repo en v6.9.1.
# Separa dos preguntas: ¿acertamos la tensión de funding? y ¿esa tensión se trasladó a los activos? No cambia probabilidades.
# Definición única (texto = código): día tenso = SOFR ≥ IORB y además SOFR − IORB ≥ +5 pb o sube ≥ +2 pb frente a la sesión anterior publicada.
# GC ≥ IORB y el SRF material NO entran en la definición del día tenso (son señales de presión, no el resultado que se mide).
# 22-dic-2026 (sí del usuario): además, SOFR ≥ IORB. Una subida de +2 pb con el SOFR bajo el IORB (−14 → −10) ya no es tensión.
FUNDING_TENSO_NIVEL_PB = 5
FUNDING_TENSO_SUBIDA_PB = 2

def es_tenso(pb, delta=None):
    """Única definición de día tenso (= día off de liquidez) de todo el sistema."""
    return pb >= 0 and (pb >= FUNDING_TENSO_NIVEL_PB or (delta is not None and delta >= FUNDING_TENSO_SUBIDA_PB))

def _tension_observada(serie):
    ser = sorted((x for x in serie or [] if x.get("pb") is not None), key=lambda x: x["fecha"])
    obs = {}
    for i, x in enumerate(ser):
        dl = x["pb"] - ser[i - 1]["pb"] if i else None
        obs[x["fecha"]] = {"sofr_iorb_pb": x["pb"], "delta_pb": dl, "tenso": es_tenso(x["pb"], dl)}
    return obs

def ventana_presion(d3):
    """Días de la ventana de presión de funding confirmada que declara la Parte 3."""
    pf = d3.get("presion_funding") or {}
    return set(re.findall(r"\d{4}-\d{2}-\d{2}", str(pf.get("ventana") or ""))) if pf.get("confirmada") else set()

def catalizadores_caja(r):
    """Catalizadores de caja con puntos en la traza de un día de resultado: la señal de tensión del informe (P-065).
    La v6.10 quita de la traza los factores de liquidez; por eso los lleva aparte en dias[].catalizadores_caja."""
    if r.get("catalizadores_caja") is not None: return list(r["catalizadores_caja"])
    return [t["id"] for t in r.get("traza_direccion", []) if t.get("id") in CATALIZADORES_CAJA and t.get("pts", 0) > 0]

def evaluar_funding(d3, d3_prev, filas):
    obs = _tension_observada((d3.get("series") or {}).get("sofr_iorb"))
    ventana = ventana_presion(d3_prev)
    res = {f["fecha"]: f["resultado"] for f in filas}
    dias, c = [], {"acierto": 0, "fallo": 0, "sorpresa": 0, "calma": 0, "pendiente": 0}
    for r in d3_prev.get("resultado", {}).get("dias", []):
        f = r["fecha"]
        cat = catalizadores_caja(r)
        prevista = bool(cat) or f in ventana
        o = obs.get(f)
        v = ("pendiente" if o is None else "acierto" if prevista and o["tenso"] else "fallo" if prevista
             else "sorpresa" if o["tenso"] else "calma")
        c[v] += 1
        x = {"fecha": f, "tension_prevista": prevista,
             "motivo": ", ".join(cat) or ("ventana de presión de funding" if f in ventana else "sin catalizador"),
             "veredicto": v, "activos": res.get(f)}
        if o: x.update(o)
        dias.append(x)
    tensos = [x for x in dias if x.get("tenso") and x["activos"] in ("on", "neu", "off")]
    n = c["acierto"] + c["fallo"]
    return {"dias": dias, "recuento": c,
            "funding": {"acertados": c["acierto"], "previstos": n, "tasa": round(c["acierto"] / n, 3) if n else None, "sorpresas": c["sorpresa"]},
            "transmision": {"dias_tensos": len(tensos), "off": sum(1 for x in tensos if x["activos"] == "off"),
                            "neu": sum(1 for x in tensos if x["activos"] == "neu"), "on": sum(1 for x in tensos if x["activos"] == "on")},
            "nota": f"Funding tenso = SOFR ≥ IORB y además SOFR − IORB ≥ +{FUNDING_TENSO_NIVEL_PB} pb o subida ≥ +{FUNDING_TENSO_SUBIDA_PB} pb en el día (solo SOFR − IORB). "
                    "Tensión prevista = día con catalizador de caja con puntos (absorción neta ≥ 20 bn, fin de mes, fin de trimestre o fecha de impuestos) "
                    "o dentro de la ventana de presión de funding confirmada. Transmisión = de los días con funding tenso, cuántos acabaron risk-off (P-065)."}

# ---------------------------------------------------------------- liquidez on/off por día (22-dic-2026, sí del usuario)
# Salida propia, aparte de on/neutral/off de los activos: NO cambia ninguna probabilidad publicada.
# Día marcado = la señal de tensión del informe (P-065): catalizador de caja con puntos (absorción neta ≥ 20 bn de todas las familias,
# fin de mes o trimestre, impuestos) o ventana de presión confirmada. Sustituye el 22-dic-2026 (sí del usuario) a la marca propia de la
# línea, que contaba el primer día del mes (3 tensos de 9) y no las letras. Estudio: 2026-12-22-comparacion-funding.
# Tabla congelada: frecuencia de días tensos en las 250 sesiones hasta el 30-oct-2026, encogida con 10: marcado 23 de 34; sin marca,
# según si el último SOFR conocido fue tenso (8 de 32) o no (20 de 184). Marcado y tenso solo tiene 4 casos: usa la de marcado.
# No se retoca antes de 10 episodios nuevos.
LIQ_TABLA = {(False, False): 11, (False, True): 24, (True, False): 57, (True, True): 57}
LIQ_NOMBRE = {"settle_neto_absorcion20": "absorción neta de al menos 20.000 M$", "fin_mes": "fin de mes", "fin_trimestre": "fin de trimestre", "tax_date": "fecha de impuestos"}
LIQ_FRECUENCIA = 20
LIQ_CUPONES_BN = 20.0
# Transmisión: lado off de la cesta en 2 de los 3 días siguientes al primer día tenso, frente a días sin tensión, del 11-dic-2025 al 18-dic-2026.
# Con la cesta del informe (P-026): 8 de 24 frente a 31 de 100. El 35 % frente al 18 % que se publicaba (H1b) salía de la etiqueta de los estudios;
# sigue vigilándose en la sombra diaria con su protocolo, sin cambios.
LIQ_TRANSMISION = {"tras_tension": 33, "normal": 31, "casos": 24, "estado": "sin diferencia apreciable", "regimen": "SRF sin tope (desde dic-2025)"}

def aplicar_liquidez(d3, res, ruta_datos3=None):
    """Añade a cada día de OBJ res.dias[].liquidez = {estado, p_off, motivo}. El domingo el último SOFR conocido es el del jueves."""
    import os
    d2 = {}
    if ruta_datos3:
        r2 = os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos2.json")
        if os.path.exists(r2): d2 = _load(r2)
    obs = _tension_observada((d3.get("series") or {}).get("sofr_iorb"))
    conocidos = [f for f in obs if f <= str(d3.get("corte") or "9999")]
    if not conocidos:
        res["avisos"].append("liquidez on/off no calculada: falta la serie sofr_iorb en datos3")
        return res
    ult = max(conocidos); tenso = obs[ult]["tenso"]
    cupones = {}
    for l in d2.get("ledger", []):
        if l.get("semana") == "OBJ" and l.get("familia") not in ("Bills", "CMB") and l.get("nnc_bn") is not None:
            cupones[l["settlement"]] = cupones.get(l["settlement"], 0) + l["nnc_bn"]
    entrada = {d.get("fecha"): d for d in d3.get("dias", [])}; ventana = ventana_presion(d3)
    for x in res["dias"]:
        f = x["fecha"]
        if not habil(_d(f)):
            x["liquidez"] = {"estado": "festivo", "p_off": None, "motivo": "mercado de bonos cerrado"}; continue
        m = [LIQ_NOMBRE[i] for i in catalizadores_caja(x)]
        if f in ventana: m.append("ventana de presión de funding")
        c = calendario_dia(f)       # marca con la que se midió el contagio (en sombra)
        antigua = c["fin_mes"] or c["inicio_mes"] or cupones.get(f, 0) >= LIQ_CUPONES_BN or (not d2 and any(e.get("id") == "settle_neto_absorcion20" for e in entrada.get(f, {}).get("direccion", [])))
        p = LIQ_TABLA[(bool(m), tenso)]
        if tenso: m.append(f"el último SOFR conocido ({ult}) fue tenso")
        x["liquidez"] = {"estado": "riesgo de off" if p >= 30 else "vigilar" if p > LIQ_FRECUENCIA else "on", "p_off": p,
                         "motivo": " y ".join(m) or "sin catalizador de caja", "contagia": bool(antigua)}
    res["liquidez"] = {"definicion": "off = SOFR ≥ IORB y además SOFR − IORB ≥ +5 pb o subida ≥ +2 pb en el día", "frecuencia_normal": LIQ_FRECUENCIA,
                       "ultimo_sofr": {"fecha": ult, **obs[ult]}, "transmision": dict(LIQ_TRANSMISION),
                       "nota": "p_off = probabilidad de que la financiación se tense ese día. No es la probabilidad de risk-off de los activos."}
    return res

# ---------------------------------------------------------------- nivel previsto de SOFR − IORB (22-dic-2026, añadido al lado)
def aplicar_nivel(d3, res, ruta_datos3=None):
    """Añade dias[].liquidez.nivel = {pb, p, aviso}: SOFR − IORB previsto y probabilidad de tensión según lo cerca que está del IORB y
    lo que liquida cada día (cupones y letras por separado). NO cambia estado, p_off ni ninguna probabilidad. Si falta algo, no añade nada."""
    import os
    try:
        import nivel_funding as nf
        if not ruta_datos3 or not res.get("liquidez"): return res
        d2 = _load(os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos2.json"))
        corte = str(d3.get("corte") or "9999")
        serie = sorted((x for x in (d3.get("series") or {}).get("sofr_iorb") or [] if x.get("pb") is not None and x["fecha"] <= corte), key=lambda x: x["fecha"])
        # la mediana necesita 20 sesiones y datos3 trae unas 8: el resto sale del paquete semanal (W/datos_api/), si está
        largo = dict(nf.serie_paquete(os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos_api", "series.csv"), serie[-1]["fecha"]))
        largo.update({x["fecha"]: x["pb"] for x in serie})
        neto = {}
        for l in d2.get("ledger", []):
            if l.get("nnc_bn") is None: continue
            k = "letras_bn" if l.get("familia") in ("Bills", "CMB") else "cupones_bn"
            neto.setdefault(l["settlement"], {}).setdefault(k, 0); neto[l["settlement"]][k] += l["nnc_bn"]
        d, fin, dias = _d(serie[-1]["fecha"]) + dt.timedelta(days=1), _d(max(x["fecha"] for x in res["dias"])), []
        while d <= fin:
            if habil(d):
                f = d.isoformat(); c = calendario_dia(f)
                dias.append({"fecha": f, **neto.get(f, {}), "fin_mes": c["fin_mes"], "inicio_mes": c["inicio_mes"], "impuestos": c["tax_date"]})
            d += dt.timedelta(days=1)
        prev = {x["fecha"]: x for x in nf.prever([largo[f] for f in sorted(largo)], dias)}
        for x in res["dias"]:
            if x["fecha"] in prev and x.get("liquidez") and x["liquidez"].get("p_off") is not None:
                x["liquidez"]["nivel"] = {k: prev[x["fecha"]][k] for k in ("pb", "p", "aviso")}
        res["liquidez"]["nivel_nota"] = "En prueba: SOFR − IORB previsto con el último dato publicado y lo que liquida cada día. No sustituye a p_off."
    except Exception as e:
        res["avisos"].append(f"nivel previsto de funding no calculado: {e}")
    return res

# ---------------------------------------------------------------- sesgo de la semana para elegir pares (22-dic-2026, añadido al lado)
# Une dos cosas que ya se saben el domingo: si algún día la tensión prevista llega al 50 % (liquidez.nivel) y si el MOVE del viernes está
# por encima de lo normal. NO cambia ninguna otra cifra. En prueba y SIN demostrar: 53 semanas (15-dic-2025 a 18-dic-2026), p 0,10 cuando el
# corte era 0,01; antes de dic-2025 el MOVE no separaba. Estudio: estudio-base, 2026-12-22-transmision-domingo.
SESGO_MOVE_NORMAL = 75.0             # mediana de 250 sesiones del MOVE, congelada
SESGO_MOVE_FECHA = "2026-12-18"
SESGO_MOVE_CADUCA = 90               # días naturales tras los que se avisa de renovarla
SESGO_P_TENSION = 50
SESGO_TABLA = {                      # condiciones que se cumplen: (estado, % on encogido, semanas que subió el grupo, casos)
    2: ("semana inclinada a off", 41, 3, 11), 1: ("semana mixta", 55, 16, 29), 0: ("semana inclinada a on", 73, 11, 13)}
# GUÍA ÚNICA DE PARES (23-dic-2026, sí del usuario: «vamos a ponerlo entonces en el sistema de aquí y en GitHub»; estudio
# claude/estudio-2026-12-23-nuevo-vs-anterior del proyecto, antes.py y par_a_par.csv). Medido par a par en 2021-26 (301 semanas, 21 pares), como
# opera el usuario: TP = stop = 90 % del ATR diario de 14 sesiones, 11 ventanas de entrada y salida, lo que se toca antes. «Sirve» = comprar el
# lado de riesgo del par rinde más con «a favor» que con «en contra» en 2021-23 y en 2024-26, y con claridad (p < 0,10); «un poco» = mismo signo
# en las dos mitades pero flojo; «no» = signo distinto en alguna mitad. Las dos frases flojas apenas separan en ningún par: lo que cuenta son las
# fuertes. AUDNZD no entró en esa medida; sigue en «no» por la prueba 211 (no responde a la lectura). Es un cálculo hacia atrás, sin horquilla y
# con pocas semanas fuertes antes de 2025 (32). Es la única lista de pares del sistema: sesgo de la semana, lectura, trading bias, registro y web.
# «(al revés)» = comprar riesgo es vender el par. No cambia ninguna probabilidad ni los estados guardados.
GUIA_PARES = {"sirve": ["NZDJPY", "AUDJPY", "CADJPY", "GBPJPY", "EURJPY", "NZDUSD", "AUDUSD", "NZDCHF", "AUDCHF", "GBPCHF"],
              "un_poco": ["GBPUSD", "USDCAD (al revés)", "GBPCAD (al revés)", "GBPAUD (al revés)", "EURNZD (al revés)"],
              "no": ["EURGBP", "EURCAD", "GBPNZD", "USDCHF", "NZDCAD", "EURAUD", "AUDNZD"],
              "con_frase_floja": "con viento flojo, a favor o en contra, el viento no ayuda en ningún par: manda tu análisis",
              "nota": "Calculado hacia atrás (2021-26, con TP y stop del 90 % del ATR diario), sin contar la horquilla y con pocas semanas de viento fuerte antes de 2025. Es una pista, no una previsión."}
GUIA_PARES_VERSION = "v1 (23-dic-2026)"
SESGO_PARES_RIESGO = GUIA_PARES["sirve"]          # antes: los 11 pares con los que se midió; desde el 23-dic, los pares donde el viento sirve
SESGO_PARES_FLOJOS = GUIA_PARES["no"]             # antes: AUDNZD y EURGBP; desde el 23-dic, todos los pares donde el viento no dice nada

def aplicar_sesgo_semana(d3, res):
    """Añade resultado.sesgo_semana. Si falta el nivel previsto o el MOVE de la última semana, no lo calcula y deja un aviso."""
    try:
        corte = str(d3.get("corte") or "9999")
        niveles = [(x["fecha"], x["liquidez"]["nivel"]["p"]) for x in res["dias"] if (x.get("liquidez") or {}).get("nivel")]
        mv = sorted((x["fecha"], x["valor"]) for x in (d3.get("series") or {}).get("move") or [] if x.get("valor") is not None and x["fecha"] <= corte)
        if not niveles: raise ValueError("falta el nivel previsto de funding")
        if not mv: raise ValueError("falta el MOVE")
        if (_d(min(x["fecha"] for x in res["dias"])) - _d(mv[-1][0])).days > 5: raise ValueError(f"el último MOVE es del {mv[-1][0]}")
        dias = [{"fecha": f, "p": p} for f, p in niveles if p >= SESGO_P_TENSION]
        alto = mv[-1][1] > SESGO_MOVE_NORMAL
        estado, on, sube, n = SESGO_TABLA[bool(dias) + alto]
        res["sesgo_semana"] = {
            "estado": estado, "p_on": on, "p_off": 100 - on, "casos": {"sube": sube, "semanas": n},
            "tension": {"si": bool(dias), "dias": dias, "p_max": max(p for _, p in niveles), "umbral": SESGO_P_TENSION},
            "move": {"alto": alto, "valor": mv[-1][1], "fecha": mv[-1][0], "normal": SESGO_MOVE_NORMAL},
            "pares_riesgo": SESGO_PARES_RIESGO, "pares_flojos": SESGO_PARES_FLOJOS,
            "nota": "En prueba y sin demostrar: sale de 53 semanas desde dic-2025. p_on = probabilidad de que los pares de riesgo, en conjunto, suban de lunes a viernes. No cambia las probabilidades por día."}
        if (_d(mv[-1][0]) - _d(SESGO_MOVE_FECHA)).days > SESGO_MOVE_CADUCA:
            res["avisos"].append(f"sesgo de la semana: lo normal del MOVE ({SESGO_MOVE_NORMAL}) es del {SESGO_MOVE_FECHA}; toca renovarlo")
    except Exception as e:
        res["avisos"].append(f"sesgo de la semana no calculado: {e}")
    return res

# ---------------------------------------------------------------- lectura del domingo en tres pasos (22-dic-2026, añadido al lado)
# Junta, sin mezclarlas en un número, tres cosas que ya se calculan: (1) la semana: saldo de sorpresas de funding (registro/saldo_semana.py),
# en cuatro estados y ninguno neutral; (2) cada día: aviso de tensión de financiación (liquidez.nivel); (3) cada día: el lado del motor
# (riesgo) y si la liquidez de la semana lo acompaña. NO cambia ninguna probabilidad ni etiqueta. En prueba y SIN demostrar.
# Backtest (estudio-base, 2026-12-22-transmision-sorpresa, anexo 4), pares de riesgo de lunes a viernes, 155 semanas de 2024-2026.
# NO está demostrada (consejo 43, anexo 5): separa en 2024 y 2026, nada en 2023 y 2025, y en 2022 salió AL REVÉS (también sin los pares del yen).
# No se encontró arreglo: ni el régimen (2024 funcionó con el SOFR 8 pb bajo el IORB) ni quitar el yen ni la inercia lo explican. Lo único que
# limita el daño es no dejar que la desviación baje de 2,1 pb (registro/saldo_semana.py). Se juzga solo con semanas nuevas: LECTURA_REVISION.
# PRIMERA CAPA, el ciclo de tipos de la Fed (corrección del usuario, 22-dic: «es lo primero que manda en la liquidez»; anexo 6). «La Fed aprieta» =
# el IORB ha subido Y el bono a 2 años ha subido 25 pb o más en las últimas 50 sesiones. En esas semanas (63 de 259: 2022, 2023 y finales de 2026)
# el saldo salió AL REVÉS (−0,38 %) y no se usa: manda el ciclo, ligera inclinación a off (pares 32/63, 0,00 % frente a 115/196, +0,10 %).
# En el resto el saldo separa +0,25 % (t 2,0): 2023 +0,38, 2024 +0,48, 2025 +0,06, 2026 +0,38; quedan 17 semanas de principios de 2022 al revés.
# La combinación «tipo oficial y 2 años» se eligió después de ver que cada uno por separado no bastaba: es una pista, no una prueba.
LECTURA_TABLA = {                    # estado: (lado, qué pares, semanas que subieron, semanas, media en %), 2022-2026 sin la Fed apretando
    "a favor": ("on", "viento fuerte a favor de comprar riesgo: si tu análisis va a favor del riesgo, elige pares donde el viento sirve", 39, 59, 0.25), "algo a favor": ("on", "viento flojo a favor: no ayuda, manda tu análisis", 22, 39, 0.18),
    "algo en contra": ("off", "viento flojo en contra: no ayuda, manda tu análisis", 20, 37, -0.02), "en contra": ("off", "viento fuerte en contra de comprar riesgo: si tu análisis va risk-off, elige pares donde el viento sirve", 34, 61, -0.04)}
LECTURA_CICLO_SESIONES, LECTURA_CICLO_PB = 50, 25
LECTURA_CICLO_APRIETA = ("off", "viento flojo en contra por el ciclo de la Fed: no ayuda, manda tu análisis", 32, 63, 0.0)

def ciclo_fed(ruta_series, corte):
    """{aprieta, tipo_oficial, dos_anios_pb, sesiones} con el IORB y el 2 años del paquete semanal hasta `corte`, o None si no alcanzan."""
    import csv, os
    if not ruta_series or not os.path.exists(ruta_series): return None
    v = {"IORB": {}, "DGS2": {}}
    for x in csv.DictReader(open(ruta_series, encoding="utf-8")):
        if x["serie"] in v and x["valor"] not in ("", None) and x["fecha"] <= corte: v[x["serie"]][x["fecha"]] = float(x["valor"])
    # Corrección del 23-dic-2026: la serie del IORB del paquete trae sábados y domingos y la del 2 años no, así que «50 atrás» eran 50 días naturales
    # para el tipo oficial y 50 sesiones para el bono. Ahora las dos se miran en las mismas sesiones (las fechas del 2 años), como en el estudio.
    ses, fio = sorted(v["DGS2"]), sorted(v["IORB"])
    def _iorb_en(f):
        ant = [k for k in fio if k <= f]
        return v["IORB"][ant[-1]] if ant else None
    io, y2 = [_iorb_en(k) for k in ses], [v["DGS2"][k] for k in ses]
    n = LECTURA_CICLO_SESIONES
    if len(y2) <= n or io[-1] is None or io[-1 - n] is None: return None
    d2 = round((y2[-1] - y2[-1 - n]) * 100)
    return {"aprieta": io[-1] > io[-1 - n] and d2 >= LECTURA_CICLO_PB, "tipo_oficial": "sube" if io[-1] > io[-1 - n] else "baja" if io[-1] < io[-1 - n] else "igual",
            "dos_anios_pb": d2, "sesiones": n}
# LAS DOS CAPAS JUNTAS (v1.3, 23-dic-2026; corrección del usuario: «el interruptor es reduccionista: si la Fed aprieta y encima hay tensión, es aún mayor;
# si la Fed relaja pero la liquidez aprieta, el movimiento es menos fuerte»; consejo 45, estudio 2026-12-23-fed-y-liquidez, preregistrado).
# La dirección la sigue poniendo lo de arriba (ciclo delante, luego saldo). La tensión de financiación PREVISTA el domingo (algún día con p ≥ 50 %)
# gradúa: a favor → «algo a favor» (amortiguado); en contra o Fed apretando → «en contra» (reforzado). Medido con los 11 pares de riesgo:
# sin la Fed apretando, con tensión −0,10 % (38 semanas) frente a +0,14 % (158); con la bolsa al alza suben menos (+0,18 frente a +0,37) y a la baja
# caen más (−0,48 frente a −0,20). Réplica 2018-20 (AUD/JPY): −0,27 % frente a +0,16 %, mismo signo. Es un sesgo de grado, NO una prueba: ninguna
# diferencia es concluyente por sí sola (p 0,09 y 0,12) y relajando en 2022-26 casi no se nota (+0,01 frente a +0,07). La casilla «Fed aprieta + tensión»
# solo tiene 3 semanas (finales de 2026; las tres bajaron, −0,17 % de media): va marcada como sin historia que la respalde.
LECTURA_TENSION_P = 50
LECTURA_TENSION = {"sin_apretar": {"con": {"media_pct": -0.10, "sube": 21, "semanas": 38}, "sin": {"media_pct": 0.14, "sube": 94, "semanas": 158}},
                   "bolsa_al_alza": {"con": 0.18, "sin": 0.37}, "bolsa_a_la_baja": {"con": -0.48, "sin": -0.20},
                   "fed_aprieta": {"con": {"media_pct": -0.17, "sube": 0, "semanas": 3}, "sin": {"media_pct": 0.0, "sube": 32, "semanas": 60}},
                   "replica_2018_20_audjpy": {"con": -0.27, "sin": 0.16}}
LECTURA_GRADO = {"a favor": "algo a favor", "algo en contra": "en contra"}      # un escalón hacia «en contra»; los otros dos estados no cambian de nombre

def graduar_por_tension(sesgo, dias):
    """Añade a `sesgo` estado_base, tension_prevista y grado; con tensión prevista mueve el estado un escalón (LECTURA_GRADO). No toca el lado."""
    if not sesgo: return sesgo
    tp = [x["tension_p"] for x in dias if x.get("tension_p") is not None]
    sesgo["estado_base"], sesgo["tension_prevista"], sesgo["grado"] = sesgo["estado"], (max(tp) >= LECTURA_TENSION_P) if tp else None, None
    if sesgo["tension_prevista"]:
        sesgo["grado"] = "amortiguado" if sesgo["lado"] == "on" else "reforzado"
        nuevo = LECTURA_GRADO.get(sesgo["estado"])
        if nuevo:
            sesgo["estado"] = nuevo
            sesgo["pares"] = LECTURA_TABLA[nuevo][1] + (" (la Fed aprieta y además se prevé tensión: sin historia que lo respalde, 3 semanas)" if sesgo["manda"] == "ciclo" else "")
    return sesgo
# FIJA TODA LA SEMANA, QUÉ PARES Y PROBABILIDAD DE LADO (v1.4, 23-dic-2026; el usuario hace swing dentro de la semana y necesita que el sesgo salga
# el domingo y no cambie a mitad). El sesgo usa solo lo conocido el viernes y NO se recalcula: recalculado cada mañana habría cambiado de lado a
# mitad de semana en 57 de 155 semanas de 2024-26 (37 %). Los avisos de tensión de cada mañana van aparte y no lo tocan.
# Probabilidad de lado (prueba 213, sin mirar el futuro): días que acabaron en lado on y semanas con los pares al alza según el estado, 2024-26.
# Como Brier no mejora a la frecuencia (semanal 0,2469 igual; diario 0,2462 frente a 0,2478, sin llegar al listón): es sesgo, no previsión.
# Qué pares (pruebas 210-211): a favor − en contra positivo en los 11 pares en 2024-26; los que más, NZD y AUD contra yen, franco y dólar.
# Con «en contra», los flojos se mueven un tercio menos y caen ≥ 1 % el 8 % de las semanas frente al 20 % de los de riesgo; AUDNZD y EURGBP no
# responden a la lectura; EURCHF y GBPCHF sí (se comportan como riesgo). Ir corto paga swap (+0,04 %/semana a favor de tener la cesta comprada).
# Condición de uso (pruebas 202-205): con el ON RRP por encima de 500.000 M (2022-23) el saldo no separó (+0,06 frente a +0,33 con RRP bajo).
LECTURA_PROB_LADO = {"a favor": {"dias_on": 64, "semanas_al_alza": 72, "semanas": 32}, "algo a favor": {"dias_on": 61, "semanas_al_alza": 56, "semanas": 48},
                     "algo en contra": {"dias_on": 52, "semanas_al_alza": 50, "semanas": 30}, "en contra": {"dias_on": 51, "semanas_al_alza": 51, "semanas": 45}, "general": {"dias_on": 57, "semanas_al_alza": 57}}
_sirve, _no = ", ".join(GUIA_PARES["sirve"]), ", ".join(GUIA_PARES["no"])
LECTURA_QUE_PARES = {"a favor": f"viento fuerte: si tu análisis va a favor del riesgo, elige entre {_sirve}; en {_no} el viento no dice nada",
                     "algo a favor": "viento flojo: no ayuda en ningún par, manda tu análisis",
                     "algo en contra": "viento flojo: no ayuda en ningún par, manda tu análisis",
                     "en contra": f"viento fuerte: si tu análisis va risk-off, elige entre {_sirve}, por el lado de vender riesgo (ir corto paga swap); en {_no} el viento no dice nada"}
LECTURA_FIJA = {"cambios_si_se_recalculara": 57, "semanas": 155, "a_favor_lun_mie_pct": 0.29, "a_favor_jue_vie_pct": 0.05, "en_contra_lun_mie_pct": 0.15, "en_contra_jue_vie_pct": -0.16}
LECTURA_CONDICION = "El saldo solo está comprobado con el ON RRP por debajo de 500.000 M (hoy está casi a cero). En 2022-23, con 2 billones aparcados, no separó."
LECTURA_POR_ANIO = {"2022": -0.42, "2023": 0.38, "2024": 0.48, "2025": 0.06, "2026": 0.38}   # a favor − en contra (por signo), % semanal de los pares, sin la Fed apretando
LECTURA_REVISION = {"desde": "2026-12-28", "semanas_fuertes": 30, "regla": "con 30 semanas nuevas en estado fuerte (a favor o en contra), si los pares no rinden más a favor que en contra, la semana de liquidez se retira de la web"}
LECTURA_AVISO = ((50, "tensión probable"), (30, "vigilar"), (0, "normal"))

def aplicar_lectura_domingo(d3, res, ruta_datos3=None, registro=None):
    """Añade resultado.lectura_domingo = {semana, dias, nota}. Si falta el registro de sorpresas, deja la semana vacía con un aviso y da los días."""
    import os, importlib.util
    try:
        dias = []
        for x in res["dias"]:
            n, r = (x.get("liquidez") or {}).get("nivel") or {}, x.get("riesgo") or {}
            dias.append({"fecha": x["fecha"], "tension_p": n.get("p"), "tension": next((t for u, t in LECTURA_AVISO if n.get("p") is not None and n["p"] >= u), None),
                         "lado": r.get("lado"), "estado": r.get("estado"), "fuerte_p": x.get("p_fuerte_m7", x.get("p_fuerte"))})
        sem = None
        try:
            aqui = os.path.dirname(os.path.abspath(__file__))
            cand = [registro] if registro else [os.path.join(aqui, "guiver-datos", "registro"), os.path.join(aqui, "..", "..", "registro")]
            reg = next((c for c in cand if c and os.path.exists(os.path.join(c, "saldo_semana.py"))), None)
            if not reg: raise ValueError("no está registro/saldo_semana.py")
            spec = importlib.util.spec_from_file_location("saldo_semana", os.path.join(reg, "saldo_semana.py")); ss = importlib.util.module_from_spec(spec); spec.loader.exec_module(ss)
            lunes = _d(min(x["fecha"] for x in res["dias"])); lunes -= dt.timedelta(days=lunes.weekday())
            f = ss.saldo(lunes, ss.leer(os.path.join(reg, "sombra", "nivel.csv")))
            if not f: raise ValueError("el registro no tiene sorpresas de la semana anterior")
            lado, pares, sube, n, media = LECTURA_TABLA[f["lectura"]]
            sem = {"estado": f["lectura"], "lado": lado, "saldo": f["saldo"], "saldo_pb": f["saldo_pb"], "sesiones": f["sesiones"], "pares": pares,
                   "casos": {"sube": sube, "semanas": n, "media_pct": media}, "mediana_pb": None}
            corte = str(d3.get("corte") or "9999"); largo = {}
            if ruta_datos3:
                import nivel_funding as nf
                largo.update(dict(nf.serie_paquete(os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos_api", "series.csv"), corte)))
            largo.update({x["fecha"]: x["pb"] for x in (d3.get("series") or {}).get("sofr_iorb") or [] if x.get("pb") is not None and x["fecha"] <= corte})
            if len(largo) >= 5:          # con el paquete son 20 sesiones; sin él, las que traiga datos3 (unas 8)
                import statistics
                sem["mediana_pb"] = round(statistics.median(largo[k] for k in sorted(largo)[-20:]), 1)      # solo informa: no decide nada
        except Exception as e:
            res["avisos"].append(f"lectura del domingo: semana de liquidez no calculada ({e})")
        ciclo = None
        try:
            ciclo = ciclo_fed(os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos_api", "series.csv") if ruta_datos3 else None, str(d3.get("corte") or "9999"))
            if ciclo is None: res["avisos"].append("lectura del domingo: ciclo de la Fed no calculado (faltan el IORB o el 2 años del paquete)")
        except Exception as e:
            res["avisos"].append(f"lectura del domingo: ciclo de la Fed no calculado ({e})")
        # el sesgo de la semana: si la Fed aprieta manda el ciclo; si no, el saldo
        if ciclo and ciclo["aprieta"]:
            lado, pares, sube, n, media = LECTURA_CICLO_APRIETA
            sesgo = {"estado": "algo en contra", "lado": lado, "pares": pares, "manda": "ciclo", "casos": {"sube": sube, "semanas": n, "media_pct": media}}
        elif sem:
            sesgo = {"estado": sem["estado"], "lado": sem["lado"], "pares": sem["pares"], "manda": "financiación", "casos": sem["casos"]}
        else: sesgo = None
        sesgo = graduar_por_tension(sesgo, dias)          # las dos capas juntas: la tensión prevista amortigua o refuerza
        for x in dias:
            x["acompana"] = (x["lado"] == sesgo["lado"]) if sesgo and x["lado"] else None
        res["lectura_domingo"] = {"ciclo": ciclo, "sesgo": sesgo, "semana": sem, "dias": dias, "tabla": {k: {"sube": v[2], "semanas": v[3], "media_pct": v[4]} for k, v in LECTURA_TABLA.items()},
            "por_anio": LECTURA_POR_ANIO, "tension": LECTURA_TENSION, "revision": LECTURA_REVISION, "pares_riesgo": SESGO_PARES_RIESGO, "pares_flojos": SESGO_PARES_FLOJOS,
            "prob_lado": {"estado": LECTURA_PROB_LADO.get(sesgo["estado"]) if sesgo else None, "general": LECTURA_PROB_LADO["general"], "tabla": {k: v for k, v in LECTURA_PROB_LADO.items() if k != "general"}},
            "que_pares": LECTURA_QUE_PARES.get(sesgo["estado"]) if sesgo else None, "guia_pares": GUIA_PARES, "fija": LECTURA_FIJA, "condicion": LECTURA_CONDICION,
            "nota": "En prueba y sin demostrar. La liquidez no da la dirección: da sesgo y tamaño. Semana: saldo de sorpresas de funding de la semana que acaba "
                    "(negativo = mejor de lo previsto = a favor). Primera capa: el ciclo de la Fed; si aprieta (tipo oficial y 2 años subiendo), el saldo no se usa porque salió al revés. Sin apretar separó en 2023, 2024 y 2026, nada en 2025. Las dos capas van juntas: si además se prevé tensión de financiación, la lectura a favor queda amortiguada y la lectura en contra, reforzada (sesgo de grado, sin demostrar). El sesgo sale el domingo y vale toda la semana: no se recalcula a mitad. El lado de cada día no tiene señal demostrada. No cambia ninguna probabilidad."}
    except Exception as e:
        res["avisos"].append(f"lectura del domingo no calculada: {e}")
    return res

# TRADING BIAS FIJO DEL DOMINGO (v1 en prueba, 23-dic-2026; el usuario: «falla más que una escopeta de feria»; consejo 50; estudio
# claude/estudio-2026-12-23-trading-bias, pruebas 219-226 preregistradas, 259 semanas de 2022-26, de la apertura del lunes al cierre del viernes).
# Por qué fallaba (39 sesgos reales, 5 semanas): los sesgos de riesgo colgaban de capas que solo detectan estrés, así que 16 de 17 salieron
# «bajista» y el Nasdaq y el Russell acertaron 2 de 9. Medido en mecánico, «capas en estrés» NO anticipa bolsa floja (Nasdaq +0,02 %, t 0,0;
# Russell +0,14 %, t 0,4) y tras un HY +15 pb el Nasdaq subió 17 de 22 semanas. Lo que sí separa algo es el lado de la lectura del domingo:
# los cuatro activos de riesgo juntos +0,45 % (t 2,0), positivo en 2022-23 y en 2024-26, pero NO aprueba por activo (t 1,3 a 1,9): es una pista.
# El lado «off» de la lectura no es bajista, es plano (Nasdaq +0,03 %, AUD/JPY +0,09 %): por eso los estados son «viento a favor» y «sin viento»,
# nunca «bajista». Los cuatro activos son casi una sola apuesta. Dólar y EUR/USD: el 2 años en 20 sesiones (±10 pb) separa +0,24 % y +0,29 %
# (t 1,7 y 1,8, mismo signo en las dos mitades; la ventana de 5 sesiones no separa nada): va al lado del texto del informe, que acertó 8 de 9
# en las 5 semanas, sin sustituirlo. USD/JPY, bonos y oro: ninguna regla vale (signo contrario en alguna mitad o sin medir): «sin sesgo propio».
# Fijo toda la semana, como la lectura. Se revisa con ella (LECTURA_REVISION). No cambia ninguna probabilidad.
TRADING_BIAS_RIESGO = {"Nasdaq 100": {"viento a favor": {"semanas": 97, "al_alza": 57, "media_pct": 0.5, "mov_tipico_pct": 1.51, "peor_momento_pct": -1.7, "caidas_fuertes": 17, "caida_fuerte_pct": 2}, "sin viento": {"semanas": 162, "al_alza": 88, "media_pct": 0.03, "mov_tipico_pct": 2.22, "peor_momento_pct": -1.91, "caidas_fuertes": 44, "caida_fuerte_pct": 2}}, "Russell 2000": {"viento a favor": {"semanas": 97, "al_alza": 54, "media_pct": 0.49, "mov_tipico_pct": 1.84, "peor_momento_pct": -1.43, "caidas_fuertes": 19, "caida_fuerte_pct": 2}, "sin viento": {"semanas": 162, "al_alza": 79, "media_pct": -0.13, "mov_tipico_pct": 1.78, "peor_momento_pct": -2.12, "caidas_fuertes": 38, "caida_fuerte_pct": 2}}, "AUD/JPY": {"viento a favor": {"semanas": 97, "al_alza": 64, "media_pct": 0.43, "mov_tipico_pct": 0.85, "peor_momento_pct": -0.49, "caidas_fuertes": 12, "caida_fuerte_pct": 1}, "sin viento": {"semanas": 162, "al_alza": 89, "media_pct": 0.09, "mov_tipico_pct": 0.99, "peor_momento_pct": -0.86, "caidas_fuertes": 33, "caida_fuerte_pct": 1}}, "NZD/JPY": {"viento a favor": {"semanas": 97, "al_alza": 58, "media_pct": 0.4, "mov_tipico_pct": 0.9, "peor_momento_pct": -0.45, "caidas_fuertes": 13, "caida_fuerte_pct": 1}, "sin viento": {"semanas": 162, "al_alza": 92, "media_pct": 0.06, "mov_tipico_pct": 0.82, "peor_momento_pct": -0.62, "caidas_fuertes": 33, "caida_fuerte_pct": 1}}}
TRADING_BIAS_DOLAR = {"USD": {"2 años sube": {"semanas": 107, "al_alza": 67, "media_pct": 0.15, "mov_tipico_pct": 0.62}, "2 años baja": {"semanas": 73, "al_alza": 35, "media_pct": -0.1, "mov_tipico_pct": 0.46}, "entre medias": {"semanas": 79, "al_alza": 43, "media_pct": -0.02, "mov_tipico_pct": 0.57}}, "EUR/USD": {"2 años sube": {"semanas": 107, "al_alza": 45, "media_pct": -0.11, "mov_tipico_pct": 0.61}, "2 años baja": {"semanas": 73, "al_alza": 40, "media_pct": 0.18, "mov_tipico_pct": 0.5}, "entre medias": {"semanas": 79, "al_alza": 37, "media_pct": 0.05, "mov_tipico_pct": 0.49}}}
TRADING_BIAS_SESIONES, TRADING_BIAS_PB = 20, 10
TRADING_BIAS_SIN = ("USD/JPY", "Bonos (corto / largo)", "Gold")
# v2 en prueba (23-dic-2026, pendiente del sí del usuario; estudio claude/estudio-2026-12-23-nuevo-vs-anterior): el usuario rechazó «alcista», «neutral»
# y «sin sesgo» («mi motor predice bien el funding, y el funding también es importante») y aprobó cuatro frases, una por estado de la lectura.
# La liquidez es la fuerza del viento, no la dirección; «en contra» es en contra de COMPRAR riesgo, así que acompaña a sus operaciones risk-off.
# Al lado va siempre la tensión de financiación prevista de la semana. Nasdaq 100 y Russell 2000 salen del sesgo de riesgo: el viento se midió
# en los pares de divisas, no en bolsa. El registro sigue guardando los cuatro estados (riesgo.lectura y sombra/lectura.csv).
TRADING_BIAS_FRASES = {"a favor": "viento a favor de comprar riesgo", "algo a favor": "viento flojo a favor",
                       "algo en contra": "viento flojo en contra: acompaña un poco a tus risk-off", "en contra": "viento en contra: acompaña a tus risk-off"}
TRADING_BIAS_FUERA = ("Nasdaq 100", "Russell 2000")
# 25-dic-2026 (sí del usuario): los activos sin regla comprobada (TRADING_BIAS_FUERA y TRADING_BIAS_SIN) ya no llevan fila «sin sesgo propio»; salen en
# trading_bias.sin_fila. El informe solo les pone fila si una capa con dato actual sostiene un sesgo condicional.
TRADING_BIAS_SENTIDO = {"a favor": "alcista", "algo a favor": "alcista", "algo en contra": "bajista", "en contra": "bajista"}   # solo para contar en sesgos.json; el informe no usa estas palabras

def funding_previsto_semana(res):
    """Tensión de financiación prevista de la semana, para ponerla al lado del viento: máximo, días ≥ 50 % y días a vigilar (≥ 30 %)."""
    dias = [(x.get("fecha"), x.get("tension_p")) for x in ((res.get("lectura_domingo") or {}).get("dias") or []) if x.get("tension_p") is not None]
    if not dias: return {"max_p": None, "dias_probable": [], "dias_vigilar": [], "texto": "funding previsto: sin dato esta semana"}
    mx = max(p for _, p in dias); pro = [f for f, p in dias if p >= LECTURA_AVISO[0][0]]; vig = [f for f, p in dias if LECTURA_AVISO[1][0] <= p < LECTURA_AVISO[0][0]]
    corto = lambda fs: ", ".join(str(int(f[-2:])) for f in fs)
    texto = (f"funding previsto: tensión probable el {corto(pro)}" if pro else f"funding previsto: a vigilar el {corto(vig)}" if vig else "funding previsto: sin tensión prevista") + f" (máximo {round(mx)} %)"
    return {"max_p": mx, "dias_probable": pro, "dias_vigilar": vig, "texto": texto}
TRADING_BIAS_NOTA = ("En prueba. La liquidez es la fuerza del viento, no la dirección: la dirección la pone el contexto. Cuatro frases, una por estado de la "
    "lectura del domingo, fijas toda la semana: viento a favor de comprar riesgo, flojo a favor, flojo en contra y en contra. «En contra» es en contra "
    "de COMPRAR riesgo, así que acompaña a las operaciones risk-off. Al lado va la tensión de financiación prevista. Vale para los pares de riesgo "
    "(AUD/JPY, NZD/JPY y parecidos); Nasdaq 100 y Russell 2000 no llevan fila. Es una pista, no una previsión: en 2024-26 las cuatro frases "
    "ordenan el resultado de comprar riesgo, pero con poca diferencia. Dólar y EUR/USD: el 2 años en 20 sesiones va al lado del sesgo que escribe "
    "el informe, sin sustituirlo. USD/JPY, bonos y oro: sin regla comprobada, sin fila.")

def aplicar_trading_bias(d3, res, ruta_datos3=None):
    """Añade resultado.trading_bias = {riesgo, dolar, filas, nota}: sesgo fijo del domingo por activo. No toca probabilidades ni la lectura."""
    import csv, os
    try:
        sesgo = (res.get("lectura_domingo") or {}).get("sesgo")
        lado = None if not sesgo else "viento a favor" if sesgo["lado"] == "on" else "sin viento"      # clave de las tablas de casos (por lado)
        est = None if not sesgo else TRADING_BIAS_FRASES.get(sesgo.get("estado")) or ("viento flojo a favor" if sesgo["lado"] == "on" else "viento flojo en contra: acompaña un poco a tus risk-off")
        fund = funding_previsto_semana(res)
        filas = [{"activo": a, "sesgo": est or "sin dato esta semana", "origen": "lectura del domingo", "funding": fund["texto"], "casos": t.get(lado),
                  "otro_estado": t.get({"viento a favor": "sin viento", "sin viento": "viento a favor"}.get(lado))}
                 for a, t in TRADING_BIAS_RIESGO.items() if a not in TRADING_BIAS_FUERA]
        d2 = None; ruta = os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos_api", "series.csv") if ruta_datos3 else None
        if ruta and os.path.exists(ruta):
            corte = str(d3.get("corte") or "9999"); v = {}
            for x in csv.DictReader(open(ruta, encoding="utf-8")):
                if x["serie"] == "DGS2" and x["valor"] not in ("", None) and x["fecha"] <= corte: v[x["fecha"]] = float(x["valor"])
            y2 = [v[k] for k in sorted(v)]
            if len(y2) > TRADING_BIAS_SESIONES: d2 = round((y2[-1] - y2[-1 - TRADING_BIAS_SESIONES]) * 100)
        if d2 is None: res["avisos"].append("trading bias: pista del dólar no calculada (falta el 2 años del paquete)")
        ed = None if d2 is None else "2 años sube" if d2 >= TRADING_BIAS_PB else "2 años baja" if d2 <= -TRADING_BIAS_PB else "entre medias"
        pista = {"2 años sube": ("alcista", "bajista"), "2 años baja": ("bajista", "alcista"), "entre medias": ("sin sesgo", "sin sesgo")}.get(ed, (None, None))
        for i, a in enumerate(("USD", "EUR/USD")):
            filas.append({"activo": a, "sesgo": "lo escribe el informe (FedWatch)", "origen": "informe", "pista": pista[i], "pista_origen": f"2 años en {TRADING_BIAS_SESIONES} sesiones",
                          "casos": TRADING_BIAS_DOLAR[a].get(ed)})
        res["trading_bias"] = {"version": "v2 en prueba", "fijo": True, "riesgo": {"estado": est, "lectura": sesgo and sesgo["estado"], "lado": sesgo and sesgo["lado"],
                                                                                 "sentido_registro": sesgo and TRADING_BIAS_SENTIDO.get(sesgo.get("estado")), "funding_previsto": fund,
                                                                                 "que_pares": sesgo and LECTURA_QUE_PARES.get(sesgo.get("estado")), "guia_pares": GUIA_PARES},
                               "dolar": {"dos_anios_pb": d2, "sesiones": TRADING_BIAS_SESIONES, "estado": ed}, "filas": filas, "sin_fila": list(TRADING_BIAS_FUERA + TRADING_BIAS_SIN), "nota": TRADING_BIAS_NOTA}
    except Exception as e:
        res["avisos"].append(f"trading bias no calculado: {e}")
    return res

# ---------------------------------------------------------------- las dos lecturas de la semana, juntas (25-dic-2026, sí del usuario)
# El informe da dos lecturas semanales para los pares de riesgo: la frase de viento y el sesgo de la semana. El usuario quiere conservar las dos
# («pero y por qué solo en base al viento, ¿y mi reporte por partes?»): van juntas, cada una con su origen, y si van a lados contrarios se avisa.
# Solo compara lo ya calculado. No cambia ninguna cifra ni elige ganadora: en 39 choques desde 2021 acertó el sesgo 21 y el viento 18 (medido el 25-dic-2026, cifras fijas).
# 26-dic-2026 (petición del usuario; estudio claude/estudio-2026-12-26-choques-mecanismo): no todos los choques son iguales. En 32 de los 39 el viento era casi
# cero (saldo de menos de 0,5 en valor absoluto, 1 pb o poco más en toda la semana) y ahí no separa (+0,12 % a favor, +0,06 % en contra; 100 semanas): no se
# avisa como contradicción. Quedan 7 (sesgo 4, viento 3). De ellas, 4 son «viento a favor, sesgo off» (13-oct y 24-nov-2025, 16 y 23-mar-2026): alivio y luego tensión.
DOS_LECTURAS_CASI_CERO = 0.5
def aplicar_dos_lecturas(res):
    """Añade resultado.dos_lecturas = {viento, sesgo, contradiccion, caso, texto, ojo}. caso: None, «viento casi cero», «alivio y tensión» u «otro choque»."""
    try:
        v, s = (res.get("trading_bias") or {}).get("riesgo") or {}, res.get("sesgo_semana") or {}
        ld = res.get("lectura_domingo") or {}; ses = ld.get("sesgo") or {}
        sem = (ld.get("semana") or {}) if ses.get("manda") == "financiación" else {}          # si manda el ciclo de la Fed, el saldo no cuenta
        viento = None if not v.get("estado") else {"estado": v["estado"], "lado": v.get("lado"), "flojo": str(v.get("lectura")).startswith("algo"),
            "origen": ("el ciclo de la Fed (sube el tipo oficial y sube el 2 años)" if ses.get("manda") == "ciclo" else "si la semana anterior financiarse costó más o menos de lo previsto")
                      + (", y la tensión prevista de esta semana" if ses.get("tension_prevista") else "")}
        lado = {"semana inclinada a on": "on", "semana inclinada a off": "off"}.get(s.get("estado"))
        sesgo = None if not s.get("estado") else {"estado": s["estado"], "lado": lado, "p_on": s["p_on"], "p_off": s["p_off"], "origen": "la tensión de financiación prevista y el nivel del MOVE"}
        choca = bool(viento and lado and viento["lado"] and viento["lado"] != lado); caso = ojo = None
        if choca:
            caso = ("viento casi cero" if sem.get("saldo") is not None and abs(sem["saldo"]) < DOS_LECTURAS_CASI_CERO
                    else "alivio y tensión" if sem and viento["lado"] == "on" else "otro choque")
            choca = caso != "viento casi cero"
        if not viento and not sesgo: texto = "Esta semana no se ha podido calcular ninguna de las dos lecturas."
        elif not viento or not sesgo: texto = f"Esta semana solo hay una lectura: falta {'la frase de viento' if not viento else 'el sesgo de la semana'}."
        elif caso == "viento casi cero":
            pb = sem.get("saldo_pb"); dif = "lo previsto" if not pb else f"solo {abs(pb):.1f}".replace(".", ",") + f" pb {'más' if pb > 0 else 'menos'} de lo previsto"
            ojo = ["El viento casi no sopla.", f"Va al lado contrario que el sesgo, pero la semana pasada financiarse costó {dif}. No cuenta como choque. Manda tu análisis."]
            texto = (f"El viento casi no sopla: sumando toda la semana pasada, financiarse costó {dif}. Aunque el sesgo dice «{s['estado']}» ({s['p_on']} % on / {s['p_off']} % off), "
                     "no cuenta como choque: con un viento así, los pares han hecho casi lo mismo a favor que en contra. Manda tu análisis.")
        elif choca:
            cuenta = "Desde 2021 han chocado 39 semanas, medido hacia atrás (sesgo 21, viento 18), pero con el viento soplando de verdad solo 7 (sesgo 4, viento 3): ninguna gana. "
            alivio = ("La semana pasada financiarse costó menos de lo previsto, pero en esta se prevé tensión y los bonos están nerviosos. Ha pasado 4 veces desde 2021: la tensión llegó en 3, "
                      "los pares subieron en 2 y la bolsa se movió entre un 1,7 % y un 3,6 %. Son pocas: puede ser una semana movida, pero no dicen el lado. ") if caso == "alivio y tensión" else ""
            ojo = ["Las dos lecturas se contradicen.", (alivio or cuenta) + "Manda tu análisis."]
            texto = (f"AVISO: las dos lecturas se contradicen. La frase de viento dice «{viento['estado']}» y el sesgo dice «{s['estado']}» ({s['p_on']} % on / {s['p_off']} % off). "
                     + ("El viento es flojo, así que tampoco ayuda por sí solo. " if viento["flojo"] else "") + alivio + cuenta + "Esta semana manda tu análisis.")
        elif lado is None: texto = "Las dos lecturas no se contradicen: el sesgo de la semana es mixto y no se inclina a ningún lado."
        else: texto = f"Las dos lecturas van al mismo lado (risk-{lado})" + (", aunque el viento es flojo." if viento["flojo"] else ".")
        res["dos_lecturas"] = {"viento": viento, "sesgo": sesgo, "contradiccion": choca, "caso": caso, "texto": texto, "ojo": ojo}
    except Exception as e:
        res["avisos"].append(f"dos lecturas de la semana no comparadas: {e}")
    return res

# ---------------------------------------------------------------- risk on / risk off por día (22-dic-2026, petición del usuario)
# Solo pone nombre al lado hacia el que ya se inclinan las probabilidades publicadas; NO las cambia. Un día nunca queda «neutral»:
# si on = off manda el histórico (el 54 % de los días acaban on, 2006–26).
# Prueba con las semanas del 26-oct al 11-dic (21 días con lado claro): el motor acertó el lado en 11. Es un sesgo, no una previsión demostrada.
RIESGO_CLARO_PTS = 8        # mismo umbral que usa la web para «vigilar» y «a favor»
RIESGO_HISTORICO_ON = 54
RIESGO_VENTANA = 3          # sesiones tras el día tenso en que se midió la transmisión (H1b)

def bolsa_abierta(f):
    """La bolsa solo abre en festivo de bonos en Columbus Day y Veterans Day."""
    d = _d(f)
    return habil(d) or (d.month == 10 and d.weekday() == 0 and 8 <= d.day <= 14) or \
        (d.month == 11 and (d.day == 11 or (d.day == 10 and d.weekday() == 4) or (d.day == 12 and d.weekday() == 0)))

def contagio_semana(res):
    """{fecha: día de origen} para las 3 sesiones siguientes a un día tenso o marcado. Solo lo usa el contagio en sombra."""
    from datetime import timedelta
    def siguientes(f):
        d, out = _d(f), []
        while len(out) < RIESGO_VENTANA:
            d += timedelta(days=1)
            if d.weekday() < 5 and habil(d): out.append(d.isoformat())
        return out
    u = (res.get("liquidez") or {}).get("ultimo_sofr") or {}
    origenes = ([u["fecha"]] if u.get("tenso") else []) + [x["fecha"] for x in res["dias"] if (x.get("liquidez") or {}).get("contagia")]
    return {g: f for f in origenes for g in siguientes(f)}

def aplicar_riesgo(res):
    """Añade a cada día de OBJ res.dias[].riesgo = {estado, lado, margen_pts, motivo}."""
    for x in res["dias"]:
        f, p = x["fecha"], x["prob"]
        if not bolsa_abierta(f):
            x["riesgo"] = {"estado": "cerrado", "lado": None, "margen_pts": None, "motivo": "bolsa y bonos cerrados"}; continue
        m = p["on"] - p["off"]
        if m: lado, mot = ("on" if m > 0 else "off"), f"el motor da {abs(m)} punto{'s' if abs(m) > 1 else ''} más a {'on' if m > 0 else 'off'}"
        else: lado, mot = "on", f"el motor empata; por defecto, el {RIESGO_HISTORICO_ON} % de los días acaban on"
        if m and res.get("motor_publicado") == V610 and (x.get("calculo") or {}).get("empate_sin_direccion"):
            mot = f"los factores no inclinan el día a ningún lado; {'el punto' if abs(m) == 1 else f'los {abs(m)} puntos'} de más a {lado} {'sale' if abs(m) == 1 else 'salen'} del reparto histórico"
        x["riesgo"] = {"estado": f"risk {lado} probable" if abs(m) >= RIESGO_CLARO_PTS else f"ligero risk {lado}", "lado": lado, "margen_pts": abs(m),
                       "motivo": mot}
    res["riesgo"] = {"umbral_claro_pts": RIESGO_CLARO_PTS, "historico_on": RIESGO_HISTORICO_ON,
                     "nota": "Sesgo del día: el lado hacia el que se inclinan las probabilidades publicadas. No es una previsión demostrada: del 26-oct al 11-dic el motor acertó el lado en 11 de 21 días."}
    return res

def aplicar_v610(d3, res, ruta_datos3=None):
    """Publica la v6.10 y guarda como contraste la v6.9.1 (dias[].prob_v691) y la v6.10 con contagio (dias[].prob_v610_contagio).
    Deja en d3 lo necesario para repetir el cálculo."""
    import os
    if str(d3.get("corte", "")) < FECHA_V610: return res
    srf = []
    if ruta_datos3:
        r1 = os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos1.json")
        if os.path.exists(r1): srf = sorted((x["fecha"], x["aceptado_bn"]) for x in _load(r1).get("srf", []) if x.get("aceptado_bn") is not None)
    absorbe = bool(srf) and srf[-1][1] >= V610_SRF_BN
    contagio, antes = contagio_semana(res), {x["fecha"]: x for x in res["dias"]}
    d3["probabilidades"] = V610
    empuje = V610_ABSORBE if absorbe else V610_CONTAGIO
    sombra = {x["fecha"]: x["prob"] for x in calcular({**d3, "dias": [{**d, "empuje_contagio": empuje if d["fecha"] in contagio else 0.0} for d in d3["dias"]]})["dias"]}
    for d in d3["dias"]: d["empuje_contagio"] = 0.0        # lo publicado va sin contagio
    n = calcular(d3)
    for x in n["dias"]:
        v = antes[x["fecha"]]; x["prob_v691"] = dict(v["prob"]); x["prob_v610_contagio"] = dict(sombra[x["fecha"]])
        x["catalizadores_caja"] = catalizadores_caja(v)     # la tensión prevista (P-065) se sigue evaluando igual
        if "liquidez" in v: x["liquidez"] = v["liquidez"]
    if not srf: n["avisos"].append("v6.10: sin dato de SRF en datos1; el contagio en sombra se calcula sin mirar si la Fed lo absorbe")
    n["liquidez"] = res.get("liquidez"); n["motor_publicado"] = V610; n["srf_absorbe"] = absorbe
    n["nota_v610"] = "v6.10: la tensión de liquidez no empuja a off y el lado va encogido hacia el histórico. De contraste, sin publicar: la v6.9.1 (prob_v691) y la v6.10 con contagio (prob_v610_contagio)."
    return n

def evaluar_v610(filas, d3_prev):
    """v6.10 publicada frente a la v6.9.1 y a la v6.10 con contagio, con los mismos días: Brier de lado (con laterales) y de 3 clases."""
    fl, r = {f["fecha"]: f for f in filas}, {"v6.10": ([], [], []), "v6.9.1": ([], [], []), "v6.10 con contagio": ([], [], [])}
    for x in d3_prev.get("resultado", {}).get("dias", []):
        f = fl.get(x["fecha"])
        if not f or not x.get("prob_v691") or not x.get("prob_v610_contagio"): continue
        for k, p in (("v6.10", x["prob"]), ("v6.9.1", x["prob_v691"]), ("v6.10 con contagio", x["prob_v610_contagio"])):
            if f["resultado"] in ("on", "neu", "off"): r[k][0].append(brier(p, f["resultado"]))
            if f.get("lado_real"): r[k][1].append(f["peso_lado"] * brier_lado(p, f["lado_real"])); r[k][2].append(f["peso_lado"])
    return {k: {"brier": round(sum(a) / len(a), 4) if a else None, "brier_lado": round(sum(b) / sum(w), 4) if w else None, "dias": len(a), "dias_lado": len(b)} for k, (a, b, w) in r.items()}

def evaluar_riesgo(filas, d3_prev):
    """¿Acabó el día en el lado que dijimos? Cuentan los laterales. Referencia: decir siempre on."""
    real = {f["fecha"]: f.get("lado_real") for f in filas}
    dias = [{"fecha": x["fecha"], "dijimos": x["riesgo"]["estado"], "real": real.get(x["fecha"]) or "pendiente", "acierto": (x["riesgo"]["lado"] == real[x["fecha"]]) if real.get(x["fecha"]) else None}
            for x in d3_prev.get("resultado", {}).get("dias", []) if (x.get("riesgo") or {}).get("lado")]
    ok_ = [d for d in dias if d["acierto"] is not None]
    return {"dias": dias, "puntuados": len(ok_), "aciertos": sum(d["acierto"] for d in ok_), "aciertos_siempre_on": sum(d["real"] == "on" for d in ok_)}

def evaluar_liquidez(d3, d3_prev):
    obs = _tension_observada((d3.get("series") or {}).get("sofr_iorb"))
    dias, b, bf = [], [], []
    for x in d3_prev.get("resultado", {}).get("dias", []):
        l = x.get("liquidez") or {}
        if l.get("p_off") is None: continue
        o = obs.get(x["fecha"])
        r = {"fecha": x["fecha"], "estado": l["estado"], "p_off": l["p_off"], "real": "pendiente" if o is None else "off" if o["tenso"] else "on"}
        if o:
            r["sofr_iorb_pb"] = o["sofr_iorb_pb"]
            b.append((l["p_off"] / 100 - o["tenso"]) ** 2); bf.append((LIQ_FRECUENCIA / 100 - o["tenso"]) ** 2)
        dias.append(r)
    media = lambda v: round(sum(v) / len(v), 4) if v else None
    return {"dias": dias, "puntuados": len(b), "brier": media(b), "brier_frecuencia": media(bf)}

# ---------------------------------------------------------------- motor 7 (revisión del 18-dic-2026)
MOTOR7_PUBLICA = False   # 19-dic-2026, decisión de Mario: v6.9 sigue publicado y el motor 7 va EN SOMBRA (prob_m7). Criterio (cambiado el 19-dic tras el consejo 23): intensidad + lado, no RPS; ver LADO_PESOS
FECHA_MOTOR7 = "2026-12-31"   # (primer informe con motor 7: domingo 3-ene-2027, corte del viernes 1-ene) cortes desde esta fecha publican las probabilidades del motor 7; los anteriores se repiten con v6.9

def aplicar_motor7(d3, res, ruta_datos3=None):
    """Sustituye las probabilidades publicadas por las del motor 7 (P(día fuerte) con VIX + calendario; lado por
    climatología). Lo calculado con v6.9 queda en cada día como prob_v69 (contraste). Sin paquete o sin motor7.py,
    deja v6.9 y lo avisa."""
    import os, importlib.util
    res.setdefault("motor_publicado", METODO)   # final.md lo lee; en sombra o antes de FECHA_MOTOR7 es v6.9
    if str(d3.get("corte", "")) < FECHA_MOTOR7:
        return res
    aqui = os.path.dirname(os.path.abspath(__file__))
    ruta_m7 = os.path.join(aqui, "motor7.py")
    cand = [d3.get("paquete_series")] + ([os.path.join(os.path.dirname(os.path.abspath(ruta_datos3)), "datos_api", "series.csv")] if ruta_datos3 else [])
    serie = next((c for c in cand if c and os.path.exists(c)), None)
    if not os.path.exists(ruta_m7) or not serie:
        res["avisos"].append("motor 7 no aplicado (" + ("falta motor7.py" if not os.path.exists(ruta_m7) else "sin paquete: datos_api/series.csv") + f"): se publican las probabilidades {res['motor_publicado']}")
        res.setdefault("motor_publicado", METODO)
        return res
    spec = importlib.util.spec_from_file_location("motor7", ruta_m7); m7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m7)
    r7 = m7.prob(serie, str(d3["corte"]), d3)
    por_fecha = {d["fecha"]: d for d in r7["dias"] if not d.get("festivo")}
    if not MOTOR7_PUBLICA:   # sombra: se calcula y se guarda, no cambia nada de lo publicado
        for d in res["dias"]:
            x = por_fecha.get(d["fecha"])
            if x: d["prob_m7"] = dict(x["prob"]); d["p_fuerte_m7"] = x["p_fuerte"]; d["neutral_m7"] = x["neutral"]
        res["motor7_sombra"] = {k: r7[k] for k in ("version", "corte", "vix", "lado", "entrenamiento", "avisos")}
        res["nota_motor7"] = "motor 7 en sombra (prob_m7): no se publica; se puntúa junto a v6.9 por intensidad (¿día fuerte?) y lado (¿hacia dónde?), frente al 30/40/30, la base, 50/50 y 58/42"
        return res
    for d in res["dias"]:
        x = por_fecha.get(d["fecha"])
        if not x: continue
        d["prob_v69"] = d["prob"]
        d["prob"] = dict(x["prob"]); d["p_fuerte"] = x["p_fuerte"]; d["neutral_reparto"] = x["neutral"]; d["eventos_motor7"] = x["eventos"]
    res["avisos"] += [f"motor 7: {a}" for a in r7["avisos"]]
    res["motor_publicado"] = r7["version"]
    res["motor7"] = {k: r7[k] for k in ("version", "corte", "vix", "lado", "entrenamiento", "avisos")}
    res["nota_contraste"] = "prob_v69 = motor v6.9 por factores (contraste, no se publica). Reglas de actualización, escenarios y modo tensión siguen calculados con v6.9."
    if res["dias"]:
        res["dia_mas_movimiento"] = max(res["dias"], key=lambda d: d.get("p_fuerte", 0))["fecha"]
        res["dia_mas_on"] = max(res["dias"], key=lambda d: (d["prob"]["on"], -d["prob"]["off"]))["fecha"]
        res["dia_mas_off"] = max(res["dias"], key=lambda d: (d["prob"]["off"], -d["prob"]["on"]))["fecha"]
        res["dia_mas_dispersion"] = min(res["dias"], key=lambda d: d["prob"]["neu"])["fecha"]
    return res

# ---------------------------------------------------------------- métricas con laterales (revisión del 18-dic-2026)
SUAVE_LATERAL = {"lateral bajista": (0, .75, .25), "lateral alcista": (.25, .75, 0)}
def objetivo_lateral(o, tramo=None):
    return (SUAVE_LATERAL.get(tramo) if o == "neu" else None) or {"on": (1, 0, 0), "neu": (0, 1, 0), "off": (0, 0, 1)}[o]
def rps3(p, t):
    """RPS ordenado (on > neu > off) de probabilidades en % frente a un objetivo (posiblemente suave)."""
    q = [p["on"] / 100, p["neu"] / 100, p["off"] / 100]
    c1 = q[0] - t[0]; c2 = q[0] + q[1] - t[0] - t[1]
    return (c1 * c1 + c2 * c2) / 2
def brier_lat(p, t):
    q = [p["on"] / 100, p["neu"] / 100, p["off"] / 100]
    return sum((q[i] - t[i]) ** 2 for i in range(3))

# ---------------------------------------------------------------- criterio de la sombra: intensidad + lado (19-dic-2026)
# Decisión de Mario tras el consejo 23: no se premia acertar los neutrales («nunca son neutrales, siempre hay inclinación»).
# Dos notas separadas, fijadas antes del informe del 3-ene-2027:
#  · intensidad = Brier binario de P(on)+P(off) frente a «hubo día fuerte» (on u off en la cesta)
#  · lado = Brier de P(on | hay lado) = on/(on+off) frente al lado real del día, en TODOS los días clasificados:
#    fuerte → su lado (peso 2); lateral alcista/bajista → su lado (peso 1); plano → signo de la nota de la cesta (peso 0,5).
#  Referencias del lado: 50/50 y 58/42 (on_si_fuerte histórico congelado). A los 40 días solo se descarta: si nadie gana al
#  50/50 en el lado, el informe dice «sin lado demostrado» y publica solo la intensidad. Elegir un lado pide ~150 días con lado.
LADO_PESOS = {"fuerte": 2.0, "lateral": 1.0, "plano": 0.5}
LADO_REFERENCIAS = {"50_50": 0.50, "58_42": 0.58}
def lado_real(o, cesta):
    """(lado, peso) del día según la cesta, o None si no hay forma de saberlo."""
    if o in ("on", "off"): return o, LADO_PESOS["fuerte"]
    if o != "neu": return None
    tramo = (cesta or {}).get("tramo"); nota = (cesta or {}).get("nota")
    if tramo == "lateral alcista": return "on", LADO_PESOS["lateral"]
    if tramo == "lateral bajista": return "off", LADO_PESOS["lateral"]
    if nota is not None and nota != 0: return ("on" if nota > 0 else "off"), LADO_PESOS["plano"]
    return None
def brier_intensidad(p, o):
    return ((p["on"] + p["off"]) / 100 - (1.0 if o in ("on", "off") else 0.0)) ** 2
def brier_lado(p, lado):
    q = p["on"] / (p["on"] + p["off"]) if (p["on"] + p["off"]) > 0 else 0.5
    return (q - (1.0 if lado == "on" else 0.0)) ** 2

# ---------------------------------------------------------------- aprendizaje (P-020)
# Mide si "lo que dijimos" coincidió con lo que pasó y aprende de ello. Nunca cambia nada solo:
# cuando la evidencia supera los umbrales de muestra, devuelve una propuesta con su porqué.
# El motor ya es una neurona softmax (s = intercepto + 0,2·puntos); aprender = ajustar esos pesos a los resultados,
# con un prior fuerte hacia los pesos vigentes para no sobreajustar con pocas semanas.
MIN_DIAS_DIRECCION = 10     # días con movimiento (on/off) para juzgar la dirección
MIN_DIAS_CALIBRACION = 20   # días puntuados para juzgar la calibración global
MIN_DIAS_FACTOR = 8         # días con un factor activo para juzgarlo
MIN_DIAS_AJUSTE = 30        # días con componentes para proponer pesos nuevos
MIN_AJUSTES_MANUALES = 4    # días con ajuste del analista para juzgar los ajustes
UMBRAL_LR = 14.07           # razón de verosimilitud (χ² 7 g.l., p < 0,05) para proponer pesos nuevos

def lado_emitido(p):
    d = p["on"] - p["off"]
    return "on" if d > 0 else "off" if d < 0 else "eq"

CAUSAS = ("liquidez", "sector", "oferta_acciones", "politico_macro", "desconocida", "otra")   # P-036: oferta_acciones

def causa_dia(o, delta_pb, causa_analista=None, motivo=None):
    """P-025 (interno, no va a la web): causa de un día on/off. Manda la del analista; si no hay,
    'liquidez' cuando el funding se movió en la misma dirección ese día (SOFR−IORB ≥ +1 pb en un off,
    ≤ −1 pb en un on) y 'otra' si no."""
    auto = None
    if delta_pb is not None:
        auto = "liquidez" if (delta_pb >= 1 if o == "off" else delta_pb <= -1) else "otra"
    c = causa_analista if causa_analista in CAUSAS else (auto or "desconocida")
    r = {"causa": c, "causa_fuente": "analista" if causa_analista in CAUSAS else "automática", "funding_delta_pb": delta_pb, "causa_auto": auto}
    if motivo: r["causa_motivo"] = motivo
    return r

LATERAL_UMBRAL_PCT = 0.25   # S&P 500: día lateral con sesgo si |%| ≥ 0,25 (la mitad del umbral de 0,5 % de clasificar)

def tramo_lateral(spx):
    """Etiqueta de un día neutral: lateral alcista / lateral bajista / lateral, según el S&P 500."""
    if spx is None: return "lateral"
    return "lateral alcista" if spx >= LATERAL_UMBRAL_PCT else "lateral bajista" if spx <= -LATERAL_UMBRAL_PCT else "lateral"

def evaluar_direccion(filas, prev_dias):
    """Tabla de aciertos de dirección: lo que dijimos (el lado que iba por delante, on u off) frente a lo que pasó."""
    out, c = [], {"acierto": 0, "al_reves": 0, "neutral": 0, "nc": 0, "sin_direccion": 0}
    for f in filas:
        pd_ = prev_dias.get(f["fecha"]) or {}
        p = f.get("prob_emitida") or pd_.get("prob")
        if not p: continue
        lado, o = lado_emitido(p), f["resultado"]
        v = ("nc" if o == "nc" else "neutral" if o == "neu" else "sin_direccion" if lado == "eq"
             else "acierto" if lado == o else "al_reves")
        c[v] += 1
        x = {"fecha": f["fecha"], "prob": {k: p[k] for k in ("on", "neu", "off")}, "dijimos": lado,
             "margen_pts": abs(p["on"] - p["off"]), "resultado": o, "veredicto": v}
        aj = pd_.get("ajuste_manual")
        if isinstance(aj, dict) and isinstance(aj.get("motor"), list):
            pm = dict(zip(("on", "neu", "off"), aj["motor"]))
            x["manual"] = {"motor": pm, "dijo_motor": lado_emitido(pm)}
            if o != "nc":
                x["manual"].update({"brier_motor": round(brier(pm, o), 4), "brier_publicado": round(brier(p, o), 4)})
        if o in ("on", "off") and f.get("causa"):
            x["causa"] = f["causa"]
            if v == "acierto": x["con_causa"] = f["causa"] == "liquidez"
        if o == "neu":
            x["tramo"] = (f.get("cesta") or {}).get("tramo") or tramo_lateral(f.get("spx_pct"))
            if lado in ("on", "off") and x["tramo"] != "lateral":
                x["inclinacion"] = "a favor" if (lado == "on") == (x["tramo"] == "lateral alcista") else "en contra"
        pv = (f.get("cesta") or {}).get("provisional") if o == "nc" else None
        if pv:   # P-038: veredicto provisional sin el canal de crédito; no cuenta en el recuento ni en los aciertos
            po = pv["resultado"]
            y = {"resultado": po, "veredicto": "neutral" if po == "neu" else "sin_direccion" if lado == "eq" else "acierto" if lado == po else "al_reves",
                 "nota": pv.get("nota"), "faltan": pv.get("faltan", [])}
            if po == "neu":
                y["tramo"] = pv.get("tramo") or "lateral"
                if lado in ("on", "off") and y["tramo"] != "lateral":
                    y["inclinacion"] = "a favor" if (lado == "on") == (y["tramo"] == "lateral alcista") else "en contra"
            x["provisional"] = y
        out.append(x)
    mov = c["acierto"] + c["al_reves"]
    lat = [x for x in out if x["veredicto"] == "neutral"]
    resumen = {"fuertes": {"acertados": c["acierto"], "total": mov},
               "laterales": {"acertados": sum(1 for x in lat if x.get("inclinacion") == "a favor"),
                             "total": sum(1 for x in lat if x.get("inclinacion")), "planos": sum(1 for x in lat if not x.get("inclinacion"))},
               "aciertos_sin_causa": sum(1 for x in out if x.get("con_causa") is False)}
    return {"dias": out, "recuento": c, "dias_con_movimiento": mov, "resumen": resumen,
            "tasa_acierto": round(c["acierto"] / mov, 3) if mov else None,
            "nota": "Dirección = el lado (on u off) con más probabilidad emitida. Los días laterales (neutrales) y no clasificables no cuentan como acierto ni fallo; el lateral se etiqueta alcista o bajista si el S&P 500 se movió ≥ 0,25 % y se indica si se inclinó a favor o en contra de lo que dijimos."}

def _registro_factores(d3, res):
    """Factores activos y componentes de puntos de cada día emitido (para aprender después)."""
    fondo_sem = [t["id"] for t in res.get("fondo", {}).get("traza", [])]
    por_fecha = {d.get("fecha"): d for d in d3.get("dias", [])}
    out = []
    for x in res.get("dias", []):
        d = por_fecha.get(x["fecha"], {})
        r = {"fecha": x["fecha"], "prob": x["prob"], "base": res.get("base"), "modo": x["modo"], "confianza": x["confianza"],
             "fondo": [t["id"] for t in x["fondo_traza"] if isinstance(t, dict) and t.get("id")] if isinstance(x.get("fondo_traza"), list) else fondo_sem,
             "fondo_semana": fondo_sem, "dispersion": [e["id"] if isinstance(e, dict) else e for e in d.get("dispersion", [])],
             "direccion": [t["id"] for t in x.get("traza_direccion", []) if t.get("pts")],
             "componentes": {"fondo_off": x["fondo_off"], "fondo_on": x["fondo_on"], "disp": x["dispersion"],
                             "dir_off": x["dir_off"], "dir_on": x["dir_on"]}}
        aj = x.get("ajuste_manual")
        if isinstance(aj, dict) and isinstance(aj.get("motor"), list): r["motor"] = aj["motor"]
        out.append(r)
    return out

def dataset_aprendizaje(hist):
    """Une cada día emitido con su resultado (que llega una semana después, en resultados_rev)."""
    emit, resu, excl, causas = {}, {}, set(), {}
    for s in hist.get("semanas", []):
        for p in s.get("prob_emitidas", []):
            emit.setdefault(p["fecha"], {"fecha": p["fecha"], "prob": {k: p[k] for k in ("on", "neu", "off")},
                                         "base": s.get("base_usada")})
        for f in s.get("factores_dias", []): emit[f["fecha"]] = {**emit.get(f["fecha"], {}), **f}
        for d in (s.get("direccion_rev") or {}).get("dias", []):
            if d.get("causa"): causas[d["fecha"]] = d["causa"]   # v6.9.1: la causa se anota; ya no excluye el día (antes P-025 sesgaba la muestra)
            emit.setdefault(d["fecha"], {"fecha": d["fecha"], "prob": d["prob"]})
            if d.get("manual"): emit[d["fecha"]].setdefault("motor", [d["manual"]["motor"][k] for k in ("on", "neu", "off")])
            resu.setdefault(d["fecha"], d["resultado"])
        for r in s.get("resultados_rev", []): resu[r["fecha"]] = r["resultado"]
    return [{**emit[f], "resultado": resu[f], **({"causa": causas[f]} if f in causas else {})}
            for f in sorted(emit) if resu.get(f) in ("on", "neu", "off") and f not in excl]

def _modelo_dia(th, r):
    a_on, a_off, k_fo, k_fn, k_d, k_do, k_dn = th
    c = r["componentes"]
    s_on = a_on + k_fn * c["fondo_on"] + k_d * c["disp"] + k_dn * c["dir_on"]
    s_off = a_off + k_fo * c["fondo_off"] + k_d * c["disp"] + k_do * c["dir_off"]
    m = max(s_on, 0.0, s_off)
    e = (math.exp(s_on - m), math.exp(-m), math.exp(s_off - m))
    t = sum(e); mod = [x / t for x in e]
    b = [v / 100.0 for v in (r.get("base") or BASE_INICIAL)]
    w = PESOS[r.get("confianza", "alta")][1 if r.get("modo") == "tensión" else 0]
    return [w * mod[i] + (1 - w) * b[i] for i in range(3)]

def ajustar_pesos(datos, iters=3000, lr=0.05):
    """Máxima verosimilitud con prior gaussiano hacia los pesos vigentes (σ 0,5 en interceptos, 0,1 en pendientes)."""
    rs = [r for r in datos if r.get("componentes")]
    if not rs: return None
    b = rs[-1].get("base") or list(BASE_INICIAL)
    th0 = [math.log(b[0] / b[1]), math.log(b[2] / b[1]), 0.2, 0.2, 0.2, 0.2, 0.2]
    sig = [0.5, 0.5, 0.1, 0.1, 0.1, 0.1, 0.1]
    idx = {"on": 0, "neu": 1, "off": 2}
    nll = lambda th: -sum(math.log(max(1e-9, _modelo_dia(th, r)[idx[r["resultado"]]])) for r in rs)
    obj = lambda th: nll(th) + sum(((th[i] - th0[i]) / sig[i]) ** 2 / 2 for i in range(7))
    th = list(th0)
    for _ in range(iters):
        g = []
        for i in range(7):
            h = 1e-5; tp = list(th); tp[i] += h; tm = list(th); tm[i] -= h
            g.append((obj(tp) - obj(tm)) / (2 * h))
        th = [th[i] - lr * sig[i] ** 2 * g[i] for i in range(7)]
    lr_stat = 2 * (nll(th0) - nll(th))
    nombres = ["intercepto_on", "intercepto_off", "pts_fondo_off", "pts_fondo_on", "pts_dispersion", "pts_direccion_off", "pts_direccion_on"]
    return {"n": len(rs), "vigente": dict(zip(nombres, [round(x, 4) for x in th0])),
            "aprendido": dict(zip(nombres, [round(x, 4) for x in th])),
            "logverosimilitud_vigente": round(-nll(th0), 3), "logverosimilitud_aprendida": round(-nll(th), 3),
            "razon_verosimilitud": round(lr_stat, 3)}

def aprendizaje(hist):
    """Diagnóstico acumulado: dirección, calibración, factores, ajustes manuales y pesos aprendidos, con señales de cambio."""
    datos = dataset_aprendizaje(hist)
    media = lambda v: round(sum(v) / len(v), 2) if v else None
    out = {"dias_puntuados": len(datos), "desde": datos[0]["fecha"] if datos else None, "hasta": datos[-1]["fecha"] if datos else None}
    # 1. dirección
    mov = [r for r in datos if r["resultado"] in ("on", "off") and lado_emitido(r["prob"]) != "eq"]
    ac = [r for r in mov if lado_emitido(r["prob"]) == r["resultado"]]
    ult = mov[-MIN_DIAS_DIRECCION:]
    out["direccion"] = {"dias_con_movimiento": len(mov), "aciertos": len(ac), "tasa": round(len(ac) / len(mov), 3) if mov else None,
                        "tasa_ultimos": round(sum(1 for r in ult if lado_emitido(r["prob"]) == r["resultado"]) / len(ult), 3) if ult else None,
                        "al_reves": [r["fecha"] for r in mov if lado_emitido(r["prob"]) != r["resultado"]]}
    # 2. calibración
    cal = {}
    for k in ("on", "neu", "off"):
        cal[k] = {"prob_media": media([r["prob"][k] for r in datos]),
                  "frecuencia": round(100 * sum(1 for r in datos if r["resultado"] == k) / len(datos), 1) if datos else None}
    out["calibracion"] = cal
    out["brier"] = {"emitido": round(media([brier(r["prob"], r["resultado"]) for r in datos]) or 0, 4) if datos else None}
    # 3. factores
    fac = defaultdict(list)
    for r in datos:
        for fid in set(r.get("fondo", []) + r.get("dispersion", []) + r.get("direccion", [])): fac[fid].append(r)
    out["factores"] = {f: {"n": len(v), "off_predicho": media([r["prob"]["off"] for r in v]),
                           "off_observado": round(100 * sum(1 for r in v if r["resultado"] == "off") / len(v), 1),
                           "on_predicho": media([r["prob"]["on"] for r in v]),
                           "on_observado": round(100 * sum(1 for r in v if r["resultado"] == "on") / len(v), 1),
                           "muestra": "suficiente" if len(v) >= MIN_DIAS_FACTOR else "pequeña"} for f, v in sorted(fac.items())}
    # 4. ajustes manuales
    man = [r for r in datos if r.get("motor")]
    out["ajustes_manuales"] = {"n": len(man), "dias": [{"fecha": r["fecha"], "resultado": r["resultado"],
                                                        "brier_publicado": round(brier(r["prob"], r["resultado"]), 4),
                                                        "brier_motor": round(brier(dict(zip(("on", "neu", "off"), r["motor"])), r["resultado"]), 4)} for r in man]}
    # 5. pesos aprendidos (neurona softmax del motor)
    out["pesos"] = ajustar_pesos(datos) if sum(1 for r in datos if r.get("componentes")) >= 3 else None
    # 6. causa de los días fuertes (solo se cuenta; desde v6.9.1 no saca días de la muestra)
    cz = defaultdict(int)
    for r in datos:
        if r["resultado"] in ("on", "off"): cz[f'{r["resultado"]}:{r.get("causa") or "sin_causa"}'] += 1
    out["causas_dias_fuertes"] = dict(sorted(cz.items()))
    # 7. P-065: funding acertado frente a transmisión a los activos, acumulado
    fr = [s_["funding_rev"] for s_ in hist.get("semanas", []) if s_.get("funding_rev")]
    out["funding_transmision"] = {"semanas": len(fr),
        "funding_acertados": sum(x["funding"]["acertados"] for x in fr), "funding_previstos": sum(x["funding"]["previstos"] for x in fr),
        "sorpresas": sum(x["funding"]["sorpresas"] for x in fr),
        "dias_tensos": sum(x["transmision"]["dias_tensos"] for x in fr), "tensos_off": sum(x["transmision"]["off"] for x in fr)}
    out["senales"] = senales_aprendizaje(out)
    return out

FACTORES_FUNDING = ("sofr_ge_iorb", "gc_ge_iorb", "srf_material")

def senales_aprendizaje(a):
    """Convierte el diagnóstico en propuestas solo cuando la muestra lo permite; si no, dice cuánto falta."""
    s, falta = [], []
    d = a.get("direccion", {})
    if d.get("dias_con_movimiento", 0) >= MIN_DIAS_DIRECCION:
        if d["tasa_ultimos"] is not None and d["tasa_ultimos"] < 0.5:
            s.append(f"Dirección: en los últimos {MIN_DIAS_DIRECCION} días con movimiento solo se acertó el {round(100 * d['tasa_ultimos'])} % "
                     f"(fallos al revés: {', '.join(d['al_reves'][-5:])}). Revisar qué factores de dirección y fondo estaban activos esos días.")
    else: falta.append(f"dirección: {d.get('dias_con_movimiento', 0)}/{MIN_DIAS_DIRECCION} días con movimiento")
    n = a.get("dias_puntuados", 0)
    if n >= MIN_DIAS_CALIBRACION:
        for k, t in (("off", "risk-off"), ("on", "risk-on"), ("neu", "neutral")):
            c = a["calibracion"][k]
            if c["prob_media"] is not None and abs(c["prob_media"] - c["frecuencia"]) > 10:
                s.append(f"Calibración: se emite {t} con {c['prob_media']} % de media y ocurre el {c['frecuencia']} % de los días ({n} días). "
                         f"Valorar mover la base o el peso del modelo hacia la frecuencia observada.")
    else: falta.append(f"calibración: {n}/{MIN_DIAS_CALIBRACION} días")
    for f, v in a.get("factores", {}).items():
        if v["n"] >= MIN_DIAS_FACTOR:
            for lado in ("off", "on"):
                gap = v[f"{lado}_observado"] - v[f"{lado}_predicho"]
                if abs(gap) > 15:
                    t = (f"Factor {f}: con él activo se predijo {lado} {v[f'{lado}_predicho']} % y ocurrió {v[f'{lado}_observado']} % "
                         f"({v['n']} días). Su peso parece {'corto' if gap > 0 else 'excesivo'}.")
                    ft = a.get("funding_transmision") or {}
                    if f in FACTORES_FUNDING and ft.get("funding_previstos"):   # P-065: separar diagnóstico de funding y transmisión
                        t += (f" Matiz P-065: el funding se acertó {ft['funding_acertados']} de {ft['funding_previstos']} días previstos; "
                              f"de {ft['dias_tensos']} días con funding tenso, {ft['tensos_off']} acabaron risk-off: "
                              + ("falla la transmisión a los activos, no el diagnóstico de funding." if ft["funding_acertados"] * 2 >= ft["funding_previstos"]
                                 else "falla también el diagnóstico de funding."))
                    s.append(t)
    man = a.get("ajustes_manuales", {})
    if man.get("n", 0) >= MIN_AJUSTES_MANUALES:
        peor = sum(1 for x in man["dias"] if x["brier_publicado"] > x["brier_motor"])
        if peor > man["n"] / 2:
            s.append(f"Ajustes manuales: en {peor} de {man['n']} días el ajuste del analista puntuó peor que el motor. Valorar dejar de ajustar a mano.")
    elif man.get("n"): falta.append(f"ajustes manuales: {man['n']}/{MIN_AJUSTES_MANUALES} días")
    p = a.get("pesos")
    if p and p["n"] >= MIN_DIAS_AJUSTE and p["razon_verosimilitud"] > UMBRAL_LR:
        cambios = [f"{k} {p['vigente'][k]} → {p['aprendido'][k]}" for k in p["vigente"]
                   if abs(p["aprendido"][k] - p["vigente"][k]) > 0.25 * max(abs(p["vigente"][k]), 0.1)]
        if cambios:
            s.append(f"Pesos: con {p['n']} días, los pesos aprendidos explican los resultados mejor que los vigentes "
                     f"(razón de verosimilitud {p['razon_verosimilitud']} > {UMBRAL_LR}). Cambios: {'; '.join(cambios)}.")
    elif p: falta.append(f"pesos: {p['n']}/{MIN_DIAS_AJUSTE} días")
    a["falta_muestra"] = falta
    return s

# ---------------------------------------------------------------- recalibración de la base
def recalibrar(hist):
    """base_k = (N_k + 10·prior_k) / (N + 10), con N acumulado desde la semilla; redondeo a 5."""
    n = {"on": 0, "neu": 0, "off": 0}
    for s in hist.get("semilla", []):
        for k in n: n[k] += s.get(k, 0)
    for sem in hist.get("semanas", []):
        for k in n: n[k] += sem.get("recuento", {}).get(k, 0)
    N = sum(n.values())
    pr = dict(zip(("on", "neu", "off"), PRIOR))
    raw = {k: (n[k] + PESO_PRIOR_SESIONES * pr[k] / 100) / (N + PESO_PRIOR_SESIONES) * 100 for k in n}
    on, off = r5(raw["on"]), r5(raw["off"])
    return {"N": N, "recuento": n, "sin_redondeo": {k: round(v, 2) for k, v in raw.items()},
            "base": [on, 100 - on - off, off]}

def toca_recalibrar(hist):
    ult = hist.get("ultima_recalibracion_semanas", 0)
    return len(hist.get("semanas", [])) - ult >= SEMANAS_RECALIBRACION

# ---------------------------------------------------------------- GLI proxy G3
def _d(s): return dt.date.fromisoformat(s[:10])

def _ultimo_le(serie, fecha):
    cand = [(d, v) for d, v in serie if d <= fecha]
    return cand[-1] if cand else (None, None)

def gli(inp, obj_lunes=None):
    """
    inp: {"walcl":[[fecha,millones]], "wtregen":[...], "wlrraol":[...],
          "ecb":[[viernes,millones EUR]], "boj":[[AAAA-MM-01, cientos de millones JPY]],
          "fx":[[fecha, eurusd, eurjpy]]}
    """
    s = {k: sorted((_d(a), float(b)) for a, b in inp[k]) for k in ("walcl", "wtregen", "wlrraol", "ecb", "boj")}
    fx = sorted((_d(a), float(b), float(c)) for a, b, c in inp["fx"])
    tga, rrp = dict(s["wtregen"]), dict(s["wlrraol"])
    filas = []
    for t, walcl in s["walcl"]:
        if t not in tga or t not in rrp:
            continue
        fxr = [x for x in fx if x[0] <= t]
        if not fxr: continue
        _, eurusd, eurjpy = fxr[-1]
        usdjpy = eurjpy / eurusd
        de, ecb = _ultimo_le(s["ecb"], t)
        # BoJ: dato de fin de mes M (fila fechada el día 1 de M) publicado desde el día 5 de M+1
        boj_ok = [(m, v) for m, v in s["boj"]
                  if (dt.date(m.year + (m.month == 12), m.month % 12 + 1, 5)) <= t]
        if ecb is None or not boj_ok: continue
        mb, boj = boj_ok[-1]
        fed = (walcl - tga[t] - rrp[t]) / 1000
        ecb_usd = ecb * eurusd / 1000
        boj_usd = boj * 0.1 / usdjpy
        filas.append({"fecha": t.isoformat(), "walcl": walcl, "tga": tga[t], "rrp": rrp[t],
                      "ecb_eur": ecb, "ecb_fecha": de.isoformat(), "boj_jpy": boj, "boj_mes": mb.isoformat()[:7],
                      "eurusd": eurusd, "usdjpy": round(usdjpy, 4),
                      "fed_neta": round(fed, 1), "bce": round(ecb_usd, 1), "boj": round(boj_usd, 1),
                      "gli": round(fed + ecb_usd + boj_usd, 1)})
    for i, f in enumerate(filas):
        if i >= 4:
            p = filas[i - 4]
            f["d4"] = round(f["gli"] - p["gli"], 1)
            # descomposición
            d_bal_fed = (f["walcl"] - p["walcl"]) / 1000
            d_tga = -(f["tga"] - p["tga"]) / 1000
            d_rrp = -(f["rrp"] - p["rrp"]) / 1000
            ecb_bal = (f["ecb_eur"] - p["ecb_eur"]) * f["eurusd"] / 1000
            ecb_fx = (f["bce"] - p["bce"]) - ecb_bal
            boj_bal = (f["boj_jpy"] - p["boj_jpy"]) * 0.1 / f["usdjpy"]
            boj_fx = (f["boj"] - p["boj"]) - boj_bal
            comp = {"balances": d_bal_fed + ecb_bal + boj_bal, "TGA": d_tga, "ON RRP": d_rrp,
                    "dólar": ecb_fx + boj_fx}
            f["descomposicion"] = {k: round(v, 1) for k, v in comp.items()}
            f["d4_fx_constante"] = round(d_bal_fed + d_tga + d_rrp + ecb_bal + boj_bal, 1)
            sgn = 1 if f["d4"] >= 0 else -1
            f["causa_dominante"] = max(comp, key=lambda k: sgn * comp[k])
            f["salto_boj"] = (f["boj_mes"] != p["boj_mes"]) and abs(boj_bal) > 0.5 * abs(f["d4"]) if f["d4"] else False
        if i >= 8:
            f["A"] = round(f["d4"] - filas[i - 4]["d4"], 1)
            f["estado"] = estado_gli(f["d4"], f["A"], f["gli"])
    res = {"filas": filas}
    con_estado = [f for f in filas if "estado" in f]
    if con_estado:
        res["actual"] = con_estado[-1]
        res["anterior"] = con_estado[-2] if len(con_estado) > 1 else None
    if obj_lunes and con_estado:
        obj_mie = _d(obj_lunes) + dt.timedelta(days=2)
        objetivo = obj_mie - dt.timedelta(weeks=13)
        res["desplazado"] = min(con_estado, key=lambda f: abs((_d(f["fecha"]) - objetivo).days))
        res["desplazado_objetivo"] = objetivo.isoformat()
    return res

def estado_gli(d4, a, nivel):
    umbral = 0.005 * nivel
    dir_ = 0 if abs(d4) < umbral else (1 if d4 > 0 else -1)
    acc = 0 if abs(a) < umbral else (1 if a > 0 else -1)
    if dir_ == 0: return "Plano"
    if dir_ < 0: return "Contracción acelerada" if acc < 0 else "Contracción que se frena"
    return "Expansión acelerada" if acc > 0 else "Expansión que se frena"

# ---------------------------------------------------------------- fechas
def fechas(corte):
    c = _d(corte)
    dias_a_lunes = (7 - c.weekday()) % 7 or 7
    obj_l = c + dt.timedelta(days=dias_a_lunes)
    rev_l = obj_l - dt.timedelta(days=7)
    comp_l = rev_l - dt.timedelta(days=7)
    f = lambda l: [l.isoformat(), (l + dt.timedelta(days=4)).isoformat()]
    def meses_atras(d, m):
        y, mo = d.year, d.month - m
        while mo <= 0: mo += 12; y -= 1
        return dt.date(y, mo, min(d.day, 28)).isoformat()
    out = {"corte": c.isoformat(), "dia_semana": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"][c.weekday()],
           "es_fin_de_semana": c.weekday() >= 5, "comp": f(comp_l), "rev": f(rev_l), "obj": f(obj_l),
           "carpeta": f"semanas/{obj_l.isoformat()}/"}
    # marcadores para rellenar los prompts
    out["marcadores"] = {
        "CORTE": out["corte"], "DIA_SEMANA": out["dia_semana"],
        "COMP_LUNES": out["comp"][0], "COMP_VIERNES": out["comp"][1],
        "REV_LUNES": out["rev"][0], "REV_VIERNES": out["rev"][1],
        "OBJ_LUNES": out["obj"][0], "OBJ_VIERNES": out["obj"][1],
        "HACE_20_SEMANAS": (c - dt.timedelta(weeks=20)).isoformat(),
        "HACE_30_SEMANAS": (c - dt.timedelta(weeks=30)).isoformat(),
        "HACE_9_MESES": meses_atras(c, 9), "HACE_18_MESES": meses_atras(c, 18),
    }
    return out

def rellenar(plantilla, valores):
    """Sustituye {CLAVE} por su valor; avisa de marcadores sin rellenar."""
    import re
    txt = plantilla
    for k, v in valores.items():
        txt = txt.replace("{" + k + "}", str(v))
    pendientes = sorted(set(re.findall(r"\{([A-Z][A-Z0-9_]+)\}", txt)))
    return txt, pendientes

# ---------------------------------------------------------------- autotest
CONTROL_NORMAL = {(0,0):(20,50,30),(2,0):(20,45,35),(4,0):(15,45,40),(6,0):(15,40,45),(8,0):(15,30,55),
                  (10,0):(10,30,60),(12,0):(10,30,60),(2,2):(20,45,35),(4,2):(20,40,40),(0,2):(25,45,30),(0,4):(30,45,25)}
CONTROL_TENSION = {(4,0):(15,40,45),(6,0):(15,30,55),(8,0):(10,30,60),(10,0):(10,25,65),(12,0):(10,20,70),
                   (4,1):(20,35,45),(7,1):(15,30,55)}

def selftest():
    ok = True
    for tab, t in ((CONTROL_NORMAL, False), (CONTROL_TENSION, True)):
        for (po, pn), esp in tab.items():
            p = probabilidades(po, pn, t, paso=5)
            got = (p["on"], p["neu"], p["off"])
            if got != esp:
                ok = False
                print("FALLA", "tensión" if t else "normal", (po, pn), got, "esperado", esp)
    # regla de grupo: dos factores de funding 1 + 0.5 -> 1 (tope 1) en normal; 2+1=2.5 en tensión
    f = puntos_fondo([{"id": "sofr_ge_iorb"}, {"id": "fails_subiendo_sobre_media"}], False, False)
    assert f["off"] == 1.0, f
    f = puntos_fondo([{"id": "sofr_ge_iorb"}, {"id": "gc_ge_iorb"}, {"id": "srf_material"}], True, False)
    assert f["off"] == 4.0, f            # 2 + 1 + 1 = 4 (tope de grupo 4)
    f = puntos_fondo([{"id": "move_110_135"}, {"id": "hy_ge_15"}, {"id": "gli_contraccion_acelerada"}], False, False)
    assert f["off"] == 2.0, f            # tope del lado 2
    # recalibración con la semilla del v6 (16/58/26 sobre 19 sesiones) reproduce 20/50/30
    assert recalibrar({"semilla": [{"on": 3, "neu": 11, "off": 5}]})["base"] == [20, 50, 30]
    # fechas
    assert fechas("2026-10-11")["obj"] == ["2026-10-12", "2026-10-16"]
    assert fechas("2026-10-11")["rev"] == ["2026-10-05", "2026-10-09"]
    assert puntos_dia({"dispersion": [{"id": "qra"}, {"id": "sub_10y_30y"}, {"id": "sub_5y_7y"}]}, False)[0] == 3.5
    d = {"fondo": [{"id": "gli_contraccion_acelerada"}], "dias": [{"fecha": "x"}], "gli": {"puntua": {"fuente": "proxy_desplazado"}}}
    assert calcular(d)["fondo"]["off"] == 0.0
    d["gli"]["puntua"]["fuente"] = "captura"
    assert calcular(d)["fondo"]["off"] == 1.0
    d = {"dias": [{"fecha": "x", "direccion": [{"id": "settle_neto_absorcion20"}]}]}
    assert calcular(d)["dias"][0]["dir_off"] == 0.0                      # sin presión ni sensibilidad
    d["sensibilidad_settlement"] = {"activa": True}
    assert calcular(d)["dias"][0]["dir_off"] == 2.0                      # P-004: sensibilidad basta
    assert calcular({"dias": [{"fecha": "x", "direccion": [{"id": "settle_neto_inyeccion20"}]}]})["dias"][0]["dir_on"] == 1.0
    assert clasificar_pista(-0.8, 0.7) == "off" and clasificar_pista(0.2, 0.7) == "neu"
    # P-012: presión sin 2.ª capa → normal; con MOVE 110–135 → tensión
    d = {"modo_tension": {"por_funding": True}, "fondo": [{"id": "sofr_ge_iorb"}], "dias": [{"fecha": "x"}]}
    assert calcular(d)["modo"] == "normal"
    d["fondo"].append({"id": "move_110_135"}); assert calcular(d)["modo"] == "tensión"
    # P-014: probabilidades exactas y sin empate cuando el cálculo inclina
    p = probabilidades(4, 3, False, "alta", (25, 50, 25)); assert p["off"] > p["on"] and p["on"] + p["neu"] + p["off"] == 100
    assert probabilidades(0, 0, False, "alta", (25, 50, 25))["empate_sin_direccion"]
    assert clasificar(-0.6, 6, None) == "off" and clasificar(0.1, 1, 1) == "neu" and clasificar(0.6, None, 1) == "nc"
    # P-021 / P-022: funding solo con catalizador de caja; festivo de bonos = base
    d = {"fondo": [{"id": "sofr_ge_iorb"}, {"id": "hy_ge_15"}], "dias": [{"fecha": "a"}, {"fecha": "b", "direccion": [{"id": "settle_neto_absorcion20"}]}, {"fecha": "c", "bonos_abierto": False}]}
    r = calcular(d)["dias"]; assert r[0]["fondo_off"] == 1.0 and r[1]["fondo_off"] == 2.0 and r[2]["fondo_off"] == 0.0, r
    # días laterales: alcista / bajista / lateral y si se inclinaron a favor o en contra
    t = evaluar_direccion([{"fecha": "z", "resultado": "neu", "spx_pct": -0.4, "prob_emitida": {"on": 34, "neu": 40, "off": 26}},
                           {"fecha": "w", "resultado": "neu", "spx_pct": 0.1, "prob_emitida": {"on": 20, "neu": 40, "off": 40}}], {})
    assert t["dias"][0]["tramo"] == "lateral bajista" and t["dias"][0]["inclinacion"] == "en contra" and t["dias"][1]["tramo"] == "lateral" and "inclinacion" not in t["dias"][1]
    # P-025: causa del día (manda el analista; si no, el funding de ese día) y resumen fuertes/laterales
    assert causa_dia("off", -2)["causa"] == "otra" and causa_dia("off", 2)["causa"] == "liquidez" and causa_dia("on", -3, "politico_macro")["causa"] == "politico_macro"
    t = evaluar_direccion([{"fecha": "a", "resultado": "off", "causa": "sector", "prob_emitida": {"on": 20, "neu": 40, "off": 40}}], {})
    assert t["dias"][0]["con_causa"] is False and t["resumen"]["fuertes"] == {"acertados": 1, "total": 1} and t["resumen"]["aciertos_sin_causa"] == 1
    # P-026: cesta por canales
    c = clasificar_cesta({"rut_pct": -3, "spx_pct": -2, "ndx_pct": -3, "hy_pb": 12, "move_pct": 6, "audjpy_pct": -1})
    assert c["resultado"] == "off" and len(c["canales"]) == 4, c
    c = clasificar_cesta({"ndx_pct": -4, "rut_pct": 0.2, "spx_pct": -0.3, "hy_pb": 0, "move_pct": 0, "audjpy_pct": 0.1})
    assert c["resultado"] == "neu" and c["tramo"] == "lateral", c   # caída solo de un canal: se diluye
    pv = clasificar_cesta({"spx_pct": -0.4, "ndx_pct": -1.2, "rut_pct": -0.3, "move_pct": 0.4, "audjpy_pct": -0.65, "dxy_pct": 0.23, "vix_pct": 3.2, "oro_cobre_pct": 2.2}, provisional=True)
    assert pv["resultado"] == "neu" and pv["tramo"] == "lateral bajista", pv   # P-038
    t = evaluar_direccion([{"fecha": "a", "resultado": "nc", "cesta": {"resultado": "nc", "provisional": pv}, "prob_emitida": {"on": 24, "neu": 43, "off": 33}}], {})
    assert t["dias"][0]["provisional"]["inclinacion"] == "a favor" and t["recuento"]["nc"] == 1, t
    assert clasificar_cesta({"spx_pct": 1})["resultado"] == "nc" and clasificar_cesta({"spx_pct": 1, "move_pct": -5, "audjpy_pct": 1})["resultado"] == "nc"
    # P-020: tabla de dirección y aprendizaje sin datos
    t = evaluar_direccion([{"fecha": "x", "resultado": "off", "prob_emitida": {"on": 20, "neu": 40, "off": 40}},
                           {"fecha": "y", "resultado": "on", "prob_emitida": {"on": 20, "neu": 40, "off": 40}}], {})
    assert t["recuento"]["acierto"] == 1 and t["recuento"]["al_reves"] == 1 and t["tasa_acierto"] == 0.5
    assert aprendizaje({})["senales"] == []
    # v6.9.1: el aprendizaje no saca de la muestra los días fuertes sin causa «liquidez»
    h_ = {"semanas": [{"prob_emitidas": [{"fecha": "2026-01-05", "on": 20, "neu": 40, "off": 40}],
                       "direccion_rev": {"dias": [{"fecha": "2026-01-05", "prob": {"on": 20, "neu": 40, "off": 40}, "resultado": "off", "causa": "sector"}]},
                       "resultados_rev": [{"fecha": "2026-01-05", "resultado": "off"}]}]}
    assert len(dataset_aprendizaje(h_)) == 1 and dataset_aprendizaje(h_)[0]["causa"] == "sector"
    # v6.9.1: la evaluación usa lo publicado si difiere de datos3 (caso 10-dic)
    d3p_ = {"resultado": {"base": [20, 60, 20], "dias": [{"fecha": "2026-01-05", "prob": {"on": 35, "neu": 31, "off": 34}}]}}
    d3_ = {"evaluacion_rev": {"dias": [{"fecha": "2026-01-05", "spx_pct": -2, "rsp_pct": -2, "ndx_pct": -2, "rut_pct": -2, "hy_pb": 20, "ccc_pb": 40,
                                         "move_pct": 8, "dxy_pct": 1, "vix_pct": 20}]}}
    ev_ = evaluar(d3_, d3p_, {"2026-01-05": {"fecha": "2026-01-05", "on": 33, "neu": 41, "off": 26}})
    assert ev_["dias"][0]["prob_emitida"] == {"on": 33, "neu": 41, "off": 26} and ev_["prob_distinta_de_datos3"] == ["2026-01-05"]
    assert "funding" in ev_ and evaluar(d3_, d3p_)["dias"][0]["prob_emitida"]["on"] == 35
    # 22-dic-2026: liquidez on/off por día. Una subida bajo el IORB no es tensión; las probabilidades de los activos no cambian
    assert not es_tenso(-10, 4) and es_tenso(0, 2) and es_tenso(5, 0) and not es_tenso(3, 0)
    dl_ = {"corte": "2027-01-01", "series": {"sofr_iorb": [{"fecha": "2026-12-29", "pb": 1}, {"fecha": "2026-12-30", "pb": 2}]},
           "dias": [{"fecha": f"2027-01-0{i}"} for i in (4, 5)] + [{"fecha": "2026-12-31"}, {"fecha": "2027-01-18"}]}
    antes_ = calcular(dl_); rl_ = aplicar_liquidez(dl_, calcular(dl_))
    assert [x["liquidez"]["p_off"] for x in rl_["dias"]] == [11, 11, 11, None] and [x["liquidez"].get("contagia") for x in rl_["dias"][:3]] == [True, False, True], rl_["dias"]
    # la marca es la señal del informe (P-065): catalizador de caja con puntos o ventana de presión confirmada; un catalizador a 0 no marca
    rm_ = aplicar_liquidez({"corte": "2027-01-01", "series": {"sofr_iorb": [{"fecha": "2026-12-29", "pb": 1}, {"fecha": "2026-12-30", "pb": 6}]},
        "presion_funding": {"confirmada": True, "ventana": "fin de mes; 2027-01-05"}, "dias": []}, {"avisos": [], "dias": [
        {"fecha": "2027-01-04", "traza_direccion": [{"id": "settle_neto_absorcion20", "pts": 2}]}, {"fecha": "2027-01-05"},
        {"fecha": "2027-01-06", "traza_direccion": [{"id": "settle_neto_absorcion20", "pts": 0}]}]})
    def ses_(p, move, f="2027-01-01"):          # sesgo de la semana: 2, 1 y 0 condiciones; sin MOVE o con MOVE viejo no se calcula
        r_ = {"avisos": [], "dias": [{"fecha": "2027-01-04", "liquidez": {"nivel": {"p": p}}}, {"fecha": "2027-01-05", "liquidez": {}}]}
        return aplicar_sesgo_semana({"corte": "2027-01-01", "series": {"move": [{"fecha": f, "valor": move}, {"fecha": "2027-01-04", "valor": 999}]}}, r_)
    assert [ses_(*v)["sesgo_semana"]["p_on"] for v in ((50, 80), (50, 75), (49, 80), (10, 60))] == [41, 55, 55, 73]
    # las dos lecturas de la semana juntas: aviso solo si van a lados contrarios; con una sola o con semana mixta, no
    dos_ = lambda lec, lado, est: aplicar_dos_lecturas({"avisos": [], "trading_bias": {"riesgo": {"estado": TRADING_BIAS_FRASES[lec], "lectura": lec, "lado": lado}} if lec else {},
                                                        "sesgo_semana": {"estado": est, "p_on": 41, "p_off": 59} if est else None})["dos_lecturas"]
    assert [dos_(*v)["contradiccion"] for v in (("a favor", "on", "semana inclinada a off"), ("algo en contra", "off", "semana inclinada a on"), ("a favor", "on", "semana inclinada a on"),
            ("a favor", "on", "semana mixta"), (None, None, "semana inclinada a off"), ("a favor", "on", None))] == [True, True, False, False, False, False]
    assert dos_("a favor", "on", "semana inclinada a off")["texto"].startswith("AVISO") and "mismo lado (risk-on)" in dos_("a favor", "on", "semana inclinada a on")["texto"]
    def caso_(lec, lado, est, saldo, manda="financiación"):
        return aplicar_dos_lecturas({"avisos": [], "trading_bias": {"riesgo": {"estado": TRADING_BIAS_FRASES[lec], "lectura": lec, "lado": lado}}, "sesgo_semana": {"estado": est, "p_on": 41, "p_off": 59},
                                     "lectura_domingo": {"sesgo": {"manda": manda}, "semana": {"saldo": saldo, "saldo_pb": round(saldo * 2.1, 1)}}})["dos_lecturas"]
    on_, off_ = "semana inclinada a on", "semana inclinada a off"
    assert [(c["contradiccion"], c["caso"]) for c in (caso_("algo en contra", "off", on_, .29), caso_("algo a favor", "on", off_, -.49), caso_("algo a favor", "on", off_, -2.0), caso_("en contra", "off", on_, 5.1),
            caso_("algo en contra", "off", on_, .29, "ciclo"), caso_("algo a favor", "on", on_, -.2))] == [(False, "viento casi cero")] * 2 + [(True, "alivio y tensión"), (True, "otro choque"), (True, "otro choque"), (False, None)]
    assert "solo 0,6 pb más de lo previsto" in caso_("algo en contra", "off", on_, .29)["texto"] and "costó lo previsto" in caso_("algo en contra", "off", on_, 0.0)["texto"]
    # lectura del domingo: cuatro estados sin neutral, régimen, y sin registro no hay semana pero sí días
    import tempfile as _tf, os
    with _tf.TemporaryDirectory() as t_:
        import shutil as _sh; rg_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "registro")
        if not os.path.exists(os.path.join(rg_, "saldo_semana.py")): rg_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guiver-datos", "registro")
        if os.path.exists(os.path.join(rg_, "saldo_semana.py")):
            os.makedirs(os.path.join(t_, "sombra")); _sh.copy(os.path.join(rg_, "saldo_semana.py"), t_)
            with open(os.path.join(t_, "sombra", "nivel.csv"), "w", encoding="utf-8") as h_:
                h_.write("fecha,modo,hecho_utc,ultimo_sofr,cupones_bn,letras_bn,sin_importe,pb_previsto,p,aviso,sofr_iorb_pb,tenso\n2026-12-28,mañana,,,,,,2.0,,,1.0,\n2026-12-30,mañana,,,,,,1.0,,,-1.5,\n")
            def lec_(pb, reg=t_):
                r_ = {"avisos": [], "dias": [{"fecha": "2027-01-04", "liquidez": {"nivel": {"p": 62}}, "riesgo": {"lado": "on", "estado": "ligero risk on"}},
                                             {"fecha": "2027-01-05", "liquidez": {"nivel": {"p": 12}}, "riesgo": {"lado": "off", "estado": "risk off probable"}}]}
                return aplicar_lectura_domingo({"corte": "2027-01-01", "series": {"sofr_iorb": [{"fecha": f"2026-12-{i:02d}", "pb": pb} for i in range(1, 25)]}}, r_, None, reg)
            l_ = lec_(-1)["lectura_domingo"]
            tb_ = aplicar_trading_bias({"corte": "2027-01-01"}, lec_(-1))["trading_bias"]      # trading bias fijo (v1): on → viento a favor; nunca «bajista»
            assert tb_["riesgo"]["estado"] == "viento flojo a favor" and tb_["riesgo"]["lectura"] == "algo a favor" and tb_["filas"][0]["activo"] == "AUD/JPY" and tb_["filas"][0]["casos"]["semanas"] == 97 and tb_["dolar"]["estado"] is None and len(tb_["filas"]) == 4
            assert tb_["riesgo"]["funding_previsto"]["dias_probable"] == ["2027-01-04"] and tb_["riesgo"]["funding_previsto"]["texto"] == "funding previsto: tensión probable el 4 (máximo 62 %)" == tb_["filas"][0]["funding"]
            assert [f["activo"] for f in tb_["filas"]] == ["AUD/JPY", "NZD/JPY", "USD", "EUR/USD"] and "Nasdaq 100" in tb_["sin_fila"] and "Gold" in tb_["sin_fila"]      # sin filas «sin sesgo propio»
            tb4_ = lambda e, l: aplicar_trading_bias({}, {"avisos": [], "lectura_domingo": {"sesgo": {"lado": l, "estado": e}}})["trading_bias"]["riesgo"]
            assert [tb4_(e, l)["estado"] for e, l in (("a favor", "on"), ("algo a favor", "on"), ("algo en contra", "off"), ("en contra", "off"))] == list(TRADING_BIAS_FRASES.values())   # v2: cuatro frases
            assert tb4_("algo a favor", "on")["lectura"] == "algo a favor" and tb4_("en contra", "off")["sentido_registro"] == "bajista" and tb4_("en contra", "off")["funding_previsto"]["max_p"] is None
            assert not any(p in str([f["sesgo"] for f in tb_["filas"]] + list(TRADING_BIAS_FRASES.values())) for p in ("alcista", "bajista", "neutral", "sin sesgo (", "sin viento"))
            assert l_["semana"]["estado"] == "a favor" and l_["semana"]["saldo"] == round(-3.5 / 2.1, 2) and l_["semana"]["mediana_pb"] == -1 and "valida" not in l_["semana"], l_
            assert [(x["tension"], x["acompana"]) for x in l_["dias"]] == [("tensión probable", True), ("normal", False)], l_
            assert lec_(-10)["lectura_domingo"]["revision"]["semanas_fuertes"] == 30 and l_["sesgo"]["manda"] == "financiación" and l_["ciclo"] is None
            assert (l_["sesgo"]["estado_base"], l_["sesgo"]["estado"], l_["sesgo"]["grado"], l_["sesgo"]["lado"]) == ("a favor", "algo a favor", "amortiguado", "on"), l_["sesgo"]   # tensión prevista (62 %): un escalón
            g_ = lambda e, lado, manda, ps: graduar_por_tension({"estado": e, "lado": lado, "manda": manda, "pares": "x"}, [{"tension_p": q} for q in ps])
            assert [(g_(e, l, "financiación", [10, 55])["estado"], g_(e, l, "financiación", [10, 55])["grado"]) for e, l in (("a favor", "on"), ("algo a favor", "on"), ("algo en contra", "off"), ("en contra", "off"))] == [("algo a favor", "amortiguado"), ("algo a favor", "amortiguado"), ("en contra", "reforzado"), ("en contra", "reforzado")]
            assert g_("a favor", "on", "financiación", [10, 49])["estado"] == "a favor" and g_("a favor", "on", "financiación", [10, 49])["grado"] is None and g_("a favor", "on", "financiación", [None])["tension_prevista"] is None
            assert g_("algo en contra", "off", "ciclo", [70])["estado"] == "en contra" and "sin historia" in g_("algo en contra", "off", "ciclo", [70])["pares"] and graduar_por_tension(None, []) is None
            def cic_(io0, io1, y0, y1):          # ciclo de la Fed: aprieta solo si suben el tipo oficial y el 2 años (≥ 25 pb)
                with open(os.path.join(t_, "series.csv"), "w", encoding="utf-8") as h_:
                    h_.write("serie,fecha,valor\n" + "".join(f"IORB,2026-{1 + i // 28:02d}-{1 + i % 28:02d},{io0 if i < 5 else io1}\nDGS2,2026-{1 + i // 28:02d}-{1 + i % 28:02d},{y0 if i < 5 else y1}\n" for i in range(55)))
                return ciclo_fed(os.path.join(t_, "series.csv"), "2026-12-31")
            assert [cic_(*v)["aprieta"] for v in ((3.65, 3.9, 4.0, 4.3), (3.65, 3.65, 4.0, 4.3), (3.65, 3.9, 4.0, 4.2), (3.9, 3.65, 4.0, 3.5))] == [True, False, False, False]
            assert cic_(3.9, 3.65, 4.0, 3.5) == {"aprieta": False, "tipo_oficial": "baja", "dos_anios_pb": -50, "sesiones": 50} and ciclo_fed(None, "x") is None
            with open(os.path.join(t_, "series.csv"), "w", encoding="utf-8") as h_:      # el IORB con fines de semana y el 2 años sin ellos: mismas sesiones para los dos
                from datetime import date as d_, timedelta as td_
                f_ = [d_(2026, 9, 1) + td_(days=i) for i in range(75)]; s_ = [x for x in f_ if x.weekday() < 5]
                h_.write("serie,fecha,valor\n" + "".join(f"IORB,{x},{3.65 if x < s_[-50] else 3.9}\n" for x in f_) + "".join(f"DGS2,{x},{4.0 if x < s_[-50] else 4.3}\n" for x in s_))
            c_ = ciclo_fed(os.path.join(t_, "series.csv"), "2026-12-31"); assert c_["aprieta"] and c_["tipo_oficial"] == "sube", c_   # con días naturales salía «igual»
            assert l_["prob_lado"]["estado"] == LECTURA_PROB_LADO["algo a favor"] and l_["que_pares"] == LECTURA_QUE_PARES["algo a favor"] and l_["fija"]["semanas"] == 155 and "ON RRP" in l_["condicion"]   # v1.4
            assert set(LECTURA_PROB_LADO) - {"general"} == set(LECTURA_TABLA) == set(LECTURA_QUE_PARES)
            assert l_["guia_pares"] is GUIA_PARES and l_["pares_riesgo"] == GUIA_PARES["sirve"] and l_["pares_flojos"] == GUIA_PARES["no"] and tb_["riesgo"]["guia_pares"] is GUIA_PARES   # una sola guía de pares
            _g = [p.split(" ")[0] for k in ("sirve", "un_poco", "no") for p in GUIA_PARES[k]]; assert len(_g) == len(set(_g)) == 22 and "EURJPY" in GUIA_PARES["sirve"] and "EURGBP" in GUIA_PARES["no"]
            assert "manda tu análisis" in LECTURA_QUE_PARES["algo a favor"] == LECTURA_QUE_PARES["algo en contra"] and all(p in LECTURA_QUE_PARES["en contra"] for p in GUIA_PARES["sirve"]) and tb_["riesgo"]["que_pares"] == LECTURA_QUE_PARES["algo a favor"]
            assert not any(t in str([LECTURA_TABLA, LECTURA_CICLO_APRIETA, LECTURA_QUE_PARES]) for t in ("cruces flojos", "poco tamaño"))
            v_ = lec_(-1, os.path.join(t_, "no")); assert v_["lectura_domingo"]["prob_lado"]["estado"] is None and v_["lectura_domingo"]["que_pares"] is None
            v_ = lec_(-1, os.path.join(t_, "no")); assert v_["lectura_domingo"]["semana"] is None and v_["avisos"] and v_["lectura_domingo"]["dias"][0]["acompana"] is None
    assert ses_(50, 80)["sesgo_semana"]["estado"] == "semana inclinada a off" and not ses_(50, 80)["avisos"]
    for v in ((50, None), (50, 80, "2026-12-18")): assert "sesgo_semana" not in ses_(*v) and ses_(*v)["avisos"]
    assert [x["liquidez"]["p_off"] for x in rm_["dias"]] == [57, 57, 24] and [x["liquidez"]["estado"] for x in rm_["dias"]] == ["riesgo de off", "riesgo de off", "vigilar"], rm_
    assert [x["prob"] for x in rl_["dias"]] == [x["prob"] for x in antes_["dias"]]
    el_ = evaluar_liquidez({"series": {"sofr_iorb": [{"fecha": "2027-01-04", "pb": 6}]}}, {"resultado": rm_})
    assert el_["puntuados"] == 1 and el_["dias"][0]["real"] == "off" and el_["brier"] < el_["brier_frecuencia"], el_
    # 22-dic-2026: risk on / risk off por día. Nunca «neutral» y no toca probabilidades; el contagio está en sombra y ya no desempata
    rr_ = aplicar_riesgo({"liquidez": {"ultimo_sofr": {"fecha": "2027-01-14", "tenso": False}}, "dias": [{"fecha": f, "prob": dict(zip(("on", "neu", "off"), p)), "liquidez": l} for f, p, l in (
        ("2027-01-15", (24, 44, 32), {"estado": "riesgo de off", "p_off": 47, "contagia": True}), ("2027-01-18", (20, 60, 20), {"estado": "festivo", "p_off": None}),
        ("2027-01-19", (20, 60, 20), {"estado": "on", "p_off": 11}), ("2027-01-20", (24, 55, 21), {"estado": "on", "p_off": 11}), ("2027-01-25", (20, 60, 20), {"estado": "on", "p_off": 11}))]})["dias"]
    assert [x["riesgo"]["estado"] for x in rr_] == ["risk off probable", "cerrado", "ligero risk on", "ligero risk on", "ligero risk on"], rr_
    assert not any("contagio_off" in x["riesgo"] for x in rr_) and rr_[0]["prob"] == {"on": 24, "neu": 44, "off": 32}, rr_
    assert bolsa_abierta("2027-10-11") and not bolsa_abierta("2026-12-25")
    er_ = evaluar_riesgo([{"fecha": "2027-01-15", "lado_real": "off"}, {"fecha": "2027-01-19", "lado_real": "on"}], {"resultado": {"dias": rr_}})
    assert (er_["puntuados"], er_["aciertos"], er_["aciertos_siempre_on"]) == (2, 2, 1), er_
    # 22-dic-2026: v6.10. La liquidez no empuja a off; el contagio solo mueve la versión en sombra; el total de movimiento no cambia con el reparto
    dv_ = {"corte": "2027-01-01", "base": [20, 60, 20], "modo_tension": {"por_funding": True}, "fondo": [{"id": "sofr_ge_iorb"}, {"id": "gc_ge_iorb"}, {"id": "srf_material"}],
           "series": {"sofr_iorb": [{"fecha": "2026-12-29", "pb": 1}, {"fecha": "2026-12-30", "pb": 2}]},
           "dias": [{"fecha": "2027-01-04", "direccion": [{"id": "fin_mes"}]}, {"fecha": "2027-01-05"}, {"fecha": "2027-01-11"}]}
    va_ = calcular(dv_); vb_ = aplicar_v610(dv_, aplicar_liquidez(dv_, va_))["dias"]
    assert va_["dias"][0]["prob"]["off"] >= va_["dias"][0]["prob"]["on"] + 15 and vb_[0]["prob_v691"] == va_["dias"][0]["prob"], vb_
    assert vb_[0]["prob"]["off"] <= vb_[0]["prob"]["on"] and vb_[1]["prob"] == vb_[2]["prob"] and vb_[1]["prob_v610_contagio"]["off"] > vb_[1]["prob"]["off"] and vb_[2]["prob_v610_contagio"] == vb_[2]["prob"] and all(sum(x["prob"].values()) == 100 for x in vb_), vb_
    assert [x["prob"] for x in calcular(dv_)["dias"]] == [x["prob"] for x in vb_]
    assert aplicar_riesgo({"motor_publicado": V610, "dias": [vb_[2]]})["dias"][0]["riesgo"]["motivo"].startswith("los factores no inclinan el día")
    assert aplicar_v610({"corte": "2026-12-20"}, {"x": 1}) == {"x": 1}
    assert catalizadores_caja(vb_[0]) == catalizadores_caja(va_["dias"][0]) == ["fin_mes"] and not catalizadores_caja(vb_[1]), vb_
    e6_ = evaluar_v610([{"fecha": "2027-01-04", "resultado": "on", "lado_real": "on", "peso_lado": 1.0}], {"resultado": {"dias": vb_}})
    assert e6_["v6.10"]["dias"] == 1 and e6_["v6.10"]["brier"] < e6_["v6.9.1"]["brier"], e6_
    # P-030: MOVE ≥ 100 si venía de < 100; ≥ 110 si ya estaba en ≥ 100; 2 de 3 en subastas; TIPS exige MOVE y hawkish
    mv = lambda vals: {"move": [{"fecha": str(i), "valor": v} for i, v in enumerate(vals)]}
    assert condicion_move(mv([95, 96, 97, 98, 99, 101]))["ok"] and not condicion_move(mv([102, 99, 99, 99, 99, 105]))["ok"]
    assert condicion_move(mv([102, 99, 99, 99, 99, 110]))["ok"] and not condicion_move(mv([95, 96, 97, 98, 99, 99.5]))["ok"]
    base_d = {"series": mv([95, 96, 97, 98, 99, 101]), "fondo": [{"id": "fedwatch_hawkish"}]}
    r = calcular({**base_d, "dias": [{"fecha": "a", "direccion": [{"id": "subasta_cupon_condiciones_2de3", "previas_flojas": False}]},
                                     {"fecha": "b", "direccion": [{"id": "tips_condiciones"}]}]})["dias"]
    assert r[0]["dir_off"] == 1.0 and r[1]["dir_off"] == 0.5, r
    r = calcular({"series": mv([95, 96, 97, 98, 99, 99]), "fondo": [{"id": "fedwatch_hawkish"}],
                  "dias": [{"fecha": "a", "direccion": [{"id": "subasta_cupon_condiciones_2de3", "previas_flojas": False}]}]})["dias"]
    assert r[0]["dir_off"] == 0.0, r
    # P-035: actas con repricing
    r = calcular({"dias": [{"fecha": "a", "direccion": [{"id": "actas_repricing_hawkish", "d2y_pb": 19}, {"id": "actas_repricing_dovish", "d2y_pb": 19}]},
                           {"fecha": "b", "direccion": [{"id": "actas_repricing_hawkish", "d2y_pb": 4}, {"id": "actas_repricing_dovish", "d2y_pb": 4}]},
                           {"fecha": "c", "direccion": [{"id": "actas_repricing_hawkish", "d2y_pb": -12}, {"id": "actas_repricing_dovish", "d2y_pb": -12}]}]})["dias"]
    assert (r[0]["dir_off"], r[0]["dir_on"], r[1]["dir_off"], r[1]["dir_on"], r[2]["dir_off"], r[2]["dir_on"]) == (1.0, 0.0, 0.0, 0.0, 0.0, 2.0), r
    # P-036: oferta de acciones grande (dispersión +1, máx. 1 por día, SECONDARY → confianza baja)
    r = calcular({"dias": [{"fecha": "a", "dispersion": [{"id": "oferta_acciones", "estado": "SECONDARY"}, {"id": "oferta_acciones"}]}, {"fecha": "b"}]})["dias"]
    assert r[0]["confianza"] == "baja" and r[0]["prob"]["neu"] < r[1]["prob"]["neu"] and r[0]["dispersion"] == 1.0, r
    # P-037: estrechamiento malo del HY
    f = puntos_fondo([{"id": "hy_le_m10", "rent_delta_pb": 16}], False, False); assert f["on"] == 0.0 and f["avisos"], f
    f = puntos_fondo([{"id": "hy_le_m10", "rent_delta_pb": -5}], False, False); assert f["on"] == 1.0, f
    r = calcular({"fondo": [{"id": "hy_le_m10", "rent_delta_pb": 16}], "dias": [{"fecha": "a"}]})["dias"][0]; assert r["fondo_on"] == 0.0, r
    # P-008 y P-017
    r = calcular({"dias": [{"fecha": "a", "dispersion": [{"id": "megacaps", "estado": "SECONDARY"}]}, {"fecha": "b", "dispersion": [{"id": "megacaps", "estado": "CONFIRMED (IR)"}]}]})
    assert r["dias"][0]["confianza"] == "baja" and r["dias"][1]["confianza"] == "alta", r["dias"]
    eb = escenarios_borde({"sensibilidad_settlement": {"activa": True}, "dias": [{"fecha": "a", "direccion": [{"id": "settle_neto_absorcion20", "neto_bn": 22.998, "estado": "ESTIMATED"}]},
                                                                             {"fecha": "b", "direccion": [{"id": "settle_neto_absorcion20", "neto_bn": 33.0, "estado": "ESTIMATED"}]}]})
    assert list(eb) == ["a"] and eb["a"]["sin_factor"]["off"] < calcular({"sensibilidad_settlement": {"activa": True}, "dias": [{"fecha": "a", "direccion": [{"id": "settle_neto_absorcion20"}]}]})["dias"][0]["prob"]["off"]
    # 23-dic-2026: recompras anunciadas al lado del neto (no lo cambian), capa cash sin muestra, escenarios por dato, trading bias y avisos de tesis
    d2_ = {"obj": ["2026-12-21", "2026-12-25"], "ledger": [{"settlement": "2026-12-22", "semana": "OBJ", "familia": "Bills", "nnc_bn": -8.116}],
           "buybacks": [{"settlement": "2026-12-22", "estado": "tentativo", "tipo": "cash management", "max_bn": 12.5, "aceptado_bn": None},
                        {"settlement": "2026-12-23", "estado": "tentativo", "tipo": "liquidity", "maximo_bn": 4.0}, {"settlement": "2026-12-24", "estado": "tentativo", "tipo": "cash management", "maximo_bn": 12.5}]}
    ra_ = recompras_anunciadas(d2_)
    assert [x["neto_bn"] for x in neto_por_dia(d2_)] == [-8.116] and [(x["fecha"], x["neto_si_se_ejecuta_bn"], x["cambia_lectura"]) for x in ra_] == [("2026-12-22", -20.616, True), ("2026-12-24", -12.5, False)], ra_
    cc_ = capa_cash([{"fecha": "2026-12-08", "ledger_ok": True, "d_pb": 0, "d_tgcr_pb": 0, "nnc_neto_bn": 3.0}])
    assert cc_["senal"] == "MIXTA" and cc_["sin_muestra"] and cc_["dias"] == [] and cc_["ultimo_dia"] == "2026-12-08", cc_
    assert "sin_muestra" not in capa_cash([{"fecha": "2026-12-08", "ledger_ok": True, "d_pb": 3, "d_tgcr_pb": 0, "nnc_neto_bn": 3.0}])
    fi_ = [{"fecha": "2026-12-10", "resultado": "off", "cesta": {}, "prob_emitida": {"on": 35, "neu": 31, "off": 34}}, {"fecha": "2026-12-11", "resultado": "neu", "cesta": {"tramo": "lateral alcista"}}]
    pv_ = {"dias": [{"fecha": "2026-12-10"}], "reglas_actualizacion": [{"tipo": "macro", "evento": "IPC", "dia": "2026-12-10", "hawkish_si": "≥ 0,3 %", "dovish_si": "≤ 0,1 %"}]}
    es_ = evaluar_escenarios({"evaluacion_rev": {"datos_publicados": [{"dia": "2026-12-10", "evento": "IPC", "publicado": "0,4 %", "escenario": "hawkish"}]}}, pv_, fi_)
    assert (es_["con_dato"], es_["coinciden"], es_["reglas"][0]["lado_escenario"], es_["reglas"][0]["prob_escenario"]["off"] > es_["reglas"][0]["prob_escenario"]["on"]) == (1, 1, "off", True), es_
    assert evaluar_escenarios({}, pv_, fi_)["sin_dato"] == 1 and evaluar_sesgos(None, {}, fi_) is None
    sg_ = evaluar_sesgos({"sesgos": [{"activo": "Nasdaq 100", "sesgo": "bajista", "dias": ["2026-12-10"]}, {"activo": "USD", "sesgo": "alcista", "dias": ["2026-12-11"]},
                                    {"activo": "Bonos corto", "sesgo": "alcista"}, {"activo": "Gold", "sesgo": "alcista"}],
                          "avisos_tesis": [{"id": "t1", "si": "SOFR ≥ IORB + 5 pb"}, {"id": "t2", "si": "MOVE > 110"}]},
                         {"evaluacion_rev": {"dias": [{"fecha": "2026-12-10", "ndx_pct": -3.3, "dxy_pct": 0.2, "y2_pb": 4}, {"fecha": "2026-12-11", "ndx_pct": 1.0, "dxy_pct": -0.5, "y2_pb": 3}],
                                             "avisos_tesis": [{"id": "t1", "salto": True, "fecha": "2026-12-10"}, {"id": "t2", "salto": False}]}}, fi_)
    assert [(x["acierta_dias"], x["acierta_semana"]) for x in sg_["sesgos"]] == [(True, True), (False, False), (None, False), (None, None)], sg_["sesgos"]
    assert sg_["semana"] == {"aciertos": 1, "total": 3} and sg_["avisos_saltaron"] == 1 and [x["resultado"] for x in sg_["avisos_tesis"][0]["despues"]] == ["off", "neu"] and sg_["avisos_tesis"][1]["despues"] == []
    # P-011: día con solo buyback en el neto
    n = neto_por_dia({"rev": ["2026-11-09", "2026-11-13"], "ledger": [{"settlement": "2026-11-10", "semana": "REV", "familia": "Bills", "nnc_bn": 30.0}],
                      "buybacks": [{"settlement": "2026-11-13", "estado": "ejecutado", "aceptado_bn": 0.556}]})
    assert [x["fecha"] for x in n] == ["2026-11-10", "2026-11-13"] and n[1]["neto_bn"] == -0.556, n
    # P-010: el ledger de la semana sustituye al del historial
    f = fusionar_funding([{"fecha": "a", "bills_nnc_bn": 25.0, "bills_gross_bn": 25.0, "nnc_neto_bn": 0}], {"a": {"fecha": "a", "ledger_ok": True, "nnc_neto_bn": 0.0}})
    assert "bills_nnc_bn" not in f[0] and f[0]["nnc_neto_bn"] == 0.0, f
    # P-016 y P-007: denominador y nota por día
    assert all("sesiones_muestra" in t for t in causas_funding([])["rasgos"])
    ss = sensibilidad_settlement([{"fecha": "2026-11-0%d" % i, "d_pb": d, "d_tgcr_pb": d, "nnc_neto_bn": 30} for i, d in ((3, 2), (4, 1))], "2026-11-02")
    assert ss["dias_fuertes"] == 1 and ss["dias_solo_leves"] == 1 and "2026-11-03" in ss["nota"], ss
    print("selftest OK" if ok else "selftest CON FALLOS")
    return ok

# ---------------------------------------------------------------- funding: cuándo y por qué sube (P-001, medición)
# Solo mide y atribuye. No cambia la regla de presión de funding ni puntúa.
FESTIVOS_BONOS = {
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03",
    "2026-09-07", "2026-10-12", "2026-11-11", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05",
    "2027-09-06", "2027-10-11", "2027-11-11", "2027-11-25", "2027-12-24",
}
UMBRAL_SUBIDA_PB = 2.0

def habil(d):
    return d.weekday() < 5 and d.isoformat() not in FESTIVOS_BONOS

def _sig_habil(d):
    while not habil(d): d += dt.timedelta(days=1)
    return d

def calendario_dia(fecha):
    d = _d(fecha)
    sig = d + dt.timedelta(days=1)
    while not habil(sig): sig += dt.timedelta(days=1)
    ant = d - dt.timedelta(days=1)
    while not habil(ant): ant -= dt.timedelta(days=1)
    quince = _sig_habil(dt.date(d.year, d.month, 15))
    tax = d.month in (1, 4, 6, 9, 12) and d == quince
    return {"fin_mes": sig.month != d.month, "inicio_mes": ant.month != d.month,
            "fin_trimestre": sig.month != d.month and d.month in (3, 6, 9, 12),
            "mediados_mes": d == quince, "tax_date": tax}

def neto_por_dia(d2, semana=None):
    """P-004: flujo neto por día de settlement = Σ NNC de todas las familias − buybacks ejecutados que liquidan.
    Positivo = absorbe cash; negativo = lo inyecta. Si alguna fila del día no tiene NNC, el neto es None (n/c)."""
    dias = {}
    for l in (d2 or {}).get("ledger", []):
        if semana and l.get("semana") != semana: continue
        x = dias.setdefault(l["settlement"], {"fecha": l["settlement"], "semana": l.get("semana"), "nnc_bn": 0.0,
                                              "buyback_bn": 0.0, "completo": True, "familias": []})
        x["familias"].append(l.get("familia"))
        if l.get("nnc_bn") is None: x["completo"] = False
        else: x["nnc_bn"] += l["nnc_bn"]
    def _semana_de(f):
        for k, nombre in (("rev", "REV"), ("obj", "OBJ")):
            r = (d2 or {}).get(k)
            if r and r[0] <= f <= r[1]: return nombre
        return None
    for b in (d2 or {}).get("buybacks", []):
        if b.get("estado") != "ejecutado" or not b.get("aceptado_bn") or not b.get("settlement"): continue
        f = b["settlement"]
        if f not in dias:   # P-011: día con solo buyback (sin emisión): también cuenta en el neto
            sem = _semana_de(f)
            if sem is None or (semana and sem != semana): continue
            dias[f] = {"fecha": f, "semana": sem, "nnc_bn": 0.0, "buyback_bn": 0.0, "completo": True, "familias": [], "solo_buyback": True}
        dias[f]["buyback_bn"] += b["aceptado_bn"]
    out = []
    for f in sorted(dias):
        x = dias[f]
        x["neto_bn"] = round(x["nnc_bn"] - x["buyback_bn"], 3) if x["completo"] else None
        x["lectura"] = ("n/c" if x["neto_bn"] is None else "absorción neta" if x["neto_bn"] >= UMBRAL_NETO_BN
                        else "inyección neta" if x["neto_bn"] <= -UMBRAL_NETO_BN else "neto pequeño")
        x["nnc_bn"], x["buyback_bn"] = round(x["nnc_bn"], 3), round(x["buyback_bn"], 3)
        out.append(x)
    return out

def dias_funding(d1, d2):
    """Une, por fecha, tipos y SRF (datos1) con settlements y TGA (datos2). Una fila por día."""
    filas = {}
    for t in (d1 or {}).get("tipos", []):
        if t.get("sofr") is None or t.get("iorb") is None: continue
        filas[t["fecha"]] = {"fecha": t["fecha"], "sofr": t["sofr"], "iorb": t["iorb"],
                             "tgcr": t.get("tgcr"), "bgcr": t.get("bgcr"), "sofr_p99": t.get("sofr_p99"),
                             "sofr_vol_bn": t.get("sofr_vol_bn")}
    rev = set()
    if d2 and d2.get("rev"):
        a = _d(d2["rev"][0])
        rev = {(a + dt.timedelta(days=i)).isoformat() for i in range(5)}
    for f in rev:
        if habil(_d(f)):
            filas.setdefault(f, {"fecha": f})
            # el Cash Ledger de REV es completo por contrato: un día sin filas = día sin settlements
            if "ledger" in (d2 or {}): filas[f]["ledger_ok"] = True
    for s in (d1 or {}).get("srf", []):
        if s["fecha"] in filas: filas[s["fecha"]]["srf_bn"] = s.get("aceptado_bn")
    for s in (d1 or {}).get("onrrp", []):
        if s["fecha"] in filas: filas[s["fecha"]]["onrrp_bn"] = s.get("aceptado_bn")
    for t in (d2 or {}).get("tga", []):
        filas.setdefault(t["fecha"], {"fecha": t["fecha"]})["tga_cierre_bn"] = t.get("cierre_bn")
    for l in (d2 or {}).get("ledger", []):
        if l.get("semana") != "REV": continue
        f = filas.setdefault(l["settlement"], {"fecha": l["settlement"]})
        f["ledger_ok"] = True
        fam = l.get("familia", "")
        if fam in ("Bills", "CMB"):
            if l.get("nnc_bn") is not None: f["bills_nnc_bn"] = f.get("bills_nnc_bn", 0) + l["nnc_bn"]
            f["bills_gross_bn"] = f.get("bills_gross_bn", 0) + (l.get("gross_bn") or 0)
        else:
            if l.get("nnc_bn") is not None: f["cupones_nnc_bn"] = f.get("cupones_nnc_bn", 0) + l["nnc_bn"]
            f["cupones_gross_bn"] = f.get("cupones_gross_bn", 0) + (l.get("gross_bn") or 0)
            f["gross_10y_mas_bn"] = f.get("gross_10y_mas_bn", 0) + (l.get("gross_10y_mas_bn") or 0)
            f["tenores"] = sorted(set(f.get("tenores", [])) | {f"{fam}:{x}" if fam not in ("Cupones",) else x for x in l.get("securities", [])})
    for b in (d2 or {}).get("buybacks", []):
        if b.get("estado") == "ejecutado" and b.get("settlement") in filas and b.get("aceptado_bn"):
            f = filas[b["settlement"]]; f["buyback_bn"] = f.get("buyback_bn", 0) + b["aceptado_bn"]
    for f in filas.values():
        f.update(calendario_dia(f["fecha"]))
        if f["fecha"] in rev: f["semana_rev"] = True
        if f.get("ledger_ok"):
            # P-004: flujo NETO del día = NNC de todas las familias − buybacks que liquidan (positivo = absorbe cash)
            f["nnc_neto_bn"] = _neto(f)
    return filas

CAMPOS_LEDGER = ("bills_nnc_bn", "bills_gross_bn", "cupones_nnc_bn", "cupones_gross_bn", "gross_10y_mas_bn", "tenores",
                 "buyback_bn", "nnc_neto_bn")

def fusionar_funding(previos, nuevos):
    """Upsert: completa campos que faltaban (p. ej. el SOFR del viernes que llega T+1 la semana siguiente)."""
    out = {f["fecha"]: dict(f) for f in previos}
    for k, f in nuevos.items():
        if k not in out: out[k] = dict(f); continue
        if f.get("ledger_ok"):   # P-010: el ledger de la semana manda sobre lo que hubiera en el historial
            for c in CAMPOS_LEDGER:
                out[k].pop(c, None)
        for c, v in f.items():
            if v is not None and (out[k].get(c) is None or c in ("ledger_ok", "semana_rev", "nnc_neto_bn")):
                out[k][c] = v
    return [out[k] for k in sorted(out)]

def _neto(f):
    """Flujo neto del día (bn): NNC de bills/CMB + NNC del resto − buybacks. None si alguna familia que liquida no tiene NNC."""
    if (f.get("bills_gross_bn") and f.get("bills_nnc_bn") is None) or (f.get("cupones_gross_bn") and f.get("cupones_nnc_bn") is None):
        return None
    return round((f.get("bills_nnc_bn") or 0) + (f.get("cupones_nnc_bn") or 0) - (f.get("buyback_bn") or 0), 3)

def _derivados(serie):
    """Añade SOFR−IORB, GC−IORB, sus cambios frente a la sesión anterior publicada, ΔTGA y la marca de subida."""
    prev = prev_tga = None
    for f in serie:
        if f.get("ledger_ok") and f.get("nnc_neto_bn") is None:
            f["nnc_neto_bn"] = _neto(f)
        if f.get("sofr") is not None and f.get("iorb") is not None:
            f["sofr_iorb_pb"] = round((f["sofr"] - f["iorb"]) * 100, 1)
            if f.get("tgcr") is not None: f["tgcr_iorb_pb"] = round((f["tgcr"] - f["iorb"]) * 100, 1)
            if prev is not None:
                f["d_pb"] = round(f["sofr_iorb_pb"] - prev["sofr_iorb_pb"], 1)
                if "tgcr_iorb_pb" in f and "tgcr_iorb_pb" in prev:
                    f["d_tgcr_pb"] = round(f["tgcr_iorb_pb"] - prev["tgcr_iorb_pb"], 1)
                f["subida"] = f["d_pb"] >= UMBRAL_SUBIDA_PB or (prev["sofr_iorb_pb"] < 0 <= f["sofr_iorb_pb"])
            prev = f
        if f.get("tga_cierre_bn") is not None:
            if prev_tga is not None and (_d(f["fecha"]) - _d(prev_tga["fecha"])).days <= 4:
                f["dtga_bn"] = round(f["tga_cierre_bn"] - prev_tga["tga_cierre_bn"], 1)
            prev_tga = f
    return serie

def _causas_dia(f):
    c = []
    if (f.get("cupones_nnc_bn") or 0) >= 10:
        c.append(f'settlement cupones {", ".join(f.get("tenores", []))} NNC +{f["cupones_nnc_bn"]:.1f} bn')
    elif f.get("cupones_gross_bn"):
        c.append(f'settlement cupones {", ".join(f.get("tenores", []))} (NNC {f.get("cupones_nnc_bn", "n/c")})')
    if (f.get("bills_nnc_bn") or 0) >= 20: c.append(f'settlement bills NNC +{f["bills_nnc_bn"]:.1f} bn')
    if f.get("nnc_neto_bn") is not None and abs(f["nnc_neto_bn"]) >= UMBRAL_NETO_BN:
        c.append(("absorción" if f["nnc_neto_bn"] > 0 else "inyección") + f' neta del día {f["nnc_neto_bn"]:+.1f} bn')
    if (f.get("dtga_bn") or 0) >= 20: c.append(f'TGA +{f["dtga_bn"]:.1f} bn')
    for k, t in (("fin_mes", "fin de mes"), ("inicio_mes", "inicio de mes"), ("fin_trimestre", "fin de trimestre"),
                 ("tax_date", "tax date"), ("mediados_mes", "mediados de mes")):
        if f.get(k): c.append(t)
    if (f.get("srf_bn") or 0) >= 1: c.append(f'SRF {f["srf_bn"]:.1f} bn')
    return c or ["ninguna causa de calendario o Treasury identificada"]

RASGOS = {
    "cupones_nnc_ge10": ("Settlement de cupones con NNC ≥ 10 bn", lambda f: (f.get("cupones_nnc_bn") or 0) >= 10, lambda f: f.get("ledger_ok")),
    "bills_nnc_ge20":   ("Settlement de bills con NNC ≥ 20 bn",   lambda f: (f.get("bills_nnc_bn") or 0) >= 20,   lambda f: f.get("ledger_ok")),
    "neto_absorcion20": ("Absorción neta del día ≥ +20 bn",      lambda f: (f.get("nnc_neto_bn") or 0) >= UMBRAL_NETO_BN,  lambda f: f.get("ledger_ok")),
    "neto_inyeccion20": ("Inyección neta del día ≥ 20 bn",       lambda f: (f.get("nnc_neto_bn") or 0) <= -UMBRAL_NETO_BN, lambda f: f.get("ledger_ok")),
    "dtga_ge20":        ("TGA sube ≥ 20 bn en el día",            lambda f: (f.get("dtga_bn") or 0) >= 20,        lambda f: f.get("dtga_bn") is not None),
    "fin_mes":          ("Último día hábil del mes",              lambda f: f.get("fin_mes"),                     lambda f: True),
    "inicio_mes":       ("Primer día hábil del mes",              lambda f: f.get("inicio_mes"),                  lambda f: True),
    "mediados_mes":     ("Día 15 (o siguiente hábil)",            lambda f: f.get("mediados_mes"),                lambda f: True),
    "tax_date":         ("Tax date corporativa/estimada",         lambda f: f.get("tax_date"),                    lambda f: True),
}

def _pearson(x, y):
    n = len(x)
    if n < 8: return None
    mx, my = sum(x) / n, sum(y) / n
    sx = sum((a - mx) ** 2 for a in x) ** .5; sy = sum((b - my) ** 2 for b in y) ** .5
    return round(sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy), 2) if sx and sy else None

def causas_funding(serie):
    """Estadística acumulada: Δ(SOFR−IORB) medio con y sin cada rasgo, y qué parte de las subidas lo tenía."""
    obs = [f for f in serie if f.get("d_pb") is not None]
    subidas = [f for f in obs if f.get("subida")]
    media = lambda v: round(sum(v) / len(v), 2) if v else None
    tabla = []
    for k, (txt, tiene, medible) in RASGOS.items():
        m = [f for f in obs if medible(f)]
        con = [f["d_pb"] for f in m if tiene(f)]; sin = [f["d_pb"] for f in m if not tiene(f)]
        sub_m = [f for f in subidas if medible(f)]
        tabla.append({"rasgo": k, "descripcion": txt, "n_con": len(con), "n_sin": len(sin),
                      "d_medio_con": media(con), "d_medio_sin": media(sin),
                      "diferencia": round(media(con) - media(sin), 2) if con and sin else None,
                      "pct_subidas_con": round(100 * sum(1 for f in sub_m if tiene(f)) / len(sub_m)) if sub_m else None,
                      "sesiones_muestra": len(m), "subidas_muestra": len(sub_m),
                      "subidas_con": sum(1 for f in sub_m if tiene(f)),   # P-016: "subidas_con de subidas_muestra"
                      "muestra": "suficiente" if len(con) >= 8 else "pequeña"})
    por_tenor = defaultdict(list)
    for f in obs:
        for t in f.get("tenores", []): por_tenor[t].append(f["d_pb"])
    tramos = {"sin settlement de cupones": [], "NNC < 10": [], "NNC 10–30": [], "NNC > 30": []}
    for f in obs:
        if not f.get("ledger_ok"): continue
        n = f.get("cupones_nnc_bn")
        k = "sin settlement de cupones" if not f.get("cupones_gross_bn") else "NNC < 10" if (n or 0) < 10 else "NNC 10–30" if n <= 30 else "NNC > 30"
        tramos[k].append(f["d_pb"])
    cont = [f for f in obs if f.get("ledger_ok")]
    corr = {
        "cupones_nnc_bn": _pearson([f.get("cupones_nnc_bn") or 0 for f in cont], [f["d_pb"] for f in cont]),
        "bills_nnc_bn": _pearson([f.get("bills_nnc_bn") or 0 for f in cont], [f["d_pb"] for f in cont]),
        "nnc_neto_bn": _pearson([f.get("nnc_neto_bn") or 0 for f in cont], [f["d_pb"] for f in cont]),
        "dtga_bn": _pearson(*zip(*[(f["dtga_bn"], f["d_pb"]) for f in obs if f.get("dtga_bn") is not None])) if sum(1 for f in obs if f.get("dtga_bn") is not None) >= 8 else None,
    }
    return {"sesiones": len(obs), "subidas": len(subidas), "umbral_pb": UMBRAL_SUBIDA_PB,
            "desde": obs[0]["fecha"] if obs else None, "hasta": obs[-1]["fecha"] if obs else None,
            "rasgos": tabla,
            "por_tenor": {t: {"n": len(v), "d_medio": media(v)} for t, v in sorted(por_tenor.items())},
            "por_tramo_nnc_cupones": {k: {"n": len(v), "d_medio": media(v)} for k, v in tramos.items()},
            "correlaciones": corr,
            "nota": "Medición descriptiva: coincidencia en el día, no causalidad probada. Con menos de 8 casos por rasgo la muestra es pequeña."}

def episodios(carpeta, hist):
    c = carpeta if carpeta.endswith("/") else carpeta + "/"
    import os
    d1 = _load(c + "datos1.json") if os.path.exists(c + "datos1.json") else {}
    d2 = _load(c + "datos2.json") if os.path.exists(c + "datos2.json") else {}
    serie = _derivados(fusionar_funding(hist.get("funding_dias", []), dias_funding(d1, d2)))
    semana = [dict(f, causas=_causas_dia(f)) for f in serie if f.get("semana_rev") and f["fecha"] in
              {(_d(d2["rev"][0]) + dt.timedelta(days=i)).isoformat() for i in range(5)}] if d2.get("rev") else []
    return {"semana": semana, "acumulado": causas_funding(serie),
            "sensibilidad_settlement": sensibilidad_settlement(serie, d2.get("rev", [None])[0] if d2 else None),
            "capa_cash": capa_cash(semana)}

UMBRAL_LEVE_PB = 1.0   # P-004: "si subió" aunque siga bajo IORB; ≥1 pb es leve, ≥2 pb es subida

def _sube(f, u=UMBRAL_LEVE_PB):
    return max(f.get("d_pb") or 0, f.get("d_tgcr_pb") or 0) >= u

def _reaccion(dias):
    """Activa si algún día de absorción neta subió ≥ 2 pb, o al menos dos subieron ≥ 1 pb."""
    fuertes = [f for f in dias if _sube(f, UMBRAL_SUBIDA_PB)]
    leves = [f for f in dias if _sube(f)]
    return bool(fuertes) or len(leves) >= 2, fuertes, leves

def sensibilidad_settlement(serie, rev_lunes, sesiones=10):
    """P-004: ¿los últimos settlements con absorción neta subieron SOFR−IORB o TGCR−IORB (≥ +2 pb), aunque fuera por debajo de IORB?
    Ventana: las últimas `sesiones` con datos hasta el viernes de REV."""
    if not rev_lunes: return {"activa": False, "evidencia": [], "nota": "sin REV"}
    fin = (_d(rev_lunes) + dt.timedelta(days=4)).isoformat()
    ult = [f for f in serie if f["fecha"] <= fin and f.get("d_pb") is not None][-sesiones:]
    absor = [f for f in ult if (f.get("nnc_neto_bn") or 0) >= UMBRAL_NETO_BN]
    activa, fuertes, leves = _reaccion(absor)
    ev = [{"fecha": f["fecha"], "nnc_neto_bn": f["nnc_neto_bn"], "d_sofr_pb": f.get("d_pb"), "d_tgcr_pb": f.get("d_tgcr_pb"),
           "sofr_iorb_pb": f.get("sofr_iorb_pb"),
           "subio": "≥2 pb" if f in fuertes else "≥1 pb" if f in leves else "no"} for f in absor]
    # P-007: detalle por día y recuento de días distintos (un día fuerte no cuenta también como leve)
    fmt = lambda x: "—" if x is None else f"{x:+.0f}"
    detalle = " · ".join(f'{e["fecha"]} neto {e["nnc_neto_bn"]:+.1f} bn: SOFR {fmt(e["d_sofr_pb"])} / TGCR {fmt(e["d_tgcr_pb"])} pb ({e["subio"]})' for e in ev)
    solo_leves = [f for f in leves if f not in fuertes]
    motivo = (f"activa: {len(fuertes)} día(s) con subida ≥ 2 pb" if fuertes else
              f"activa: {len(solo_leves)} días con subida ≥ 1 pb" if activa else "inactiva: ningún día ≥ 2 pb y menos de dos ≥ 1 pb")
    return {"activa": activa, "evidencia": ev, "dias_fuertes": len(fuertes), "dias_solo_leves": len(solo_leves),
            "nota": f"{len(absor)} días de absorción neta ≥ {UMBRAL_NETO_BN:.0f} bn en las últimas {len(ult)} sesiones"
                    f"{': ' + detalle if detalle else ''}. {motivo}. "
                    f"Regla: activa si algún día sube ≥ 2 pb o al menos dos días suben ≥ 1 pb (SOFR o TGCR − IORB, aunque siga por debajo de IORB)."}

def capa_cash(semana):
    """P-004: señal objetiva de la capa Cash/settlements con los días de REV.
    CONFIRMA ESTRÉS: en los días de absorción neta ≥ 20 bn, SOFR/TGCR − IORB sube ≥ 2 pb en alguno, o ≥ 1 pb en dos
    (aunque siga bajo IORB).
    CONTRADICE ESTRÉS: hubo absorción neta ≥ 20 bn sin subidas, o inyección neta ≥ 20 bn sin subidas, y ningún día confirma.
    MIXTA: hubo subidas pero sin absorción neta grande ese día. NO CONFIRMADA: sin ledger o sin tipos."""
    dias = [f for f in semana if f.get("ledger_ok") and f.get("d_pb") is not None]
    if not dias: return {"senal": "NO CONFIRMADA", "motivo": "sin ledger de REV o sin tipos publicados"}
    absor = [f for f in dias if (f.get("nnc_neto_bn") or 0) >= UMBRAL_NETO_BN]
    activa, fuertes, leves = _reaccion(absor)
    if activa: return {"senal": "CONFIRMA ESTRÉS", "dias": [f["fecha"] for f in (fuertes or leves)]}
    grandes = [f["fecha"] for f in dias if abs(f.get("nnc_neto_bn") or 0) >= UMBRAL_NETO_BN]
    if grandes and not any(_sube(f, UMBRAL_SUBIDA_PB) for f in dias): return {"senal": "CONTRADICE ESTRÉS", "dias": grandes}
    if any(_sube(f, UMBRAL_SUBIDA_PB) for f in dias):
        return {"senal": "MIXTA", "dias": [f["fecha"] for f in dias if _sube(f, UMBRAL_SUBIDA_PB)]}
    if grandes: return {"senal": "CONTRADICE ESTRÉS", "dias": grandes}
    # P-078 (23-dic-2026): sin flujo neto ≥ 20 bn y sin subidas no hay nada que leer. La señal sigue siendo «MIXTA» para no tocar el
    # recuento de capas ni la confianza (no cambia ninguna probabilidad), pero se dice que es por falta de muestra y no por subidas.
    return {"senal": "MIXTA", "dias": [], "sin_muestra": True, "ultimo_dia": max(f["fecha"] for f in dias),
            "motivo": "sin muestra: en REV no hubo flujo neto ≥ 20 bn ni subidas ≥ 2 pb; no dice nada sobre cómo reaccionará el próximo settlement grande"}

# ---------------------------------------------------------------- resumen de datos1 para el prompt de la Parte 2
def resumen1(d1):
    """Texto fijo con las cifras diarias de datos1.json que la Parte 2 recibe junto al puente."""
    L = [f'Datos Parte 1 · corte {d1.get("corte")} · REV {d1.get("rev")} · estado funding: {d1.get("estado_funding")}']
    L.append("Tipos (fecha: SOFR / IORB / SOFR−IORB pb / TGCR / BGCR / EFFR):")
    for t in d1.get("tipos", []):
        try: sp = f'{(t["sofr"] - t["iorb"]) * 100:+.0f}'
        except Exception: sp = "n/d"
        L.append(f'  {t.get("fecha")}: {t.get("sofr")} / {t.get("iorb")} / {sp} / {t.get("tgcr")} / {t.get("bgcr")} / {t.get("effr")}')
    for k, tit in (("onrrp", "ON RRP aceptado (bn)"), ("srf", "SRF aceptado (bn)"), ("reservas", "Reservas (bn)"), ("xeurbi", "XEURBI (pb)")):
        serie = d1.get(k, [])
        if serie:
            campo = "pb" if k == "xeurbi" else ("bn" if k == "reservas" else "aceptado_bn")
            L.append(f'{tit}: ' + " · ".join(f'{x.get("fecha")} {x.get(campo)}' for x in serie))
    pf = d1.get("presion_funding") or {}
    if pf:
        L.append(f'Presión de funding (definición común): confirmada={pf.get("confirmada")} · fecha {pf.get("fecha")} · '
                 f'SOFR≥IORB={pf.get("sofr_ge_iorb")} · GC≥IORB={pf.get("gc_ge_iorb")} · SRF material={pf.get("srf_material")} · '
                 f'sesiones consecutivas={pf.get("sesiones_consecutivas")} · ventana de calendario={pf.get("en_ventana_calendario")}')
    return "\n".join(L)

# ---------------------------------------------------------------- estado de la ejecución (puntos de control y reanudación)
PASOS = (["p1.A", "p1.B", "p1.C", "p1.redactor", "p1.validar",
          "p2.A", "p2.B", "p2.C", "p2.D", "p2.E", "p2.redactor", "p2.validar",
          "p3.A", "p3.B", "p3.C", "p3.D", "p3.E", "p3.F", "p3.redactor", "p3.validar",
          "auditoria", "registro", "final", "simulador", "publicar", "aviso"])
OPCIONALES_MODO_MINIMO = {"p3.E", "auditoria"}   # solo si el usuario lo pide expresamente (`estado minimo`); nunca automático
MAX_INTENTOS = 2
LATIDO_CADUCA_MIN = 90

def _ahora():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)

def estado_init(marc, modo_prueba=False):
    return {"version": 1, "obj_lunes": marc["OBJ_LUNES"], "corte": marc["CORTE"], "marcadores": marc,
            "modo_prueba": bool(modo_prueba), "modo_minimo": False, "estado": "en curso",
            "inicio": _ahora().isoformat(), "ultimo_latido": _ahora().isoformat(), "ejecuciones": 1,
            "pasos": {p: {"estado": "pendiente", "intentos": 0} for p in PASOS}, "incidencias": []}

def estado_siguiente(e):
    """Devuelve el grupo de pasos que toca ahora (los investigadores de una parte van juntos, en paralelo)."""
    if e["estado"] != "en curso": return []
    for p in PASOS:   # estado creado con una versión anterior: los pasos nuevos se añaden como pendientes
        e["pasos"].setdefault(p, {"estado": "pendiente", "intentos": 0})
    pend = [p for p in PASOS if e["pasos"][p]["estado"] in ("pendiente", "fallo")]
    if e.get("modo_minimo"):
        for p in list(pend):
            if p in OPCIONALES_MODO_MINIMO:
                e["pasos"][p]["estado"] = "omitido"; pend.remove(p)
    if not pend: return []
    primero = pend[0]
    parte = primero.split(".")[0]
    if parte in ("p1", "p2", "p3") and len(primero.split(".")[1]) == 1:
        return [p for p in pend if p.startswith(parte + ".") and len(p.split(".")[1]) == 1]
    return [primero]

def estado_marcar(e, paso, resultado, nota=""):
    s = e["pasos"][paso]
    if resultado == "hecho":
        s["estado"] = "hecho"
    else:
        s["intentos"] += 1
        s["estado"] = "fallo" if s["intentos"] < MAX_INTENTOS else "omitido"
        e["incidencias"].append(f"{paso}: {nota} (intento {s['intentos']})")
    if nota and resultado == "hecho": s["nota"] = nota
    e["ultimo_latido"] = _ahora().isoformat()
    if all(v["estado"] in ("hecho", "omitido") for v in e["pasos"].values()):
        e["estado"] = "completo"
    return e

def estado_candado(e):
    """'libre' si se puede trabajar; 'ocupado' si otra ejecución dio señales de vida hace menos de LATIDO_CADUCA_MIN."""
    if e["estado"] != "en curso": return e["estado"]
    ult = dt.datetime.fromisoformat(e["ultimo_latido"])
    return "ocupado" if (_ahora() - ult).total_seconds() < LATIDO_CADUCA_MIN * 60 else "libre"

def estado_reanudar(e, ahora_madrid=None):
    """Al reanudar: suma una ejecución y decide si toca modo mínimo o abandono según la hora (Europe/Madrid)."""
    e["ejecuciones"] = e.get("ejecuciones", 1) + 1
    e["ultimo_latido"] = _ahora().isoformat()
    obj = _d(e["obj_lunes"])
    h = ahora_madrid or dt.datetime.now()
    if isinstance(h, str): h = dt.datetime.fromisoformat(h)
    h = h.replace(tzinfo=None)
    # Decisión del usuario (30-oct-2026): calidad completa antes que rapidez. Nunca hay modo mínimo automático:
    # se completa todo aunque tarde. Si se pasa de la apertura de EE. UU. del lunes, se marca "tarde" y se sigue.
    # Solo se abandona si el martes de OBJ termina sin informe (para entonces ya no sirve para la semana).
    lunes_15 = dt.datetime(obj.year, obj.month, obj.day, 15, 0)
    fin_martes = dt.datetime(obj.year, obj.month, obj.day, 23, 59) + dt.timedelta(days=1)
    if h >= fin_martes:
        e["estado"] = "abandonado"
        e["incidencias"].append("abandonado: terminó el martes de OBJ sin completar el informe")
    elif h >= lunes_15 and not e.get("tarde"):
        e["tarde"] = True
        e["incidencias"].append("tarde: el informe sigue completo, pero se entrega después de la apertura del lunes")
    return e

def estado_resumen(e):
    c = defaultdict(int)
    for v in e["pasos"].values(): c[v["estado"]] += 1
    return {"estado": e["estado"], "obj": e["obj_lunes"], "ejecuciones": e.get("ejecuciones"),
            "modo_minimo": e.get("modo_minimo"), "cuenta": dict(c), "siguiente": estado_siguiente(json.loads(json.dumps(e))),
            "incidencias": e["incidencias"][-5:]}

# ---------------------------------------------------------------- validación de cada parte
CAMPOS_PUENTE = {
    1: ["BLOQUE PUENTE PARTE 1", "Semanas:", "Estado funding", "SOFR - IORB", "ON RRP", "SRF", "Reservas", "Presión de funding"],
    2: ["BLOQUE PUENTE PARTE 2", "Semanas:", "Calendario OBJ día a día", "Resultados de cupón de REV", "Previas flojas", "TGA y fiscal", "Flujo neto REV"],
    3: ["BLOQUE PUENTE PARTE 3", "Corte:", "Probabilidades diarias de OBJ", "Estado final preliminar", "Funding reconciliado",
        "Sensibilidad a settlements", "Datos de OBJ frente a consenso", "Pistas:"],
}

def validar(parte, carpeta, marc):
    import os, re
    err, av = [], []
    c = carpeta if carpeta.endswith("/") else carpeta + "/"
    for nombre in (f"parte{parte}.md", f"puente{parte}.txt", f"datos{parte}.json"):
        if not os.path.exists(c + nombre) or os.path.getsize(c + nombre) < 200:
            err.append(f"falta o vacío: {nombre}")
    if err: return {"ok": False, "errores": err, "avisos": av}
    puente = open(c + f"puente{parte}.txt", encoding="utf-8").read()
    for campo in CAMPOS_PUENTE[parte]:
        if campo not in puente: err.append(f"puente{parte}: falta '{campo}'")
    for k in ("REV_LUNES", "OBJ_LUNES"):
        if marc[k] not in puente: err.append(f"puente{parte}: no aparece {k} = {marc[k]}")
    try:
        d = _load(c + f"datos{parte}.json")
    except Exception as e:
        return {"ok": False, "errores": err + [f"datos{parte}.json no es JSON válido: {e}"], "avisos": av}
    if d.get("rev", [None])[0] != marc["REV_LUNES"] or d.get("obj", [None])[0] != marc["OBJ_LUNES"]:
        err.append(f"datos{parte}.json: semanas rev/obj no coinciden con el orquestador")
    if parte == 1 and not d.get("tipos"): err.append("datos1: sin serie de tipos")
    if parte == 1:   # P-009: SRF y ON RRP sin el viernes de REV → deben ir marcados STALE
        for k in ("srf", "onrrp"):
            fechas_k = [x.get("fecha") for x in d.get(k, []) if x.get("aceptado_bn") is not None]
            ult = max(fechas_k) if fechas_k else None
            if (ult is None or ult < marc["REV_VIERNES"]) and not str(d.get(f"{k}_estado", "")).upper().startswith("STALE"):
                err.append(f"datos1.{k}: último dato {ult} anterior al viernes de REV ({marc['REV_VIERNES']}): marca {k}_estado = 'STALE …' (P-009)")
    if parte == 2 and not d.get("calendario_obj"): err.append("datos2: sin calendario_obj")
    if parte == 2:
        calc = {x["fecha"]: x["neto_bn"] for x in neto_por_dia(d)}
        for x in d.get("neto_dia", []):
            m = calc.get(x.get("fecha"))
            if x.get("neto_bn") is None or m is None:
                if (x.get("neto_bn") is None) != (m is None): err.append(f'datos2.neto_dia {x.get("fecha")}: {x.get("neto_bn")} ≠ motor {m}')
            elif abs(x["neto_bn"] - m) > 0.1: err.append(f'datos2.neto_dia {x["fecha"]}: {x["neto_bn"]} ≠ motor {m} (Σ NNC − buybacks)')
        for x in d.get("neto_dia_sin_ledger", []):   # P-011: días con solo buyback también se comprueban
            m = calc.get(x.get("fecha"))
            if m is not None and x.get("neto_bn") is not None and abs(x["neto_bn"] - m) > 0.1:
                err.append(f'datos2.neto_dia_sin_ledger {x["fecha"]}: {x["neto_bn"]} ≠ motor {m}')
        if not d.get("neto_dia"): av.append("datos2: sin neto_dia (P-004); la Parte 3 lo toma del motor")
    if parte == 3:
        res = d.get("resultado")
        if not res: err.append("datos3: falta el bloque 'resultado' del motor (no se ejecutó motor.py prob)")
        else:
            fechas_obj = [(_d(marc["OBJ_LUNES"]) + dt.timedelta(days=i)).isoformat() for i in range(5)]
            if [x["fecha"] for x in res["dias"]] != fechas_obj:
                err.append("datos3.resultado: los días no son los cinco de OBJ")
            # recálculo independiente: el resultado guardado debe coincidir con el motor
            rec = calcular(d)
            for a, b in zip(rec["dias"], res["dias"]):
                aj = b.get("ajuste_manual") if isinstance(b.get("ajuste_manual"), dict) else None   # ajuste del analista pedido por el usuario
                if aj:
                    pm = dict(zip(("on", "neu", "off"), aj.get("motor") or []))
                    if pm != a["prob"]: err.append(f'{a["fecha"]}: ajuste manual con motor {pm} ≠ recálculo {a["prob"]}')
                    elif sum(b["prob"].values()) != 100: err.append(f'{a["fecha"]}: el ajuste manual no suma 100')
                    elif not aj.get("motivo"): err.append(f'{a["fecha"]}: ajuste manual sin motivo')
                elif a["prob"] != b["prob"]: err.append(f'{a["fecha"]}: resultado guardado {b["prob"]} ≠ recálculo {a["prob"]}')
            # las cifras del puente deben coincidir con el motor
            for x in res["dias"]:
                p = x["prob"]
                patron = rf'{x["fecha"]}[^\n]*?{p["on"]}\s*/\s*{p["neu"]}\s*/\s*{p["off"]}'
                if not re.search(patron, puente):
                    err.append(f'puente3: la fila de {x["fecha"]} no muestra {p["on"]}/{p["neu"]}/{p["off"]}')
            for x in res.get("avisos", []):
                (err if "desconocid" in x else av).append(x)   # un id fuera del catálogo no puntúa: se corrige
            # P-046: cada entrada de dirección lleva su estado (CONFIRMED / SECONDARY / ESTIMATED …)
            for dia in d.get("dias", []):
                for e in dia.get("direccion", []):
                    if isinstance(e, dict) and not str(e.get("estado") or "").strip():
                        err.append(f'datos3.dias {dia.get("fecha")}: la dirección {e.get("id")} no lleva estado (P-046)')
            # P-047: datos3.metodo es la versión del método de probabilidades (= la del motor)
            if d.get("metodo") and not str(d["metodo"]).startswith(METODO):
                av.append(f'datos3.metodo = {d.get("metodo")} ≠ método del motor {METODO}: metodo es la versión del método de probabilidades (la del prompt va en "prompt") (P-047)')
            # P-004: sensibilidad y capa cash deben ser las que calculó el motor (funding_causas.json)
            if os.path.exists(c + "funding_causas.json"):
                fc = _load(c + "funding_causas.json")
                s_m = bool((fc.get("sensibilidad_settlement") or {}).get("activa"))
                s_d = bool((d.get("sensibilidad_settlement") or {}).get("activa"))
                if s_m != s_d: err.append(f"datos3.sensibilidad_settlement.activa = {s_d} ≠ motor {s_m}")
                cc = (fc.get("capa_cash") or {}).get("senal")
                capa = next((k for k in d.get("capas", []) if k.get("capa", "").lower().startswith("cash")), None)
                if cc and capa and capa.get("senal") != cc:
                    err.append(f'capa Cash/settlements = {capa.get("senal")} ≠ motor {cc}')
                # P-048: la fecha de la capa es el último día que da el motor en capa_cash.dias
                dias_cc = (fc.get("capa_cash") or {}).get("dias") or []
                if capa and dias_cc and capa.get("fecha") and capa.get("fecha") != max(dias_cc):
                    err.append(f'capa Cash/settlements: fecha {capa.get("fecha")} ≠ último día del motor {max(dias_cc)} (funding_causas.capa_cash.dias) (P-048)')
    return {"ok": not err, "errores": err, "avisos": av}

def validar_final(carpeta, marc):
    """Documento final: existe, tiene las secciones fijas y copia las probabilidades del motor sin cambios."""
    import os, re
    c = carpeta if carpeta.endswith("/") else carpeta + "/"
    if not os.path.exists(c + "informe_final.md") or os.path.getsize(c + "informe_final.md") < 1500:
        return {"ok": False, "errores": ["falta o vacío: informe_final.md"], "avisos": []}
    t = open(c + "informe_final.md", encoding="utf-8").read()
    err = [f"falta la sección '{x}'" for x in ("## Conclusión", "## Mapa de la semana", "## Funding", "## Treasury plumbing",
           "## Confirmación", "## Expectativas de tipos", "## Trading bias", "## Qué cambiaría la tesis",
           "## Evaluación de la semana anterior", "## Limitaciones", "## Fuentes") if x not in t]
    res = _load(c + "datos3.json").get("resultado", {})
    for x in res.get("dias", []):
        p = x["prob"]
        if not re.search(rf'{x["fecha"]}[^\n]*?{p["on"]}\s*/\s*{p["neu"]}\s*/\s*{p["off"]}', t):
            err.append(f'mapa de la semana: la fila de {x["fecha"]} no muestra {p["on"]} / {p["neu"]} / {p["off"]}')
        lq = x.get("liquidez") or {}
        if lq.get("p_off") is not None and not re.search(rf'{x["fecha"]}[^\n]*?{lq["estado"]}[^\n]*?{lq["p_off"]}\s*%', t):
            err.append(f'liquidez on/off: falta la fila de {x["fecha"]} con «{lq["estado"]}» y {lq["p_off"]} %')
        nv = (lq.get("nivel") or {}).get("p")      # 25-dic-2026: la tensión prevista va delante de la línea on/off
        if nv is not None and lq.get("p_off") is not None and not re.search(rf'{x["fecha"]}[^\n]*?{nv}\s*%[^\n]*?{lq["estado"]}[^\n]*?{lq["p_off"]}\s*%', t):
            err.append(f'liquidez on/off: en la fila de {x["fecha"]}, la tensión prevista ({nv} %) va delante de «{lq["estado"]}» y {lq["p_off"]} %')
        rg = (x.get("riesgo") or {}).get("estado")
        if rg and not re.search(rf'{x["fecha"]}[^\n]*?{rg}', t): err.append(f'risk on/off: falta la fila de {x["fecha"]} con «{rg}»')
    if res.get("riesgo") and "## Risk on / risk off" not in t: err.append("falta la sección '## Risk on / risk off por día'")
    if res.get("liquidez") and "## Liquidez on/off" not in t: err.append("falta la sección '## Liquidez on/off'")
    dl = res.get("dos_lecturas") or {}
    if (dl.get("contradiccion") or dl.get("caso")) and dl["texto"] not in t.replace("**", ""): err.append("sesgo de la semana: falta, literal, el aviso de las dos lecturas (resultado.dos_lecturas.texto)")
    if marc["OBJ_LUNES"] not in t: err.append("el título no lleva el lunes de OBJ")
    return {"ok": not err, "errores": err, "avisos": [], "palabras": len(t.split())}

# ---------------------------------------------------------------- historial semanal
# ---------------------------------------------------------------- recompras anunciadas (23-dic-2026, sí del usuario)
# Revisión por apartados: las tres recompras que iban como «tentativa, no resta» (3-dic 6 bn de apoyo a la liquidez; 4-dic y 17-dic 12,5 bn de gestión de caja)
# se ejecutaron las tres, y el neto real quedó 6–12,5 bn por debajo del previsto. El neto que puntúa NO cambia (sigue restando solo lo ejecutado):
# esto da, al lado, el neto del día si la recompra anunciada se ejecuta por su máximo, y avisa cuando cambiaría la lectura del umbral de 20 bn.
RECOMPRA_ANUNCIADA_TIPOS = ("cash management",)      # las de apoyo a la liquidez aceptan a menudo mucho menos que el máximo (0,25 de 4; 0,9 de 6)

def recompras_anunciadas(d2, semana=None):
    """[{fecha, semana, neto_bn, anunciado_bn, neto_si_se_ejecuta_bn, lectura, lectura_si_se_ejecuta, cambia_lectura}] para los días con
    una recompra en estado tentativo de RECOMPRA_ANUNCIADA_TIPOS y con importe máximo. Solo informa: no entra en neto_por_dia."""
    netos = {x["fecha"]: x for x in neto_por_dia(d2)}
    lec = lambda n: "n/c" if n is None else "absorción neta" if n >= UMBRAL_NETO_BN else "inyección neta" if n <= -UMBRAL_NETO_BN else "neto pequeño"
    def _sem(f):
        for k, nombre in (("rev", "REV"), ("obj", "OBJ")):
            r = (d2 or {}).get(k)
            if r and r[0] <= f <= r[1]: return nombre
        return None
    dias = {}
    for b in (d2 or {}).get("buybacks", []):
        mx = b.get("maximo_bn") if b.get("maximo_bn") is not None else b.get("max_bn")
        if b.get("estado") != "tentativo" or b.get("tipo") not in RECOMPRA_ANUNCIADA_TIPOS or not mx or not b.get("settlement"): continue
        f = b["settlement"]; sem = (netos.get(f) or {}).get("semana") or _sem(f)
        if sem is None or (semana and sem != semana): continue
        dias.setdefault(f, {"fecha": f, "semana": sem, "anunciado_bn": 0.0})["anunciado_bn"] += mx
    out = []
    for f in sorted(dias):
        x = dias[f]; n = netos[f]["neto_bn"] if f in netos else 0.0      # día sin emisión: el neto de partida es cero
        x["anunciado_bn"] = round(x["anunciado_bn"], 3)
        x["neto_bn"], x["neto_si_se_ejecuta_bn"] = n, (None if n is None else round(n - x["anunciado_bn"], 3))
        x["lectura"], x["lectura_si_se_ejecuta"] = lec(n), lec(x["neto_si_se_ejecuta_bn"])
        x["cambia_lectura"] = x["lectura"] != x["lectura_si_se_ejecuta"]
        out.append(x)
    return out

# ---------------------------------------------------------------- escenarios por dato, trading bias y avisos de tesis (23-dic-2026, sí del usuario)
# Revisión por apartados: el informe escribía la regla de cada dato («hawkish si…»), el trading bias y «qué cambiaría la tesis», y nunca apuntaba
# qué pasó después. Esto solo GUARDA Y CUENTA; no cambia ninguna probabilidad. Todo es opcional: si faltan los datos, la pieza sale vacía.
SESGO_CAMPOS = {   # activo del trading bias (en minúsculas) → (campo diario de evaluacion_rev.dias, signo: +1 si «alcista» = el campo sube)
    "nasdaq 100": ("ndx_pct", 1), "russell 2000": ("rut_pct", 1), "s&p 500": ("spx_pct", 1), "aud/jpy": ("audjpy_pct", 1), "usd/jpy": ("usdjpy_pct", 1),
    "usd": ("dxy_pct", 1), "nzd/jpy": ("nzdjpy_pct", 1), "eur/usd": ("eurusd_pct", 1), "gold": ("oro_pct", 1),
    "bonos corto": ("y2_pb", -1), "bonos largo": ("y10_pb", -1)}       # bonos alcistas = baja la rentabilidad

def evaluar_escenarios(d3, d3_prev, filas):
    """Por cada regla macro de la semana anterior: el dato publicado y el escenario que tocó (evaluacion_rev.datos_publicados de esta semana),
    la probabilidad emitida, la del escenario y qué hizo el día."""
    pub = {(x.get("dia"), x.get("evento")): x for x in (d3.get("evaluacion_rev") or {}).get("datos_publicados", [])}
    pub_dia = {}
    for x in (d3.get("evaluacion_rev") or {}).get("datos_publicados", []): pub_dia.setdefault(x.get("dia"), []).append(x)
    res = {f["fecha"]: f for f in filas}
    try: reglas = [r for r in reglas_actualizacion(d3_prev) if r.get("tipo") == "macro"]
    except Exception: reglas = [r for r in d3_prev.get("reglas_actualizacion", []) if r.get("tipo") == "macro"]
    out = []
    for r in reglas:
        p = pub.get((r.get("dia"), r.get("evento"))) or (pub_dia.get(r.get("dia"))[0] if len(pub_dia.get(r.get("dia")) or []) == 1 else None) or {}
        esc = p.get("escenario"); f = res.get(r.get("dia")) or {}
        lado = lado_real(f.get("resultado"), f.get("cesta")) if f else None
        fila = {"dia": r.get("dia"), "evento": r.get("evento"), "consenso": r.get("consenso"), "hawkish_si": r.get("hawkish_si"), "dovish_si": r.get("dovish_si"),
                "publicado": p.get("publicado"), "escenario": esc, "fuente": p.get("fuente"), "prob_emitida": f.get("prob_emitida"),
                "prob_escenario": r.get(esc) if esc in ("hawkish", "dovish") else None, "resultado": f.get("resultado"),
                "tramo": (f.get("cesta") or {}).get("tramo"), "lado_real": lado[0] if lado else None}
        # el escenario hawkish empuja a off y el dovish a on (dato_hawkish / dato_dovish del catálogo): ¿fue ese el lado del día?
        fila["lado_escenario"] = {"hawkish": "off", "dovish": "on"}.get(esc)
        fila["coincide"] = (fila["lado_escenario"] == fila["lado_real"]) if fila["lado_escenario"] and fila["lado_real"] else None
        out.append(fila)
    con = [x for x in out if x["escenario"]]
    return {"reglas": out, "con_dato": len(con), "sin_dato": len(out) - len(con),
            "con_lado": sum(x["coincide"] is not None for x in out), "coinciden": sum(bool(x["coincide"]) for x in out),
            "nota": "Solo registro: el dato publicado lo apunta la Parte 3 de la semana siguiente. «coincide» = el lado al que empujaba el escenario fue el lado del día (laterales incluidos)."}

def evaluar_sesgos(sesgos_prev, d3, filas):
    """Trading bias y avisos de «qué cambiaría la tesis» de la semana anterior (sesgos.json del informe final) frente a lo que pasó en REV."""
    if not sesgos_prev: return None
    dias = {d["fecha"]: d for d in (d3.get("evaluacion_rev") or {}).get("dias", [])}
    suma = lambda campo, fechas: (lambda v: round(sum(v), 3) if v else None)([dias[f][campo] for f in fechas if f in dias and dias[f].get(campo) is not None])
    acierta = lambda mov, signo, sentido: None if not mov or sentido not in ("alcista", "bajista") else (mov * signo > 0) == (sentido == "alcista")
    out = []
    for s in sesgos_prev.get("sesgos", []):
        campo, signo = SESGO_CAMPOS.get(str(s.get("activo", "")).strip().lower(), (None, 1))
        sentido = str(s.get("sesgo", "")).strip().lower()
        m_sem, m_dias = (suma(campo, sorted(dias)), suma(campo, s.get("dias") or [])) if campo else (None, None)
        out.append({**{k: s.get(k) for k in ("activo", "sesgo", "firme", "conviccion", "capa", "dias")}, "campo": campo,
                    "mov_semana": m_sem, "mov_dias": m_dias, "acierta_semana": acierta(m_sem, signo, sentido), "acierta_dias": acierta(m_dias, signo, sentido)})
    cuenta = lambda k: {"aciertos": sum(x[k] is True for x in out), "total": sum(x[k] is not None for x in out)}
    marc = {x.get("id"): x for x in (d3.get("evaluacion_rev") or {}).get("avisos_tesis", [])}
    orden = sorted(f["fecha"] for f in filas); res = {f["fecha"]: f for f in filas}
    avisos = []
    for a in sesgos_prev.get("avisos_tesis", []):
        m = marc.get(a.get("id")) or {}
        sig = [f for f in orden if m.get("fecha") and f >= m["fecha"]][:3] if m.get("salto") else []
        avisos.append({**{k: a.get(k) for k in ("id", "si", "entonces", "capa")}, "salto": m.get("salto"), "fecha": m.get("fecha"), "nota": m.get("nota"),
                       "despues": [{"fecha": f, "resultado": res[f].get("resultado"), "tramo": (res[f].get("cesta") or {}).get("tramo")} for f in sig]})
    return {"sesgos": out, "semana": cuenta("acierta_semana"), "dias_nombrados": cuenta("acierta_dias"), "sin_dato": sum(x["mov_semana"] is None for x in out),
            "avisos_tesis": avisos, "avisos_saltaron": sum(bool(x["salto"]) for x in avisos), "avisos_sin_marcar": sum(x["salto"] is None for x in avisos),
            "nota": "Solo registro. Movimiento = suma de los cambios diarios de REV (% o pb); un sesgo «neutral» o sin dato no cuenta. "
                    "Si saltó o no cada aviso lo apunta la Parte 3 de la semana siguiente; «despues» es la cesta de ese día y los dos siguientes."}

def registrar(hist, carpeta, evaluacion=None):
    c = carpeta if carpeta.endswith("/") else carpeta + "/"
    d3 = _load(c + "datos3.json")
    res = d3["resultado"]
    sem = {"obj": d3["obj"], "rev": d3["rev"], "corte": d3["corte"], "prompt": d3.get("prompt"),
           "base_usada": res["base"], "modo": res["modo"],
           "regimen": d3.get("regimen", {}).get("estado"),
           "prob_emitidas": [{"fecha": x["fecha"], **x["prob"], **({"m7": x["prob_m7"]} if x.get("prob_m7") else {})} for x in res["dias"]]}
    if evaluacion:
        sem["evaluacion_rev"] = {k: evaluacion[k] for k in ("recuento", "brier_emitido", "brier_base", "brier_304030", "dias_puntuados",
                                                             "rps_emitido", "rps_base", "brier_lat_emitido", "brier_lat_base",
                                                             "rps_motor7", "brier_lat_motor7", "dias_motor7", "intensidad", "lado") if k in evaluacion}
        # revisión 18-dic: el día sin crédito (normalmente el viernes, FRED T+1) se guarda para cerrarlo la semana siguiente
        sem["nc_pendientes"] = [{"fecha": x["fecha"], "datos": {k: x.get(k) for k in CAMPOS_CESTA}}
                                for x in evaluacion["dias"] if x["resultado"] == "nc" and "crédito" in (x.get("cesta") or {}).get("motivo", "")]
        sem["recuento"] = {k: evaluacion["recuento"][k] for k in ("on", "neu", "off")}
        sem["resultados_rev"] = [{"fecha": x["fecha"], "resultado": x["resultado"]} for x in evaluacion["dias"]]
        if evaluacion.get("pistas"):
            sem["pistas_rev"] = {k: {**{c: v[c] for c in ("recuento", "brier_emitido", "brier_base", "dias_puntuados")},
                                     "dias": [{"fecha": x["fecha"], "valor": x["valor"], "resultado": x["resultado"]} for x in v["dias"]]}
                                 for k, v in evaluacion["pistas"].items()}
        if evaluacion.get("direccion"):
            sem["direccion_rev"] = evaluacion["direccion"]
        if evaluacion.get("funding"):                         # P-065
            sem["funding_rev"] = evaluacion["funding"]
        if (evaluacion.get("liquidez") or {}).get("dias"):
            sem["liquidez_rev"] = evaluacion["liquidez"]
        if ((evaluacion.get("v610") or {}).get("v6.10") or {}).get("dias"):
            sem["v610_rev"] = evaluacion["v610"]
        if (evaluacion.get("riesgo") or {}).get("dias"):
            sem["riesgo_rev"] = evaluacion["riesgo"]
        if (evaluacion.get("escenarios") or {}).get("reglas"):      # 23-dic-2026: dato publicado y escenario de cada regla macro
            sem["escenarios_rev"] = evaluacion["escenarios"]
        if evaluacion.get("sesgos"):                                # 23-dic-2026: trading bias y avisos de tesis de la semana anterior
            sem["sesgos_rev"] = evaluacion["sesgos"]
    if res.get("liquidez"):
        sem["liquidez_emitida"] = [{"fecha": x["fecha"], **x["liquidez"]} for x in res["dias"] if x.get("liquidez")]
    if res.get("riesgo"):
        sem["riesgo_emitido"] = [{"fecha": x["fecha"], **x["riesgo"]} for x in res["dias"] if x.get("riesgo")]
    if res.get("sesgo_semana"):
        sem["sesgo_semana_emitido"] = {k: res["sesgo_semana"][k] for k in ("estado", "p_on", "p_off", "tension", "move")}
    if (res.get("lectura_domingo") or {}).get("sesgo"):
        sem["lectura_domingo_emitida"] = {"sesgo": res["lectura_domingo"]["sesgo"], "ciclo": res["lectura_domingo"]["ciclo"],
            "semana": res["lectura_domingo"]["semana"] and {k: res["lectura_domingo"]["semana"][k] for k in ("estado", "lado", "saldo", "sesiones", "mediana_pb")}}
    if (res.get("trading_bias") or {}).get("riesgo", {}).get("estado") or (res.get("trading_bias") or {}).get("dolar", {}).get("estado"):
        sem["trading_bias_emitido"] = {"riesgo": res["trading_bias"]["riesgo"], "dolar": res["trading_bias"]["dolar"],
            "filas": [{k: f.get(k) for k in ("activo", "sesgo", "pista")} for f in res["trading_bias"]["filas"]]}
    sem["factores_dias"] = _registro_factores(d3, res)
    rez = completar_rezagados(hist, d3.get("evaluacion_rev", {}).get("rezagados", []))
    rez += cerrar_dias_sin_credito(hist, d3.get("evaluacion_rev", {}).get("rezagados", []), sigmas_de_series(d3.get("series")))
    retrasos = {}
    for n in (1, 2, 3):
        try:
            for f in _load(c + f"datos{n}.json").get("fuentes", []):
                if f.get("retraso_dias") is not None: retrasos[f["fuente"]] = f["retraso_dias"]
        except Exception:
            pass
    sem["retrasos_fuentes"] = retrasos
    import os
    d1 = _load(c + "datos1.json") if os.path.exists(c + "datos1.json") else {}
    d2 = _load(c + "datos2.json") if os.path.exists(c + "datos2.json") else {}
    hist["funding_dias"] = [{k: v for k, v in f.items() if k not in ("sofr_iorb_pb", "tgcr_iorb_pb", "d_pb", "d_tgcr_pb", "subida", "dtga_bn")}
                            for f in fusionar_funding(hist.get("funding_dias", []), dias_funding(d1, d2))]
    hist.setdefault("semanas", [])
    hist["semanas"] = [s for s in hist["semanas"] if s["obj"] != sem["obj"]] + [sem]
    out = {"semana_registrada": sem["obj"][0], "recalibrada": False, "rezagados_completados": rez}
    if toca_recalibrar(hist):
        r = recalibrar(hist)
        out.update({"recalibrada": True, "base_anterior": hist.get("base_vigente"), "base_nueva": r["base"], "detalle": r})
        hist["base_vigente"] = r["base"]
        hist["fecha_recalibracion"] = d3["corte"]
        hist["ultima_recalibracion_semanas"] = len(hist["semanas"])
    ap = aprendizaje(hist)                                   # P-020: tabla de aciertos y aprendizaje acumulado
    _save(c + "aprendizaje.json", ap)
    out["aprendizaje"] = {"direccion": ap["direccion"], "senales": ap["senales"], "falta_muestra": ap["falta_muestra"]}
    return hist, out

def completar_rezagados(hist, rezagados):
    """Pistas con retraso (p. ej. Russell 2000 publica con varios días de retraso): la semana siguiente trae
    `evaluacion_rev.rezagados = [{fecha, rut_pct|ndx_pct|audjpy_pct}]` de días ya evaluados como "nc";
    se completan en la semana del historial que evaluó ese día, con la probabilidad emitida para ese día."""
    hechos = []
    emit = {p["fecha"]: p for s in hist.get("semanas", []) for p in s.get("prob_emitidas", [])}
    for r in rezagados or []:
        for s in hist.get("semanas", []):
            for k, v in s.get("pistas_rev", {}).items():
                campo, u = PISTAS[k][1], PISTAS[k][2]
                for d in v.get("dias", []):
                    if d["fecha"] == r.get("fecha") and d["resultado"] == "nc" and r.get(campo) is not None:
                        d["valor"], d["resultado"] = r[campo], clasificar_pista(r[campo], u)
                        hechos.append(f'{k} {d["fecha"]}')
                if hechos:
                    v["recuento"] = {c: sum(1 for d in v["dias"] if d["resultado"] == c) for c in ("on", "neu", "off", "nc")}
                    b = [brier({c: emit[d["fecha"]][c] for c in ("on", "neu", "off")}, d["resultado"])
                         for d in v["dias"] if d["resultado"] != "nc" and d["fecha"] in emit]
                    if b: v["brier_emitido"], v["dias_puntuados"] = round(sum(b) / len(b), 4), len(b)
    return hechos

CAMPOS_CESTA = ("spx_pct", "rsp_pct", "ndx_pct", "rut_pct", "hy_pb", "ccc_pb", "move_pct", "dxy_pct", "audjpy_pct", "usdjpy_pct", "vix_pct", "oro_cobre_pct")

def cerrar_dias_sin_credito(hist, rezagados, sigmas=None):
    """Revisión 18-dic-2026: el día que quedó «nc» solo por falta de crédito (HY/CCC de FRED salen T+1) se cierra la
    semana siguiente con el crédito ya publicado: `evaluacion_rev.rezagados = [{fecha, hy_pb, ccc_pb}]`. Se reclasifica
    con la cesta guardada en nc_pendientes y se actualizan resultados_rev, recuento, evaluacion_rev y direccion_rev."""
    hechos = []
    emit = {p["fecha"]: p for s in hist.get("semanas", []) for p in s.get("prob_emitidas", [])}
    base_de = {p["fecha"]: s.get("base_usada") for s in hist.get("semanas", []) for p in s.get("prob_emitidas", [])}
    for r in rezagados or []:
        if r.get("hy_pb") is None and r.get("ccc_pb") is None: continue
        for s in hist.get("semanas", []):
            pend = next((x for x in s.get("nc_pendientes", []) if x["fecha"] == r.get("fecha")), None)
            if not pend: continue
            d = {**pend["datos"], **{k: r[k] for k in ("hy_pb", "ccc_pb") if r.get(k) is not None}}
            ce = clasificar_cesta(d, sigmas or {})
            if ce["resultado"] == "nc": continue
            o = ce["resultado"]
            for x in s.get("resultados_rev", []):
                if x["fecha"] == r["fecha"]: x["resultado"], x["tramo"], x["cerrado_con_credito"] = o, ce.get("tramo"), True
            s["recuento"] = {c: sum(1 for x in s.get("resultados_rev", []) if x["resultado"] == c) for c in ("on", "neu", "off")}
            ev = s.get("evaluacion_rev")
            if ev:
                ev["recuento"] = {**s["recuento"], "nc": sum(1 for x in s.get("resultados_rev", []) if x["resultado"] == "nc")}
                p = emit.get(r["fecha"])
                if p and ev.get("dias_puntuados") is not None:
                    pp = {c: p[c] for c in ("on", "neu", "off")}; n = ev["dias_puntuados"]; t = objetivo_lateral(o, ce.get("tramo"))
                    if ev.get("brier_emitido") is not None: ev["brier_emitido"] = round((ev["brier_emitido"] * n + brier(pp, o)) / (n + 1), 4)
                    if ev.get("rps_emitido") is not None: ev["rps_emitido"] = round((ev["rps_emitido"] * n + rps3(pp, t)) / (n + 1), 4)
                    if ev.get("brier_lat_emitido") is not None: ev["brier_lat_emitido"] = round((ev["brier_lat_emitido"] * n + brier_lat(pp, t)) / (n + 1), 4)
                    b = base_de.get(r["fecha"])
                    if b:
                        pb = dict(zip(("on", "neu", "off"), b))
                        if ev.get("brier_base") is not None: ev["brier_base"] = round((ev["brier_base"] * n + brier(pb, o)) / (n + 1), 4)
                        if ev.get("rps_base") is not None: ev["rps_base"] = round((ev["rps_base"] * n + rps3(pb, t)) / (n + 1), 4)
                        if ev.get("brier_lat_base") is not None: ev["brier_lat_base"] = round((ev["brier_lat_base"] * n + brier_lat(pb, t)) / (n + 1), 4)
                    ev["dias_puntuados"] = n + 1
            for x in (s.get("direccion_rev") or {}).get("dias", []):
                if x["fecha"] == r["fecha"]:
                    x["resultado"] = o; x["cerrado_con_credito"] = True; x.pop("provisional", None)
                    dij = x.get("dijimos")
                    if o in ("on", "off"): x["veredicto"] = "acierto" if dij == o else ("al_reves" if dij in ("on", "off") else "sin_direccion")
                    else: x["veredicto"] = "neutral"; x["tramo"] = ce.get("tramo")
            s["nc_pendientes"] = [x for x in s["nc_pendientes"] if x["fecha"] != r["fecha"]]
            hechos.append(f'principal {r["fecha"]} → {o}{" (" + ce["tramo"] + ")" if ce.get("tramo") else ""}')
    return hechos

def propuestas_automaticas(hist):
    """Borradores de cambio basados en evidencia. Nunca se aplican solos."""
    props = []
    ev = [s["evaluacion_rev"] for s in hist.get("semanas", []) if s.get("evaluacion_rev", {}).get("brier_emitido") is not None]
    ult = ev[-6:]
    peor = sum(1 for e in ult if e["brier_emitido"] > e["brier_base"])
    if len(ult) >= 4 and peor >= 4:
        props.append(f"En {peor} de las últimas {len(ult)} semanas las probabilidades emitidas puntuaron peor (Brier) que la base sin ajustes. Revisar qué factores suman puntos con más frecuencia en semanas falladas.")
    from statistics import median
    por_fuente = defaultdict(list)
    for s in hist.get("semanas", [])[-4:]:
        for f, r in s.get("retrasos_fuentes", {}).items(): por_fuente[f].append(r)
    for f, v in por_fuente.items():
        if len(v) >= 3 and median(v) >= 3:
            props.append(f"La fuente '{f}' acumula un retraso mediano de {median(v)} días hábiles en {len(v)} semanas: valorar ampliar su umbral de frescura o cambiar de fuente.")
    props += aprendizaje(hist)["senales"]                    # P-020: solo con muestra suficiente
    return props

# ---------------------------------------------------------------- CLI
def _load(p):
    with open(p, encoding="utf-8") as fh: return json.load(fh)

def _save(p, obj):
    with open(p, "w", encoding="utf-8") as fh: json.dump(obj, fh, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if cmd == "selftest":
        sys.exit(0 if selftest() else 1)
    elif cmd == "prob":
        d3 = _load(sys.argv[2])
        limpio, fuera = filtrar_gli(d3)
        if fuera:
            d3["fondo"], d3["fondo_descartado"] = limpio, fuera
        d3.pop("probabilidades", None)      # siempre se parte de la v6.9.1
        res = aplicar_v610(d3, aplicar_liquidez(d3, calcular(d3), sys.argv[2]), sys.argv[2])
        res["si_modo_tension"] = sensibilidad_tension(d3)
        res["reglas_actualizacion"] = reglas_actualizacion(d3)
        res["escenarios_borde"] = escenarios_borde(d3)
        res = aplicar_motor7(d3, res, sys.argv[2])
        res = aplicar_sesgo_semana(d3, aplicar_nivel(d3, aplicar_riesgo(res), sys.argv[2]))
        res = aplicar_lectura_domingo(d3, res, sys.argv[2])
        res = aplicar_dos_lecturas(aplicar_trading_bias(d3, res, sys.argv[2]))
        d3["resultado"] = res
        _save(sys.argv[2], d3)
        for d in res["dias"]:
            p = d["prob"]
            print(f'{d["fecha"]} {d.get("dia","")}: {p["on"]}/{p["neu"]}/{p["off"]}  pts off {d["pts_off"]} on {d["pts_on"]}  {d["modo"]} {d["confianza"]}'
                  + (f'  liquidez {d["liquidez"]["estado"]} ({d["liquidez"]["p_off"] if d["liquidez"]["p_off"] is not None else "—"} % off)' if d.get("liquidez") else "")
                  + (f'  → {d["riesgo"]["estado"]}' if d.get("riesgo") else ""))
        if (res.get("lectura_domingo") or {}).get("sesgo"):
            print(f'lectura del domingo (en prueba): liquidez {res["lectura_domingo"]["sesgo"]["estado"]} (manda {res["lectura_domingo"]["sesgo"]["manda"]})')
        if (res.get("trading_bias") or {}).get("riesgo"):
            print(f'trading bias fijo (en prueba): {res["trading_bias"]["riesgo"]["estado"]}; {res["trading_bias"]["riesgo"]["funding_previsto"]["texto"]}; 2 años en 20 sesiones {res["trading_bias"]["dolar"]["dos_anios_pb"]} pb ({res["trading_bias"]["dolar"]["estado"]})')
        if res.get("sesgo_semana"):
            print(f'sesgo de la semana (en prueba): {res["sesgo_semana"]["estado"]} ({res["sesgo_semana"]["p_on"]} % on / {res["sesgo_semana"]["p_off"]} % off)')
        for a in res["avisos"]: print("AVISO:", a)
    elif cmd == "gli":
        r = gli(_load(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
        out = sys.argv[4] if len(sys.argv) > 4 else "gli_resultado.json"
        _save(out, r)
        for f in r["filas"][-10:]:
            print(f["fecha"], f["gli"], f.get("d4"), f.get("A"), f.get("estado"), f.get("causa_dominante"))
        if "desplazado" in r: print("CONTEXTO (desplazado 13 semanas, no puntúa):", r["desplazado"]["fecha"], r["desplazado"].get("estado"))
    elif cmd == "evaluar":
        pub = None   # evaluar <datos3> <datos3_anterior> [historial.json]: manda lo publicado (historial.prob_emitidas)
        if len(sys.argv) > 4:
            pub = {p["fecha"]: p for s_ in _load(sys.argv[4]).get("semanas", []) for p in s_.get("prob_emitidas", [])}
        import os   # 23-dic-2026: si junto al datos3 anterior está el sesgos.json del informe final, se evalúan el trading bias y los avisos de tesis
        rs = sys.argv[5] if len(sys.argv) > 5 else os.path.join(os.path.dirname(os.path.abspath(sys.argv[3])), "sesgos.json")
        print(json.dumps(evaluar(_load(sys.argv[2]), _load(sys.argv[3]), pub, _load(rs) if os.path.exists(rs) else None), ensure_ascii=False, indent=2))
    elif cmd == "aprender":   # aprender <historial.json> [salida.json]
        a = aprendizaje(_load(sys.argv[2]))
        if len(sys.argv) > 3: _save(sys.argv[3], a)
        print(json.dumps({k: a[k] for k in ("dias_puntuados", "direccion", "calibracion", "brier", "pesos", "senales", "falta_muestra")}, ensure_ascii=False, indent=2))
    elif cmd == "base":
        h = _load(sys.argv[2])
        print(json.dumps({"toca": toca_recalibrar(h), **recalibrar(h)}, ensure_ascii=False, indent=2))
    elif cmd == "fechas":
        print(json.dumps(fechas(sys.argv[2]), ensure_ascii=False, indent=2))
    elif cmd == "neto":  # neto <datos2.json> [REV|OBJ]
        for x in neto_por_dia(_load(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None):
            neto = "n/c (falta el NNC de alguna familia)" if x["neto_bn"] is None else f'{x["neto_bn"]:+.3f} bn'
            print(f'{x["fecha"]} {x["semana"]}: NNC {x["nnc_bn"]:+.3f} − buybacks {x["buyback_bn"]:.3f} = neto {neto} · {x["lectura"]} · {", ".join(map(str, x["familias"]))}')
        for x in recompras_anunciadas(_load(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None):   # 23-dic-2026: al lado, no entra en el neto
            print(f'{x["fecha"]} {x["semana"]}: recompra anunciada de {x["anunciado_bn"]:.3f} bn (gestión de caja, sin ejecutar) → si se ejecuta, neto '
                  f'{"n/c" if x["neto_si_se_ejecuta_bn"] is None else format(x["neto_si_se_ejecuta_bn"], "+.3f") + " bn"} · {x["lectura_si_se_ejecuta"]}'
                  + (" · CAMBIA la lectura del día" if x["cambia_lectura"] else ""))
    elif cmd == "episodios":  # episodios <carpeta> <historial.json> [salida.json]
        r = episodios(sys.argv[2], _load(sys.argv[3]))
        if len(sys.argv) > 4: _save(sys.argv[4], r)
        for f in r["semana"]:
            print(f'{f["fecha"]}: SOFR-IORB {f.get("sofr_iorb_pb")} pb (Δ {f.get("d_pb")}){" SUBIDA" if f.get("subida") else ""} · {"; ".join(f["causas"])}')
        a = r["acumulado"]
        print(f'acumulado: {a["sesiones"]} sesiones, {a["subidas"]} subidas ({a["desde"]} → {a["hasta"]})')
        for t in a["rasgos"]:
            print(f'  {t["descripcion"]}: Δ con {t["d_medio_con"]} (n={t["n_con"]}) vs sin {t["d_medio_sin"]} · {t["pct_subidas_con"]} % de subidas · muestra {t["muestra"]}')
    elif cmd == "resumen1":   # resumen1 <datos1.json>  -> texto para {DATOS1_RESUMEN}
        print(resumen1(_load(sys.argv[2])))
    elif cmd == "estado":     # estado <accion> <estado.json> [args]
        acc, ruta = sys.argv[2], sys.argv[3]
        if acc == "init":       # estado init <estado.json> <marcadores.json> [prueba]
            e = estado_init(_load(sys.argv[4]), len(sys.argv) > 5 and sys.argv[5] in ("si", "sí", "true", "1"))
        else:
            e = _load(ruta)
        if acc == "siguiente":
            print(json.dumps(estado_siguiente(e))); _save(ruta, e); sys.exit(0)
        elif acc == "hecho":    # estado hecho <estado.json> <paso> [nota]
            estado_marcar(e, sys.argv[4], "hecho", " ".join(sys.argv[5:]))
        elif acc == "fallo":    # estado fallo <estado.json> <paso> <motivo>
            estado_marcar(e, sys.argv[4], "fallo", " ".join(sys.argv[5:]))
        elif acc == "latido":
            e["ultimo_latido"] = _ahora().isoformat()
        elif acc == "candado":
            print(estado_candado(e)); sys.exit(0)
        elif acc == "reanudar": # estado reanudar <estado.json> [AAAA-MM-DDTHH:MM hora de Madrid]
            estado_reanudar(e, sys.argv[4] if len(sys.argv) > 4 else None)
        elif acc == "minimo":
            e["modo_minimo"] = True
        _save(ruta, e)
        print(json.dumps(estado_resumen(e), ensure_ascii=False))
    elif cmd == "validar":    # validar <parte> <carpeta> <marcadores.json>
        r = validar(int(sys.argv[2]), sys.argv[3], _load(sys.argv[4]))
        print(json.dumps(r, ensure_ascii=False, indent=2))
        sys.exit(0 if r["ok"] else 1)
    elif cmd == "validar_final":  # validar_final <carpeta> <marcadores.json>
        r = validar_final(sys.argv[2], _load(sys.argv[3]))
        print(json.dumps(r, ensure_ascii=False, indent=2))
        sys.exit(0 if r["ok"] else 1)
    elif cmd == "registrar":  # registrar <historial.json> <carpeta> [evaluacion.json]
        h = _load(sys.argv[2])
        ev = _load(sys.argv[4]) if len(sys.argv) > 4 else None
        h, out = registrar(h, sys.argv[3], ev)
        out["propuestas"] = propuestas_automaticas(h)
        _save(sys.argv[2], h)
        print(json.dumps(out, ensure_ascii=False, indent=2))
    elif cmd == "rellenar":   # rellenar <plantilla.md> <valores.json> <salida.md>
        with open(sys.argv[2], encoding="utf-8") as fh: plantilla = fh.read()
        txt, pend = rellenar(plantilla, _load(sys.argv[3]))
        with open(sys.argv[4], "w", encoding="utf-8") as fh: fh.write(txt)
        print("marcadores sin rellenar:", pend if pend else "ninguno")
        sys.exit(1 if pend else 0)
    else:
        print(__doc__)
