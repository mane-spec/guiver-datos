#!/usr/bin/env python3
"""Insumos del paso 7 del plan (18-dic-2026): datos de opciones de Cboe y calendario macro histórico.

1) Opciones (Cboe, CSV públicos de sus índices de volatilidad; fuente autorizada por el usuario el 18-dic-2026):
   VIX (30 días), VIX9D (9 días), VIX3M (3 meses), VVIX (volatilidad del VIX), SKEW (asimetría de la cola).
   Salida: opciones.csv (fecha, cierres y ratios VIX9D/VIX y VIX/VIX3M). Comprobación: el VIX de Cboe frente a VIXCLS de FRED.
2) Calendario 2006–2026 de días con evento macro de EE. UU.:
   - FOMC: día de la decisión (último día de la reunión). Fuente: federalreserve.gov (fomchistoricalAAAA.htm hasta 2020,
     fomccalendars.htm desde 2021). Las reuniones/llamadas no programadas van aparte (fomc_extra_solo_analisis: no se conocían de antemano, no usar como variable de la previsión).
   - CPI y Employment Situation (NFP): fechas de publicación de ALFRED (St. Louis Fed), release 10 (CPI) y 50 (empleo).
   Salida: calendario.csv con una fila por día laborable (lun–vie) y variables 0/1 más distancias en días laborables.
Todo lo que se conoce de antemano (el calendario) sirve el domingo para la semana siguiente; las opciones, con el cierre del viernes.
Uso: python3 insumos.py --bajar   (descarga a datos/; en GitHub Actions, desde aquí Cboe y FRED están bloqueados)
     python3 insumos.py           (procesa, comprueba y escribe opciones.csv, calendario.csv y resumen.md/json)
"""
import csv, datetime as dt, json, os, re, sys, time, urllib.request
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, "datos")
UA = "GuiverResearch-datos/1.0 (+github actions; estudio)"
DESDE, HASTA = dt.date(2006, 1, 1), dt.date(2026, 12, 31)

CBOE = ["VIX", "VIX9D", "VIX3M", "VVIX", "SKEW"]
CBOE_URLS = ["https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv",
             "https://cdn.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv"]
ALFRED = {"cpi": 10, "nfp": 50}
MESES = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def get(url, intentos=3):
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            return urllib.request.urlopen(req, timeout=90).read()
        except Exception as e:
            err = e
            time.sleep(3 * (i + 1))
    raise err


def bajar():
    os.makedirs(DATOS, exist_ok=True)
    fallos = []
    for s in CBOE:
        for u in CBOE_URLS:
            try:
                b = get(u.format(s=s))
                if b"," not in b[:200]: raise ValueError("no parece CSV")
                open(os.path.join(DATOS, f"cboe_{s}.csv"), "wb").write(b); print("ok", s, len(b)); break
            except Exception as e:
                print("fallo", s, u, e)
        else:
            fallos.append(s)
    for k, rid in ALFRED.items():
        try:
            b = get(f"https://alfred.stlouisfed.org/release/downloaddates?rid={rid}&ff=txt")
            open(os.path.join(DATOS, f"alfred_{k}.txt"), "wb").write(b); print("ok", k, len(b))
        except Exception as e:
            print("fallo", k, e); fallos.append(k)
    for a in range(2006, 2021):
        try:
            b = get(f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{a}.htm")
            open(os.path.join(DATOS, f"fed_{a}.htm"), "wb").write(b); print("ok fed", a)
        except Exception as e:
            print("fallo fed", a, e); fallos.append(f"fed{a}")
    try:
        b = get("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm")
        open(os.path.join(DATOS, "fed_actual.htm"), "wb").write(b); print("ok fed actual")
    except Exception as e:
        print("fallo fed actual", e); fallos.append("fed_actual")
    json.dump({"fecha": dt.datetime.utcnow().isoformat(timespec="seconds") + "Z", "fallos": fallos},
              open(os.path.join(DATOS, "descarga.json"), "w"), indent=1)


# ---------- opciones ----------
def fecha_cboe(t):
    t = t.strip()
    for f in ("%m/%d/%Y", "%Y-%m-%d", "%m/%d/%y"):
        try: return dt.datetime.strptime(t, f).date()
        except ValueError: pass
    return None


def leer_cboe(s):
    p = os.path.join(DATOS, f"cboe_{s}.csv")
    if not os.path.exists(p): return {}
    filas = list(csv.reader(open(p, encoding="utf-8-sig")))
    cab = [c.strip().upper() for c in filas[0]]
    col = cab.index("CLOSE") if "CLOSE" in cab else (cab.index(s) if s in cab else len(cab) - 1)
    out = {}
    for r in filas[1:]:
        if len(r) <= col: continue
        f = fecha_cboe(r[0])
        try: v = float(r[col])
        except ValueError: continue
        if f and v > 0: out[f] = v
    if s == "VVIX":  # 2006 trae valores imposibles (15,71 el 15-mar-2006…; el VVIX no baja de ~60) y huecos: empieza en 2007
        out = {f: v for f, v in out.items() if f >= dt.date(2007, 1, 1) and v >= 50}
    return out


def leer_fred_vix():
    p = os.path.join(AQUI, "..", "2026-12-18-cesta-fx", "datos", "VIXCLS.csv")
    out = {}
    if os.path.exists(p):
        for r in list(csv.reader(open(p)))[1:]:
            try: out[dt.date.fromisoformat(r[0])] = float(r[1])
            except (ValueError, IndexError): pass
    return out


def opciones():
    series = {s: leer_cboe(s) for s in CBOE}
    fechas = sorted(set().union(*[set(v) for v in series.values()]))
    fechas = [f for f in fechas if DESDE <= f <= HASTA]
    with open(os.path.join(AQUI, "opciones.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["fecha", "vix", "vix9d", "vix3m", "vvix", "skew", "vix9d_vix", "vix_vix3m"])
        for f in fechas:
            v = {s: series[s].get(f) for s in CBOE}
            r1 = round(v["VIX9D"] / v["VIX"], 4) if v["VIX9D"] and v["VIX"] else ""
            r2 = round(v["VIX"] / v["VIX3M"], 4) if v["VIX"] and v["VIX3M"] else ""
            w.writerow([f.isoformat()] + ["" if v[s] is None else v[s] for s in CBOE] + [r1, r2])
    for s in CBOE:
        with open(os.path.join(AQUI, f"{s.lower()}.csv"), "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["fecha", "valor"])
            for f in sorted(series[s]):
                if DESDE <= f <= HASTA: w.writerow([f.isoformat(), series[s][f]])
    res = {}
    for s in CBOE:
        d = {f: x for f, x in series[s].items() if DESDE <= f <= HASTA}
        if not d: res[s] = {"ok": False}; continue
        fs = sorted(d)
        huecos = [(fs[i - 1].isoformat(), fs[i].isoformat()) for i in range(1, len(fs)) if (fs[i] - fs[i - 1]).days > 5]
        xs = sorted(d.values())
        res[s] = {"ok": True, "desde": fs[0].isoformat(), "hasta": fs[-1].isoformat(), "dias": len(fs),
                  "min": xs[0], "mediana": xs[len(xs) // 2], "max": xs[-1], "huecos_mas_de_5_dias": huecos[:10]}
    fv = leer_fred_vix(); cv = series["VIX"]
    comunes = [f for f in cv if f in fv and DESDE <= f <= HASTA]
    difs = [abs(cv[f] - fv[f]) for f in comunes]
    res["comprobacion_vix_fred"] = {"dias_comunes": len(comunes),
                                    "iguales_0_01": sum(d <= 0.011 for d in difs),
                                    "dif_max": round(max(difs), 3) if difs else None,
                                    "ejemplos_dif": sorted([(f.isoformat(), cv[f], fv[f]) for f in comunes if abs(cv[f] - fv[f]) > 0.011])[:8]}
    r = [series["VIX9D"][f] / series["VIX"][f] for f in fechas if series["VIX9D"].get(f) and series["VIX"].get(f)]
    if r:
        r.sort(); res["vix9d_vix"] = {"n": len(r), "p10": round(r[len(r) // 10], 3), "mediana": round(r[len(r) // 2], 3),
                                      "p90": round(r[9 * len(r) // 10], 3), "pct_mayor_1": round(100 * sum(x > 1 for x in r) / len(r), 1)}
    return res


# ---------- calendario ----------
def leer_alfred(k):
    p = os.path.join(DATOS, f"alfred_{k}.txt")
    if not os.path.exists(p): return set()
    # solo las líneas que son una fecha (la cabecera también lleva fechas: «File Created», «Period End»)
    return {dt.date.fromisoformat(l.strip()) for l in open(p, encoding="utf-8", errors="ignore") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", l.strip())}


def depurar(evs, quedarse):
    """ALFRED guarda también publicaciones que no son el informe mensual: revisión anual de factores estacionales del CPI
    (febrero, unos días antes del CPI) y correcciones o revisiones de referencia del empleo (días después del informe).
    Si un mes tiene dos fechas, el CPI se queda con la última y el empleo con la primera. Devuelve (fechas, descartadas)."""
    por_mes = defaultdict(list)
    for f in evs: por_mes[(f.year, f.month)].append(f)
    buenas, fuera = set(), []
    for k, fs in por_mes.items():
        fs.sort(); elegida = fs[-1] if quedarse == "ultima" else fs[0]
        buenas.add(elegida); fuera += [f for f in fs if f != elegida]
    return buenas, sorted(fuera)


def _mes(t): return [x[:3] for x in MESES].index(t.lower()[:3]) + 1


def fomc_historico():
    """fomchistoricalAAAA.htm: títulos tipo «January 30-31 Meeting - 2007», «April 30-May 1 Meeting», «March 10 Conference Call»."""
    prog, extra = set(), set()
    M = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    pat = re.compile(r"(" + M + r"(?:/" + M + r")?)\s+(\d{1,2})"
                     r"(?:\s*[-–]\s*(?:(" + M + r")\s+)?(\d{1,2}))?"
                     r"\s*(?:\((unscheduled)\)\s*)?(Meeting|Conference Call)(?:\s*\((unscheduled)\))?\s*-\s*(\d{4})", re.I)
    for a in range(2006, 2021):
        p = os.path.join(DATOS, f"fed_{a}.htm")
        if not os.path.exists(p): continue
        txt = re.sub(r"<[^>]+>", " ", open(p, encoding="utf-8", errors="ignore").read())
        txt = re.sub(r"\s+", " ", txt)
        for m in pat.finditer(txt):
            m1, d1, m2, d2, u1, tipo, u2, an = m.groups()
            an = int(an)
            if an != a: continue
            if "/" in m1:  # «Jan/Feb 31-1»: el día de la decisión cae en el segundo mes
                m1 = m1.split("/")[1] if d2 and int(d2) < int(d1) else m1.split("/")[0]
            mes = _mes(m2) if m2 else _mes(m1)
            dia = int(d2) if d2 else int(d1)
            f = dt.date(an, mes, dia)
            if tipo.lower() == "meeting" and not (u1 or u2): prog.add(f)
            else: extra.add(f)
    return prog, extra


def fomc_actual():
    """fomccalendars.htm: por año, bloques con mes («January», «Apr/May») y fechas («27-28», «30-1*»)."""
    p = os.path.join(DATOS, "fed_actual.htm")
    prog, extra = set(), set()
    if not os.path.exists(p): return prog, extra
    html = open(p, encoding="utf-8", errors="ignore").read()
    partes = re.split(r"(\d{4}) FOMC Meetings", html)
    for i in range(1, len(partes) - 1, 2):
        an = int(partes[i]); bloque = partes[i + 1]
        for m in re.finditer(r'fomc-meeting__month[^>]*>\s*(?:<[^>]+>\s*)*([A-Za-z/]+)\s*(?:<[^>]+>\s*)*</div>\s*'
                             r'<div[^>]*fomc-meeting__date[^>]*>\s*(?:<[^>]+>\s*)*([^<]+)', bloque):
            mes_t, fecha_t = m.group(1), m.group(2).strip()
            meses = [x[:3].lower() for x in mes_t.split("/")]
            nums = re.findall(r"\d{1,2}", fecha_t)
            if not nums: continue
            mes_txt = meses[-1]
            mes = [x[:3] for x in MESES].index(mes_txt) + 1
            f = dt.date(an, mes, int(nums[-1]))
            # el bloque de reunión de la misma fila dice si es no programada (notation vote, unscheduled)
            cola = bloque[m.end(): m.end() + 400].lower()
            if "notation" in fecha_t.lower(): continue  # votos por escrito: no son reuniones
            if "unscheduled" in fecha_t.lower() or "unscheduled" in cola.split("fomc-meeting__month")[0]: extra.add(f)
            else: prog.add(f)
    return prog, extra


# 2027: fechas ya publicadas (copia de sistema/motor/calendario_eventos.json de main, 18-dic-2026). FOMC 2027 tentativo
# hasta que la Fed lo confirme (la Fed aún no lista la reunión de diciembre de 2027). Marcadas con tentativo=1.
FUTURO = {"fomc": ["2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-10-27", "2027-11-17"],
          "cpi": ["2027-01-13", "2027-02-11", "2027-03-10", "2027-04-13", "2027-05-12", "2027-06-10", "2027-07-14", "2027-08-11",
                  "2027-09-14", "2027-10-14", "2027-11-10", "2027-12-10"],
          "nfp": ["2027-01-08", "2027-02-05", "2027-03-05", "2027-04-02", "2027-05-07", "2027-06-04", "2027-07-02", "2027-08-06",
                  "2027-09-03", "2027-10-08", "2027-11-05", "2027-12-03"]}
HASTA_CAL = dt.date(2027, 12, 31)
# Festivos de la bolsa de EE. UU. (NYSE) posteriores al último cierre de Cboe; antes, día de mercado = día con cierre del VIX.
FESTIVOS_FUTUROS = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
                    "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}
# Calendario alterado por cierres del gobierno: fechas de CPI/empleo cambiadas con poco aviso (el domingo previo no se
# conocían). En estas ventanas, dias_hasta_cpi/nfp usan la fecha real → posible mirada al futuro; mejor excluirlas o marcarlas.
ALTERADO = [(dt.date(2013, 10, 1), dt.date(2013, 11, 8)), (dt.date(2025, 10, 1), dt.date(2025, 12, 19)),
            (dt.date(2026, 1, 30), dt.date(2026, 2, 13))]


def laborables():
    f = DESDE
    while f <= HASTA_CAL:
        if f.weekday() < 5: yield f
        f += dt.timedelta(days=1)


def calendario():
    cpi, cpi_fuera = depurar({f for f in leer_alfred("cpi") if DESDE <= f <= HASTA}, "ultima")
    nfp, nfp_fuera = depurar({f for f in leer_alfred("nfp") if DESDE <= f <= HASTA}, "primera")
    hp, he = fomc_historico(); ap, ae = fomc_actual()
    fomc = {f for f in hp | ap if DESDE <= f <= HASTA}
    ultimo = max(fomc | cpi | nfp)
    for k, dest in (("fomc", fomc), ("cpi", cpi), ("nfp", nfp)):
        dest |= {dt.date.fromisoformat(x) for x in FUTURO[k] if dt.date.fromisoformat(x) > ultimo}
    extra_reunion = {f for f in (he | ae) if DESDE <= f <= HASTA} - fomc
    vix = leer_cboe("VIX"); ult_vix = max(vix)
    dias = list(laborables())
    mercado = [f for f in dias if (f in vix) if f <= ult_vix] + [f for f in dias if f > ult_vix and f.isoformat() not in FESTIVOS_FUTUROS]
    es_mercado = set(mercado)

    def siguiente_mercado(f, incluido=False):
        if not incluido: f += dt.timedelta(days=1)
        while f not in es_mercado and f <= HASTA_CAL: f += dt.timedelta(days=1)
        return f
    # Reuniones/llamadas no programadas (criterio: las que la Fed lista como «unscheduled meeting» o «conference call»;
    # no se cuentan los «notation vote»). Se marcan en el siguiente día de mercado, porque casi siempre se anunciaron
    # a la mañana siguiente (21-ene-2008 → 22-ene, 7-oct-2008 → 8-oct, 2-mar-2020 → 3-mar, dom 15-mar-2020 → lun 16-mar).
    # SOLO PARA ANÁLISIS: no se conocían el domingo anterior, así que no pueden ser variable de la previsión.
    extra = {siguiente_mercado(f) for f in extra_reunion}
    post_fomc = {siguiente_mercado(f) for f in fomc}
    # para contar distancias en días de mercado, un evento en día sin bolsa (p. ej. empleo en Viernes Santo) cuenta en el siguiente
    pos = {f: i for i, f in enumerate(mercado)}
    def hasta(evs):
        evi = sorted({pos[siguiente_mercado(f, True)] for f in evs if siguiente_mercado(f, True) in pos})
        out, j = {}, 0
        for i in range(len(mercado)):
            while j < len(evi) and evi[j] < i: j += 1
            out[mercado[i]] = evi[j] - i if j < len(evi) else ""
        return out
    hf, hc, hn = hasta(fomc), hasta(cpi), hasta(nfp)
    with open(os.path.join(AQUI, "calendario.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["fecha", "dia_mercado", "fomc", "post_fomc", "vispera_fomc", "cpi", "nfp", "evento_macro",
                    "dias_hasta_fomc", "dias_hasta_cpi", "dias_hasta_nfp", "calendario_alterado", "tentativo", "fomc_extra_solo_analisis"])
        for f in dias:
            m = f in es_mercado
            alt = any(a <= f <= b for a, b in ALTERADO)
            w.writerow([f.isoformat(), int(m), int(f in fomc), int(f in post_fomc), int(m and hf.get(f) == 1),
                        int(f in cpi), int(f in nfp), int(f in fomc or f in cpi or f in nfp),
                        hf.get(f, ""), hc.get(f, ""), hn.get(f, ""), int(alt), int(f > dt.date(2026, 12, 18)), int(f in extra)])
    eventos_sin_mercado = sorted(f"{f.isoformat()} {k}" for k, evs in (("fomc", fomc), ("cpi", cpi), ("nfp", nfp))
                                 for f in evs if f not in es_mercado)
    # comprobaciones
    def por_año(evs): return dict(sorted(Counter(f.year for f in evs).items()))
    def meses_raros(evs):
        c = Counter((f.year, f.month) for f in evs)
        out = []
        for a in range(2006, 2027):
            for m in range(1, 13):
                if dt.date(a, m, 1) > dt.date(2026, 12, 18): continue
                if c[(a, m)] != 1: out.append(f"{a}-{m:02d}:{c[(a, m)]}")
        return out
    fomc_h = {f for f in fomc if f <= HASTA}; cpi_h = {f for f in cpi if f <= HASTA}; nfp_h = {f for f in nfp if f <= HASTA}
    finde = sorted(f.isoformat() for f in cpi | nfp | fomc if f.weekday() >= 5)
    nfp_no_viernes = sorted(f.isoformat() for f in nfp if f.weekday() != 4)
    json.dump({"nota": "Fechas 2006-2027 (2027 tentativo, copiado de sistema/motor/calendario_eventos.json). FOMC: día de la decisión de las reuniones programadas (federalreserve.gov). "
               "fomc_extra_solo_analisis (NO usar como variable de la previsión: no se conocía de antemano): día de mercado siguiente a una reunión o llamada no programada (no todas cambiaron tipos). "
               "CPI y NFP: publicaciones de ALFRED (release 10 y 50) depuradas (ver insumos.py). Generado por insumos.py.",
               "fomc": sorted(f.isoformat() for f in fomc), "fomc_extra_solo_analisis": sorted(f.isoformat() for f in extra),
               "cpi": sorted(f.isoformat() for f in cpi), "nfp": sorted(f.isoformat() for f in nfp)},
              open(os.path.join(AQUI, "calendario_eventos.json"), "w"), indent=1)
    return {"cpi_descartadas": [f.isoformat() for f in cpi_fuera], "nfp_descartadas": [f.isoformat() for f in nfp_fuera],
            "fomc_por_año": por_año(fomc_h), "fomc_extra_reunion": sorted(f.isoformat() for f in extra_reunion),
            "fomc_extra": sorted(f.isoformat() for f in extra),
            "cpi_por_año": por_año(cpi_h), "nfp_por_año": por_año(nfp_h),
            "cpi_meses_sin_exactamente_1": meses_raros(cpi_h), "nfp_meses_sin_exactamente_1": meses_raros(nfp_h),
            "eventos_en_fin_de_semana": finde, "nfp_no_en_viernes": nfp_no_viernes,
            "coinciden_fomc_cpi": sorted(f.isoformat() for f in fomc & cpi),
            "eventos_en_dia_sin_bolsa": eventos_sin_mercado, "dias_mercado": len(mercado),
            "dias_laborables": len(dias), "dias_con_evento": sum(1 for f in dias if f in fomc or f in cpi or f in nfp),
            "fomc_lista": sorted(f.isoformat() for f in fomc_h)}


def comprobar_frente_motor(cal):
    """Las fechas 2024–2026 deben coincidir con las ya usadas en modelo3.py / calendario_eventos.json."""
    sys.path.insert(0, os.path.join(AQUI, "..", "2026-12-18-base-historica"))
    out = {}
    try:
        src = open(os.path.join(AQUI, "..", "2026-12-18-base-historica", "modelo3.py")).read()
        filas = list(csv.DictReader(open(os.path.join(AQUI, "calendario.csv"))))
        for nombre, col in (("FOMC", "fomc"), ("CPI", "cpi"), ("NFP", "nfp")):
            m = re.search(nombre + r"\s*=\s*\{([^}]*)\}", src)
            ref = set(re.findall(r"\d{4}-\d{2}-\d{2}", m.group(1))) if m else set()
            nuestro = {r["fecha"] for r in filas if r[col] == "1" and r["fecha"] >= "2024-01-01"}
            ref = {f for f in ref if f <= "2026-12-31"}
            out[nombre] = {"solo_referencia": sorted(ref - nuestro), "solo_nuestro": sorted(nuestro - ref), "coinciden": len(ref & nuestro)}
    except Exception as e:
        out["error"] = str(e)
    return out


def main():
    if "--bajar" in sys.argv:
        bajar(); return
    res = {"opciones": opciones(), "calendario": calendario()}
    res["calendario_frente_modelo3"] = comprobar_frente_motor(res["calendario"])
    if os.path.exists(os.path.join(DATOS, "descarga.json")):
        res["descarga"] = json.load(open(os.path.join(DATOS, "descarga.json")))
    import hashlib
    res["huellas_sha256"] = {n: hashlib.sha256(open(os.path.join(DATOS, n), "rb").read()).hexdigest()[:16]
                             for n in sorted(os.listdir(DATOS)) if n != "descarga.json"}
    json.dump(res, open(os.path.join(AQUI, "resumen.json"), "w"), indent=1, ensure_ascii=False)
    o, c = res["opciones"], res["calendario"]
    L = ["# Insumos del paso 7: opciones (Cboe) y calendario macro", "",
         "Generado por insumos.py. Detalle completo en resumen.json.", "", "## Opciones (Cboe)", "",
         "| serie | desde | hasta | días | mín | mediana | máx |", "|---|---|---|---|---|---|---|"]
    for s in CBOE:
        x = o[s]
        L.append(f"| {s} | " + (" | ".join(str(x[k]) for k in ("desde", "hasta", "dias", "min", "mediana", "max")) if x.get("ok") else "sin datos | | | | | ") + " |")
    L += ["", f"Comprobación VIX Cboe frente a VIXCLS de FRED: {o['comprobacion_vix_fred']}", "",
          f"VIX9D/VIX: {o.get('vix9d_vix')}", "", "## Calendario", "",
          f"- FOMC programadas por año: {c['fomc_por_año']}", f"- FOMC no programadas (fecha de la reunión): {c['fomc_extra_reunion']}",
          f"- … marcadas en fomc_extra_solo_analisis el siguiente día de mercado: {c['fomc_extra']}",
          f"- Eventos en día sin bolsa (cuentan en el siguiente día de mercado para dias_hasta_*): {c['eventos_en_dia_sin_bolsa']}",
          f"- Días de mercado: {c['dias_mercado']}",
          f"- CPI por año: {c['cpi_por_año']}", f"- NFP por año: {c['nfp_por_año']}",
          f"- Meses con CPI distinto de 1: {c['cpi_meses_sin_exactamente_1']}",
          f"- Meses con NFP distinto de 1: {c['nfp_meses_sin_exactamente_1']}",
          f"- NFP que no caen en viernes: {c['nfp_no_en_viernes']}",
          f"- Eventos en fin de semana (deben ser 0): {c['eventos_en_fin_de_semana']}",
          f"- FOMC y CPI el mismo día: {c['coinciden_fomc_cpi']}",
          f"- Días laborables: {c['dias_laborables']}; con evento: {c['dias_con_evento']}", "",
          f"Comparación con las fechas 2024–2026 de modelo3.py: {res['calendario_frente_modelo3']}", ""]
    open(os.path.join(AQUI, "resumen.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
