#!/usr/bin/env python3
"""
Guiver Research · paquete de datos semanal (sistema híbrido).

Se ejecuta en GitHub Actions (internet abierto) y deja en paquete/<CORTE>/
las series que los investigadores sacaban con WebFetch, en el MISMO formato
de CSV que piden investigadores.md:
    serie,fecha,valor,unidad,fuente,estado,retraso_dias,nota

Solo fuentes oficiales o abiertas SIN clave. Cada fuente va aislada: si una
falla, se anota en manifiesto.json y el resto sigue (el orquestador usa
WebFetch como respaldo para lo que falte).

Uso:
    python3 datos.py                      # CORTE = último viernes
    python3 datos.py --corte 2026-11-13   # CORTE explícito
    python3 datos.py --selftest           # prueba sin red
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

UA = "GuiverResearch-datos/1.0 (+github actions)"
CAB = ["serie", "fecha", "valor", "unidad", "fuente", "estado", "retraso_dias", "nota"]

# ------------------------------------------------------------------ series
FRED = {
    # serie: (unidad, parte, nota)
    "IORB": ("%", "P1-A", "solo contraste; fuente principal = nota de implementación del FOMC"),
    "WRESBAL": ("mm USD", "P1-B", "reservas semanales (miércoles)"),
    "BAMLC0A0CM": ("%", "P3-B", "IG OAS (×100 = pb)"),
    "BAMLH0A0HYM2": ("%", "P3-B", "HY OAS (×100 = pb)"),
    "BAMLH0A2HYB": ("%", "P3-B", "Single-B OAS (×100 = pb)"),
    "BAMLH0A3HYC": ("%", "P3-B", "CCC OAS (×100 = pb)"),
    "BAMLH0A0HYM2EY": ("%", "P3-B", "HY rentabilidad total (P-037)"),
    "BAMLH0A2HYBEY": ("%", "P3-B", "B rentabilidad; puede ir cortada (STALE)"),
    "BAMLH0A3HYCEY": ("%", "P3-B", "CCC rentabilidad; puede ir cortada (STALE)"),
    "DGS2": ("%", "P3-B/P3-C", "Treasury 2Y (actas P-035)"),
    "DGS5": ("%", "P3-B", "Treasury 5Y"),
    "SP500": ("índice", "P3-F", "cierre S&P 500"),
    "NASDAQ100": ("índice", "P3-F", "cierre Nasdaq 100"),
    "VIXCLS": ("índice", "P3-motor7", "VIX al cierre; 400 días para el percentil de 1 año (motor 7)"),
    "VXVCLS": ("índice", "P3-motor7", "VIX a 3 meses (estructura VIX/VIX3M, motor 7)"),
}
FRED_VENTANA_DIAS = {"VIXCLS": 400}   # series que necesitan más historia que la ventana general de 12 semanas

NYFED = "https://markets.newyorkfed.org/api"
FISCAL = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"


# ------------------------------------------------------------------ utilidades
def ultimo_viernes(hoy=None):
    hoy = hoy or dt.date.today()
    return hoy - dt.timedelta(days=(hoy.weekday() - 4) % 7)


def dias_habiles(desde, hasta, cerrados=frozenset()):
    """Días hábiles (lun–vie, sin los días de `cerrados`) entre dos fechas; 0 si desde >= hasta."""
    if desde >= hasta:
        return 0
    n, d = 0, desde
    while d < hasta:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in cerrados:
            n += 1
    return n


# ------------------------------------------------------------------ calendario de bonos (P-055)
# Cierres completos recomendados por SIFMA para el mercado de bonos de EE. UU.
# Comprobados el 1-dic-2026 (sifma.org, recomendaciones 2026 y 2027). Los cierres
# parciales (p. ej. Viernes Santo 3-abr-2026, 12:00) NO cuentan como cierre.
# Ampliar cada año. Si se queda corta, el cálculo vuelve a lun–vie (como antes).
SIFMA_CIERRES = frozenset(dt.date.fromisoformat(x) for x in (
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-05-25", "2026-06-19",
    "2026-07-03", "2026-09-07", "2026-10-12", "2026-11-11", "2026-11-26",
    "2026-12-25", "2027-01-01",
))
SIFMA_HASTA = dt.date(2027, 1, 1)
# Series diarias de bonos/crédito: sus filas de días cerrados se quitan.
SERIES_BONOS_DIARIAS = {"IORB", "DGS2", "DGS5", "BAMLC0A0CM", "BAMLH0A0HYM2", "BAMLH0A2HYB",
                        "BAMLH0A3HYC", "BAMLH0A0HYM2EY", "BAMLH0A2HYBEY", "BAMLH0A3HYCEY"}
# Series con otro calendario (bolsa, fixing del BCE): retraso en lun–vie, como antes.
CALENDARIO_PROPIO = ("SP500", "NASDAQ100", "AUDJPY", "VIXCLS", "VXVCLS", "VIX9D", "VIX_CBOE", "VIX3M_CBOE")


def calendario_bonos(filas):
    """Días de cierre del mercado de bonos. Lista SIFMA, salvo que el 2Y del Tesoro (H.15)
    tenga dato ese día (entonces estuvo abierto), más los días con fila vacía del 2Y
    anteriores a su último dato válido."""
    dgs2 = [(dt.date.fromisoformat(f["fecha"]), f["valor"]) for f in filas if f["serie"] == "DGS2"]
    con_dato = {d for d, v in dgs2 if v not in (None, "")}
    ultimo = max(con_dato, default=None)
    vacios = {d for d, v in dgs2 if v in (None, "") and ultimo and d < ultimo and d.weekday() < 5}
    return frozenset((SIFMA_CIERRES - con_dato) | vacios)


def aplicar_calendario_bonos(filas, corte, man, cerrados):
    """Quita filas de series diarias de bonos en días cerrados y recalcula retraso_dias
    en días hábiles de bonos. Actualiza 'filas' y 'ultima' del manifiesto de esas series."""
    out, quitadas = [], {}
    for f in filas:
        d = dt.date.fromisoformat(f["fecha"])
        if f["serie"] in SERIES_BONOS_DIARIAS and d in cerrados:
            quitadas[f["serie"]] = quitadas.get(f["serie"], 0) + 1
            continue
        if not f["serie"].startswith(CALENDARIO_PROPIO):
            f["retraso_dias"] = dias_habiles(d, corte, cerrados)
        out.append(f)
    for serie, n in quitadas.items():
        m = man.get(serie)
        if m and m.get("ok"):
            m["filas"] = m.get("filas", 0) - n
            m["ultima"] = max((f["fecha"] for f in out if f["serie"] == serie and f["valor"] not in (None, "")),
                              default=None)
    return out, quitadas


def get(url, intentos=3, espera=4):
    ultimo = None
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            ultimo = e
            time.sleep(espera * (i + 1))
    raise RuntimeError(f"{type(ultimo).__name__}: {ultimo}")


def fred_csv(serie):
    """CSV de FRED (fecha, valor). Con FRED_API_KEY (secreto de GitHub) usa la API oficial; si no hay clave o falla,
    fredgraph.csv. FRED da 403 a fredgraph desde Actions desde el 19-dic-2026. La clave nunca sale en errores ni manifiesto."""
    clave = os.environ.get("FRED_API_KEY", "").strip()
    err = None
    if clave:
        url = ("https://api.stlouisfed.org/fred/series/observations?"
               + urllib.parse.urlencode({"series_id": serie, "api_key": clave, "file_type": "json"}))
        try:
            js = json.loads(get(url))
            return "observation_date," + serie + "\n" + "".join(f"{o['date']},{o['value']}\n" for o in js.get("observations", [])), "FRED API"
        except Exception as e:  # noqa: BLE001
            err = "API: " + str(e).replace(clave, "***")
    try:
        return get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}"), "FRED"
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(((err + "; ") if err else "") + "fredgraph: " + str(e)) from None


def fila(serie, fecha, valor, unidad, fuente, corte, nota="", estado=None):
    f = dt.date.fromisoformat(fecha[:10])
    if estado is None:
        estado = "CONFIRMED" if valor not in (None, "") else "NOT AVAILABLE"
    return {
        "serie": serie, "fecha": f.isoformat(), "valor": "" if valor is None else valor,
        "unidad": unidad, "fuente": fuente, "estado": estado,
        "retraso_dias": dias_habiles(f, corte), "nota": nota,
    }


def a_num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------ parsers (sin red, testeables)
def parse_fred(texto, serie):
    """fredgraph.csv: 1ª columna fecha, 2ª valor ('.' = vacío)."""
    out = []
    lector = csv.reader(io.StringIO(texto))
    next(lector, None)
    for r in lector:
        if len(r) < 2 or not r[0]:
            continue
        out.append((r[0], a_num(r[1])))
    return out


def parse_nyfed_tipos(js):
    out = []
    for r in js.get("refRates", []):
        out.append({
            "tipo": r.get("type"), "fecha": r.get("effectiveDate"),
            "tipo_pct": r.get("percentRate"),
            "p1": r.get("percentPercentile1"), "p25": r.get("percentPercentile25"),
            "p75": r.get("percentPercentile75"), "p99": r.get("percentPercentile99"),
            "volumen_bn": r.get("volumeInBillions"),
        })
    return out


def parse_nyfed_rp(js):
    """Suma por día y tipo (Repo = SRF, Reverse Repo = ON RRP)."""
    ops = js.get("repo", {}).get("operations", [])
    agg = {}
    for o in ops:
        clave = (o.get("operationDate"), o.get("operationType"))
        a = agg.setdefault(clave, {"submitted": 0.0, "accepted": 0.0, "n": 0})
        a["submitted"] += a_num(o.get("totalAmtSubmitted")) or 0.0
        a["accepted"] += a_num(o.get("totalAmtAccepted")) or 0.0
        a["n"] += 1
    return [{"fecha": k[0], "tipo": k[1], **v} for k, v in sorted(agg.items())]


def parse_fiscal(js):
    return js.get("data", [])


# ------------------------------------------------------------------ fuentes
def f_fred(corte, desde, filas, man):
    for serie, (unidad, parte, nota) in FRED.items():
        d0 = corte - dt.timedelta(days=FRED_VENTANA_DIAS[serie]) if serie in FRED_VENTANA_DIAS else desde
        # FRED devuelve 403 si la URL lleva cosd/coed; sin ellos sirve la serie completa: se filtra aquí.
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}"
        try:
            texto, via = fred_csv(serie)
            obs = parse_fred(texto, serie)
            obs = [o for o in obs if d0.isoformat() <= o[0] <= corte.isoformat()]
            for fecha, v in obs:
                filas.append(fila(serie, fecha, v, unidad, "FRED", corte,
                                  nota, estado=None if v is not None else "PENDING"))
            ultima = max((o[0] for o in obs if o[1] is not None), default=None)
            man[serie] = {"ok": True, "parte": parte, "filas": len(obs), "ultima": ultima, "url": url, "via": via}
        except Exception as e:  # noqa: BLE001
            man[serie] = {"ok": False, "parte": parte, "error": str(e), "url": url}


TESORO_CURVA = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{a}/all"
                "?type=daily_treasury_yield_curve&field_tdr_date_value={a}&page&_format=csv")


def parse_curva_tesoro(texto, columna="2 Yr"):
    """CSV anual de la curva diaria del Tesoro: Date (MM/DD/AAAA) y una columna por plazo. [(fecha ISO, valor)] en orden."""
    lector = csv.DictReader(io.StringIO(texto.lstrip("\ufeff")))
    if columna not in (lector.fieldnames or []):
        raise RuntimeError(f"la curva del Tesoro no trae la columna «{columna}»")
    out = []
    for r in lector:
        try:
            m, d, a = r["Date"].strip().split("/")
            out.append((f"{a}-{int(m):02d}-{int(d):02d}", a_num(r[columna])))
        except (ValueError, AttributeError):
            continue
    return sorted(out)


def completar_dgs2(filas, curva, corte, desde):
    """Añade a DGS2 los días que FRED aún no tiene (el viernes: FRED lo publica el lunes) con la curva del Tesoro, que es el mismo dato.
    Si en los días que tienen los dos difieren más de 2 pb, no añade nada y lo dice. Devuelve las fechas añadidas."""
    fred = {f["fecha"]: a_num(f["valor"]) for f in filas if f["serie"] == "DGS2"}
    con = {k: v for k, v in fred.items() if v is not None}
    ultima = max(con, default="")
    distintos = [k for k, v in curva if k in con and v is not None and abs(v - con[k]) > 0.0201]
    if distintos:
        raise RuntimeError(f"la curva del Tesoro no coincide con FRED en {', '.join(distintos[-3:])}; no se usa")
    nuevas = [(k, v) for k, v in curva if v is not None and max(ultima, (desde - dt.timedelta(days=1)).isoformat()) < k <= corte.isoformat()]
    fechas = {k for k, _ in nuevas}
    filas[:] = [f for f in filas if not (f["serie"] == "DGS2" and f["fecha"] in fechas)]
    for k, v in nuevas:
        filas.append(fila("DGS2", k, v, "%", "Tesoro (curva diaria)", corte, "Treasury 2Y; FRED aún no lo tenía"))
    return sorted(fechas)


def f_dgs2_tesoro(corte, desde, filas, man):
    """El 2 años del último día (25-dic-2026, sí del usuario): FRED publica el viernes el lunes y la lectura del domingo se quedaba en el jueves."""
    ultima = max((f["fecha"] for f in filas if f["serie"] == "DGS2" and a_num(f["valor"]) is not None), default=None)
    url = TESORO_CURVA.format(a=corte.year)
    try:
        curva, errores = [], []
        for anio in range(dt.date.fromisoformat(ultima).year if ultima else desde.year, corte.year + 1):
            try:
                curva += parse_curva_tesoro(get(TESORO_CURVA.format(a=anio)))
            except Exception as e:  # noqa: BLE001  (el año nuevo sale vacío hasta su primer día)
                errores.append(f"{anio}: {e}")
        if not curva:
            raise RuntimeError(" | ".join(errores))
        nuevas = completar_dgs2(filas, curva, corte, desde)
        man["dgs2_tesoro"] = {"ok": True, "parte": "P3-B/P3-C", "filas": len(nuevas), "ultima": max((k for k, v in curva if v is not None and k <= corte.isoformat()), default=None),
                              "dias_anadidos": nuevas, "url": url}
        if nuevas and "DGS2" in man:
            m = man["DGS2"]
            if not m.get("ok"):
                m["ok"], m["filas"] = True, 0
                m["aviso"] = "FRED falló; serie entera de la curva del Tesoro. " + str(m.pop("error", ""))
            m["filas"], m["ultima"] = sum(1 for f in filas if f["serie"] == "DGS2"), nuevas[-1]
    except Exception as e:  # noqa: BLE001
        man["dgs2_tesoro"] = {"ok": False, "parte": "P3-B/P3-C", "error": str(e), "url": url}


def f_nyfed(corte, desde, filas, man, carpeta):
    url = f"{NYFED}/rates/all/search.json?startDate={desde}&endDate={corte}"
    try:
        tipos = parse_nyfed_tipos(json.loads(get(url)))
        for t in tipos:
            for campo, unidad in (("tipo_pct", "%"), ("p1", "%"), ("p25", "%"), ("p75", "%"),
                                  ("p99", "%"), ("volumen_bn", "bn USD")):
                if t.get(campo) is None:
                    continue
                nombre = t["tipo"] if campo == "tipo_pct" else f"{t['tipo']}_{campo}"
                filas.append(fila(nombre, t["fecha"], t[campo], unidad, "NY Fed API", corte))
        ult = {}
        for t in tipos:
            ult[t["tipo"]] = max(ult.get(t["tipo"], ""), t["fecha"] or "")
        man["nyfed_tipos"] = {"ok": True, "parte": "P1-A", "filas": len(tipos), "ultima": ult, "url": url}
    except Exception as e:  # noqa: BLE001
        man["nyfed_tipos"] = {"ok": False, "parte": "P1-A", "error": str(e), "url": url}

    candidatos = [
        f"{NYFED}/rp/all/all/results/search.json?startDate={desde}&endDate={corte}",
        f"{NYFED}/rp/results/search.json?startDate={desde}&endDate={corte}",
        f"{NYFED}/rp/all/all/results/last/150.json",
        f"{NYFED}/rp/all/all/results/lastTwoWeeks.json",
    ]
    try:
        js, url, errores = None, None, []
        for u in candidatos:
            try:
                js, url = json.loads(get(u, intentos=1)), u
                break
            except Exception as e:  # noqa: BLE001
                errores.append(f"{u.split('/api')[1]} → {e}")
        if js is None:
            raise RuntimeError(" | ".join(errores))
        with open(os.path.join(carpeta, "nyfed_rp_bruto.json"), "w") as fh:
            json.dump(js, fh)
        dias = parse_nyfed_rp(js)
        for d in dias:
            nombre = "ONRRP" if d["tipo"] == "Reverse Repo" else "SRF" if d["tipo"] == "Repo" else d["tipo"]
            filas.append(fila(f"{nombre}_aceptado", d["fecha"], d["accepted"] / 1e9, "bn USD",
                              "NY Fed API", corte, f"{d['n']} operaciones"))
            filas.append(fila(f"{nombre}_solicitado", d["fecha"], d["submitted"] / 1e9, "bn USD",
                              "NY Fed API", corte))
        man["nyfed_rp"] = {"ok": True, "parte": "P1-B", "filas": len(dias),
                           "ultima": max((d["fecha"] for d in dias), default=None), "url": url,
                           "intentos_fallidos": errores}
    except Exception as e:  # noqa: BLE001
        man["nyfed_rp"] = {"ok": False, "parte": "P1-B", "error": str(e), "url": url}


def fiscal_todo(ruta, filtro, orden="-record_date"):
    """Pagina hasta el final; devuelve todas las filas."""
    filas, pagina = [], 1
    while True:
        q = {"sort": orden, "page[size]": "1000", "page[number]": str(pagina)}
        if filtro:
            q["filter"] = filtro
        url = f"{FISCAL}{ruta}?" + urllib.parse.urlencode(q, safe=":,[]-")
        js = json.loads(get(url))
        datos = parse_fiscal(js)
        filas += datos
        total = js.get("meta", {}).get("total-pages", 1)
        if pagina >= total or not datos:
            return filas, url
        pagina += 1


def guardar_csv(ruta, filas):
    if not filas:
        open(ruta, "w").close()
        return
    campos = sorted({k for f in filas for k in f})
    with open(ruta, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def subasta_atrasada(clave, ultima, corte):
    """fiscaldata congeló en oct-2026 las APIs antiguas de subastas (siguen respondiendo, sin datos nuevos).
    Devuelve el texto del error si la copia está atrasada; None si está al día o no aplica."""
    limite = {"subastas": 21, "subastas_proximas": 0}.get(clave)
    if limite is None:
        return None
    try:
        u = dt.date.fromisoformat((ultima or "")[:10])
    except ValueError:
        return "sin fecha de subasta: API antigua de fiscaldata sin datos; usar subastas_td / proximas_td"
    if (corte - u).days > limite:
        return (f"atrasada: última subasta {u} (CORTE {corte}). fiscaldata congeló esta API en oct-2026; "
                "usar subastas_td / anunciadas_td / proximas_td (TreasuryDirect)")
    return None


def f_fiscal(corte, desde, filas, man, carpeta):
    # TGA diario (DTS)
    try:
        datos, url = fiscal_todo("/v1/accounting/dts/operating_cash_balance",
                                 f"record_date:gte:{desde},record_date:lte:{corte}")
        guardar_csv(os.path.join(carpeta, "dts_saldo_bruto.csv"), datos)
        n = 0
        for d in datos:
            tipo = (d.get("account_type") or "")
            if "Closing Balance" in tipo or "TGA" in tipo and "Closing" in tipo:
                v = a_num(d.get("open_today_bal")) or a_num(d.get("close_today_bal"))
                if v is not None:
                    filas.append(fila("TGA_cierre", d["record_date"], v / 1000, "bn USD",
                                      "fiscaldata DTS", corte, tipo))
                    n += 1
        man["tga"] = {"ok": n > 0, "parte": "P2-A", "filas": n,
                      "ultima": max((d["record_date"] for d in datos), default=None), "url": url,
                      **({} if n else {"error": "sin filas de cierre: revisar account_type en dts_saldo_bruto.csv"})}
    except Exception as e:  # noqa: BLE001
        man["tga"] = {"ok": False, "parte": "P2-A", "error": str(e)}

    # Subastas: 18 meses (comparables de 6 previas por tenor, TIPS incluidos)
    hace18 = corte - dt.timedelta(days=550)
    for clave, ruta, filtro, orden, parte in (
        ("subastas", "/v1/accounting/od/auctions_query",
         f"auction_date:gte:{hace18},auction_date:lte:{corte}", "-auction_date", "P2-C/P2-D"),
        ("subastas_proximas", "/v1/accounting/od/upcoming_auctions",
         None, "auction_date", "P2-B/P2-E"),
        ("buybacks", "/v1/accounting/od/buybacks_operations",
         f"operation_date:gte:{desde}", "-operation_date", "P2-A/P2-B"),
    ):
        try:
            datos, url = fiscal_todo(ruta, filtro, orden)
            guardar_csv(os.path.join(carpeta, f"{clave}.csv"), datos)
            campo = "operation_date" if clave == "buybacks" else "auction_date"
            ultima = max((d.get(campo) or "" for d in datos), default=None)
            man[clave] = {"ok": True, "parte": parte, "filas": len(datos), "ultima": ultima, "url": url,
                          "fuente": "fiscaldata (secundaria para subastas: puede ir semanas atrasada)"}
            viejo = subasta_atrasada(clave, ultima, corte)
            if viejo:
                man[clave].update({"ok": False, "error": viejo})
        except Exception as e:  # noqa: BLE001
            man[clave] = {"ok": False, "parte": parte, "error": str(e)}


def f_treasurydirect(corte, man, carpeta):
    """Fuente PRINCIPAL de subastas (resultados al día y anunciadas)."""
    base = "https://www.treasurydirect.gov/TA_WS/securities"
    hace18 = corte - dt.timedelta(days=550)
    dias = (dt.date.today() - hace18).days
    for clave, urls, parte in (
        ("subastas_td", [f"{base}/auctioned?format=json&days={dias}",
                         f"{base}/auctioned?format=json&days=365",
                         f"{base}/search?startDate={hace18:%m/%d/%Y}&endDate={corte:%m/%d/%Y}"
                         f"&dateFieldName=auctionDate&format=json"], "P2-C/P2-D"),
        ("anunciadas_td", [f"{base}/announced?format=json&days=30"], "P2-B/P2-E"),
        ("proximas_td", [f"{base}/upcoming?format=json"], "P2-B/P2-E"),
    ):
        datos, url, errores = None, None, []
        for u in urls:
            try:
                datos, url = json.loads(get(u, intentos=2)), u
                break
            except Exception as e:  # noqa: BLE001
                errores.append(f"{u.split('securities/')[1][:40]} → {e}")
        try:
            if datos is None:
                raise RuntimeError(" | ".join(errores))
            if isinstance(datos, dict):
                datos = datos.get("securityList") or datos.get("data") or []
            datos = [{k: v for k, v in d.items() if not isinstance(v, (dict, list))} for d in datos]
            if clave == "subastas_td":  # nada posterior al CORTE
                datos = [d for d in datos
                         if (d.get("competitiveAuctionCloseDate") or "")[:10] <= corte.isoformat()]
            guardar_csv(os.path.join(carpeta, f"{clave}.csv"), datos)
            # fecha de subasta en TreasuryDirect = competitiveAuctionCloseDate
            ultima = max(((d.get("competitiveAuctionCloseDate") or "")[:10] for d in datos), default=None)
            man[clave] = {"ok": True, "parte": parte, "filas": len(datos), "ultima": ultima, "url": url,
                          "intentos_fallidos": errores}
        except Exception as e:  # noqa: BLE001
            man[clave] = {"ok": False, "parte": parte, "error": str(e), "url": url}


def html_a_texto(html):
    """Texto plano de una página HTML (sin scripts ni estilos)."""
    from html.parser import HTMLParser

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.trozos, self.saltar = [], 0

        def handle_starttag(self, tag, attrs):
            if tag in ("script", "style", "noscript"):
                self.saltar += 1
            if tag in ("br", "p", "tr", "li", "h1", "h2", "h3", "h4", "div", "td", "th"):
                self.trozos.append("\n" if tag != "td" and tag != "th" else " | ")

        def handle_endtag(self, tag):
            if tag in ("script", "style", "noscript") and self.saltar:
                self.saltar -= 1

        def handle_data(self, d):
            if not self.saltar and d.strip():
                self.trozos.append(d.strip() + " ")

    p = P()
    p.feed(html)
    import re
    t = "".join(p.trozos)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


def f_fails(corte, filas, man, carpeta):
    """Fails de primary dealers (NY Fed, semanal, miércoles). Treasuries sin TIPS (D/R) y totales
    (suma de las seis clases: Treasuries sin TIPS, TIPS, agencias, MBS de agencia, otros MBS, corporativos)."""
    clases = {"USTET": "Treasuries sin TIPS", "UST": "TIPS", "FGEM": "agencias sin MBS",
              "FGM": "MBS de agencia", "OM": "otros MBS", "CS": "corporativos"}
    try:
        hace20 = (corte - dt.timedelta(weeks=20)).isoformat()
        n, ultima, totales, tes = 0, None, {}, {}
        for lado, nombre in (("TD", "entregar"), ("TR", "recibir")):
            for cl, desc in clases.items():
                kid = f"PDF{lado}-{cl}"
                js = json.loads(get(f"{NYFED}/pd/get/{kid}.json", intentos=2))
                for o in js.get("pd", {}).get("timeseries", []):
                    f = o.get("asofdate")
                    if not f or f < hace20 or f > corte.isoformat():
                        continue
                    v = a_num(o.get("value"))
                    if v is not None:
                        totales.setdefault((lado, f), []).append(v)
                    if cl in ("USTET", "UST") and v is not None:
                        tes.setdefault((lado, f), []).append(v)
                        ultima = max(ultima or "", f)
        for (lado, f), vals in sorted(tes.items()):
            nombre = "ENTREGAR" if lado == "TD" else "RECIBIR"
            if len(vals) == 2:
                filas.append(fila(f"FAILS_{nombre}_TREASURIES", f, round(sum(vals), 1), "mm USD",
                                  "NY Fed primary dealer API (Treasuries sin TIPS + TIPS)", corte,
                                  "equivale a OFR NYPD-PD_AFt%s_T-A" % ("D" if lado == "TD" else "R")))
                n += 1
        for (lado, f), vals in sorted(totales.items()):
            nombre = "ENTREGAR" if lado == "TD" else "RECIBIR"
            if len(vals) == len(clases):
                filas.append(fila(f"FAILS_{nombre}_TOTAL", f, round(sum(vals), 1), "mm USD",
                                  "NY Fed primary dealer API (suma de 6 clases)", corte,
                                  "equivale a OFR NYPD-PD_AFt%s_TOT-A" % ("D" if lado == "TD" else "R")))
                n += 1
        # La misma serie en la OFR (fuente que cita el método); valores en dólares → mm USD
        ofr_ok = 0
        for mn, nombre in (("NYPD-PD_AFtD_T-A", "OFR_FAILS_ENTREGAR_TREASURIES"),
                           ("NYPD-PD_AFtR_T-A", "OFR_FAILS_RECIBIR_TREASURIES"),
                           ("NYPD-PD_AFtD_TOT-A", "OFR_FAILS_ENTREGAR_TOTAL"),
                           ("NYPD-PD_AFtR_TOT-A", "OFR_FAILS_RECIBIR_TOTAL")):
            try:
                url = f"https://data.financialresearch.gov/v1/series/timeseries?mnemonic={mn}&start_date={hace20}"
                for f, v in json.loads(get(url, intentos=2)):
                    if f <= corte.isoformat():
                        v = a_num(v)
                        filas.append(fila(nombre, f, None if v is None else round(v / 1e6, 1), "mm USD",
                                          "OFR (FR 2004)", corte, mn))
                ofr_ok += 1
            except Exception:  # noqa: BLE001
                pass
        man["fails"] = {"ok": n > 0, "parte": "P3-A", "filas": n, "ultima": ultima, "ofr_series_ok": ofr_ok,
                        "nota": "semanal (miércoles), se publica el jueves de la semana siguiente",
                        **({} if n else {"error": "sin observaciones en 20 semanas"})}
    except Exception as e:  # noqa: BLE001
        man["fails"] = {"ok": False, "parte": "P3-A", "error": str(e)}


def f_calendarios(corte, man, carpeta):
    """Páginas oficiales guardadas como texto, para no depender de WebFetch."""
    paginas = {
        "fomc_calendario": ("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm", "P1-A/P3-C/P3-D"),
        "qra_pagina": ("https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding", "P2-E"),
        "bea_calendario": ("https://www.bea.gov/news/schedule", "P3-D"),
        "sifma_festivos": ("https://www.sifma.org/resources/general/holiday-schedule/", "P1-C/P2-E/P3-D"),
        "fed_comunicados": ("https://www.federalreserve.gov/newsevents/pressreleases.htm", "P1-C"),
    }
    for clave, (url, parte) in paginas.items():
        try:
            texto = html_a_texto(get(url, intentos=2))
            with open(os.path.join(carpeta, f"{clave}.txt"), "w") as fh:
                fh.write(f"Fuente: {url}\nDescargado: {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC\n\n{texto}")
            man[clave] = {"ok": len(texto) > 500, "parte": parte, "caracteres": len(texto), "url": url,
                          **({} if len(texto) > 500 else {"error": "página casi vacía (¿se carga con JavaScript?)"})}
        except Exception as e:  # noqa: BLE001
            man[clave] = {"ok": False, "parte": parte, "error": str(e), "url": url}

    # Calendario tentativo de subastas (PDF) → texto con pdftotext
    url = "https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.pdf"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            pdf = r.read()
        ruta = os.path.join(carpeta, "calendario_tentativo.pdf")
        with open(ruta, "wb") as fh:
            fh.write(pdf)
        import subprocess
        subprocess.run(["pdftotext", "-layout", ruta, ruta[:-4] + ".txt"], check=True, timeout=60)
        os.remove(ruta)
        man["calendario_tentativo"] = {"ok": True, "parte": "P2-B/P2-E", "bytes": len(pdf), "url": url}
    except Exception as e:  # noqa: BLE001
        man["calendario_tentativo"] = {"ok": False, "parte": "P2-B/P2-E", "error": str(e), "url": url}



def f_audjpy(corte, desde, filas, man):
    url = f"https://api.frankfurter.app/{desde}..{corte}?from=AUD&to=JPY"
    try:
        js = json.loads(get(url))
        for fecha, r in sorted(js.get("rates", {}).items()):
            filas.append(fila("AUDJPY_BCE", fecha, r.get("JPY"), "JPY", "Frankfurter (BCE)", corte,
                              "fixing BCE ~14:15 CET, NO es el cierre de Nueva York"))
        man["audjpy"] = {"ok": True, "parte": "P3-F", "filas": len(js.get("rates", {})), "url": url}
    except Exception as e:  # noqa: BLE001
        man["audjpy"] = {"ok": False, "parte": "P3-F", "error": str(e), "url": url}


def parse_cboe(texto):
    """CSV histórico de índices de Cboe: DATE (MM/DD/AAAA) y CLOSE (o una columna con el nombre del índice)."""
    filas = list(csv.reader(io.StringIO(texto)))
    if not filas:
        return []
    cab = [c.strip().upper() for c in filas[0]]
    ic = cab.index("CLOSE") if "CLOSE" in cab else len(cab) - 1
    out = []
    for r in filas[1:]:
        try:
            m, d, a = r[0].strip().split("/")
            out.append((f"{a}-{int(m):02d}-{int(d):02d}", a_num(r[ic])))
        except (ValueError, IndexError):
            continue
    return out


CBOE = {  # nombre de serie en el paquete: (índice en Cboe, días de historia, nota)
    "VIX9D": ("VIX9D", 30, "VIX a 9 días al cierre (VIX9D/VIX, motor 7 v2.1)"),
    "VIX_CBOE": ("VIX", 400, "VIX al cierre de Cboe; respaldo de VIXCLS si FRED falla (motor 7)"),
    "VIX3M_CBOE": ("VIX3M", 30, "VIX a 3 meses de Cboe; respaldo de VXVCLS si FRED falla (motor 7)"),
}


def f_cboe(corte, filas, man):
    """Índices de volatilidad de Cboe (autorizado el 18-dic-2026). VIX y VIX3M van como respaldo de FRED."""
    for nombre, (indice, dias, nota) in CBOE.items():
        d0 = (corte - dt.timedelta(days=dias)).isoformat()
        err = None
        for url in (f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{indice}_History.csv",
                    f"https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{indice}_History.csv"):
            try:
                obs = [o for o in parse_cboe(get(url)) if d0 <= o[0] <= corte.isoformat()]
                if not obs:
                    raise RuntimeError("CSV de Cboe sin filas en la ventana")
                for fecha, v in obs:
                    filas.append(fila(nombre, fecha, v, "índice", "Cboe", corte, nota,
                                      estado=None if v is not None else "PENDING"))
                man[nombre] = {"ok": True, "parte": "P3-motor7", "filas": len(obs),
                               "ultima": max((o[0] for o in obs if o[1] is not None), default=None), "url": url}
                break
            except Exception as e:  # noqa: BLE001
                err = f"{url}: {e}"
        else:
            man[nombre] = {"ok": False, "parte": "P3-motor7", "error": err}


def f_xeurbi(corte, man, carpeta):
    url = "https://www.cmegroup.com/reports/cme-xccy-basis-historical-data.csv"
    try:
        texto = get(url, intentos=1)
        if "<html" in texto[:500].lower():
            raise RuntimeError("CME devolvió HTML (bloqueo anti-bot)")
        with open(os.path.join(carpeta, "xeurbi_bruto.csv"), "w") as fh:
            fh.write(texto)
        man["xeurbi"] = {"ok": True, "parte": "P1-C", "bytes": len(texto), "url": url}
    except Exception as e:  # noqa: BLE001
        man["xeurbi"] = {"ok": False, "parte": "P1-C", "error": str(e), "url": url}


# ------------------------------------------------------------------ principal
def construir(corte, base="paquete"):
    desde = corte - dt.timedelta(days=84)  # 12 semanas
    carpeta = os.path.join(base, corte.isoformat())
    os.makedirs(carpeta, exist_ok=True)
    filas, man = [], {}
    f_fred(corte, desde, filas, man)
    f_dgs2_tesoro(corte, desde, filas, man)
    f_nyfed(corte, desde, filas, man, carpeta)
    f_fiscal(corte, desde, filas, man, carpeta)
    f_treasurydirect(corte, man, carpeta)
    f_fails(corte, filas, man, carpeta)
    f_calendarios(corte, man, carpeta)
    f_audjpy(corte, desde, filas, man)
    f_cboe(corte, filas, man)
    f_xeurbi(corte, man, carpeta)

    try:  # P-055: si falla, el paquete sale como antes (lun–vie, sin quitar filas)
        cerrados = calendario_bonos(filas)
        filas, quitadas = aplicar_calendario_bonos(filas, corte, man, cerrados)
        print("calendario de bonos: cerrados en la ventana",
              sorted(d.isoformat() for d in cerrados if desde <= d <= corte), "· filas quitadas", quitadas)
        if corte > SIFMA_HASTA:
            print(f"AVISO: SIFMA_CIERRES solo llega a {SIFMA_HASTA}; amplíala en datos.py")
    except Exception as e:  # noqa: BLE001
        print(f"AVISO calendario de bonos no aplicado: {e}")

    filas.sort(key=lambda f: (f["serie"], f["fecha"]))
    ruta = os.path.join(carpeta, "series.csv")
    with open(ruta, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CAB)
        w.writeheader()
        w.writerows(filas)

    huellas = {}
    for nombre in sorted(os.listdir(carpeta)):
        if nombre == "manifiesto.json":
            continue
        with open(os.path.join(carpeta, nombre), "rb") as fh:
            huellas[nombre] = hashlib.sha256(fh.read()).hexdigest()
    ok = sum(1 for v in man.values() if v.get("ok"))
    manifiesto = {
        "corte": corte.isoformat(), "desde": desde.isoformat(),
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "fuentes_ok": ok, "fuentes_total": len(man), "fuentes": man, "archivos": huellas,
        "aviso": "Lo que no esté aquí con ok=true se busca con WebFetch como siempre.",
    }
    with open(os.path.join(carpeta, "manifiesto.json"), "w") as fh:
        json.dump(manifiesto, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(base, "ultimo.json"), "w") as fh:
        json.dump({"corte": corte.isoformat(), "carpeta": carpeta,
                   "fuentes_ok": ok, "fuentes_total": len(man)}, fh, indent=1)
    print(f"paquete {carpeta}: {ok}/{len(man)} fuentes OK, {len(filas)} filas")
    for k, v in man.items():
        if not v.get("ok"):
            print(f"  FALLO {k}: {v.get('error')}")
    return manifiesto


def selftest():
    assert ultimo_viernes(dt.date(2026, 11, 18)) == dt.date(2026, 11, 13)
    assert ultimo_viernes(dt.date(2026, 11, 13)) == dt.date(2026, 11, 13)
    assert dias_habiles(dt.date(2026, 11, 12), dt.date(2026, 11, 13)) == 1
    assert dias_habiles(dt.date(2026, 11, 6), dt.date(2026, 11, 13)) == 5
    c = dt.date(2026, 12, 18)
    assert "atrasada" in subasta_atrasada("subastas", "2026-10-22", c)
    assert subasta_atrasada("subastas", "2026-12-17", c) is None
    assert "atrasada" in subasta_atrasada("subastas_proximas", "2026-10-29", c)
    assert subasta_atrasada("subastas_proximas", "2026-12-29", c) is None
    assert subasta_atrasada("buybacks", "2026-01-01", c) is None
    assert "sin fecha" in subasta_atrasada("subastas", None, c)
    assert parse_cboe("DATE,OPEN,HIGH,LOW,CLOSE\n12/17/2026,15.1,16.2,14.9,15.8\nmal,1,1,1,1\n") == [("2026-12-17", 15.8)]
    assert parse_fred("observation_date,DGS2\n2026-11-12,3.51\n2026-11-13,.\n", "DGS2") == \
        [("2026-11-12", 3.51), ("2026-11-13", None)]
    t = parse_nyfed_tipos({"refRates": [{"type": "SOFR", "effectiveDate": "2026-11-12",
                                         "percentRate": 3.9, "volumeInBillions": 2900}]})
    assert t[0]["tipo"] == "SOFR" and t[0]["tipo_pct"] == 3.9
    rp = parse_nyfed_rp({"repo": {"operations": [
        {"operationDate": "2026-11-12", "operationType": "Repo", "totalAmtSubmitted": 5e9, "totalAmtAccepted": 4e9},
        {"operationDate": "2026-11-12", "operationType": "Repo", "totalAmtSubmitted": 1e9, "totalAmtAccepted": 1e9},
        {"operationDate": "2026-11-12", "operationType": "Reverse Repo", "totalAmtSubmitted": 3e9, "totalAmtAccepted": 3e9}]}})
    srf = [d for d in rp if d["tipo"] == "Repo"][0]
    assert srf["accepted"] == 5e9 and srf["n"] == 2
    t = html_a_texto("<html><script>x()</script><h1>FOMC</h1><p>November 3-4</p><style>a{}</style></html>")
    assert "FOMC" in t and "November 3-4" in t and "x()" not in t
    f = fila("X", "2026-11-12", 1.0, "%", "t", dt.date(2026, 11, 13))
    assert f["retraso_dias"] == 1 and f["estado"] == "CONFIRMED"
    # P-055: calendario de bonos (Thanksgiving 26-nov y Veterans 11-nov de 2026)
    c = dt.date(2026, 11, 27)
    assert dias_habiles(dt.date(2026, 11, 25), c, SIFMA_CIERRES) == 1
    fs = [fila(s, d, v, "%", "t", c) for s, d, v in [
        ("DGS2", "2026-11-24", 4.63), ("DGS2", "2026-11-25", 4.61), ("DGS2", "2026-11-11", None),
        ("BAMLH0A0HYM2", "2026-11-25", 3.77), ("BAMLH0A0HYM2", "2026-11-26", 3.77),
        ("BAMLH0A0HYM2", "2026-11-11", 3.3), ("IORB", "2026-11-26", 3.9),
        ("WRESBAL", "2026-11-11", 2960603.0), ("NASDAQ100", "2026-11-11", 28374.25),
        ("AUDJPY_BCE", "2026-11-26", 105.68), ("SP500", "2026-11-25", 7000.0)]]
    cerr = calendario_bonos(fs)
    assert dt.date(2026, 11, 26) in cerr and dt.date(2026, 11, 11) in cerr
    assert dt.date(2026, 4, 3) not in cerr  # Viernes Santo 2026: cierre parcial
    m = {"BAMLH0A0HYM2": {"ok": True, "filas": 3, "ultima": "2026-11-26"}}
    out, q = aplicar_calendario_bonos(fs, c, m, cerr)
    claves = {(f["serie"], f["fecha"]) for f in out}
    assert ("BAMLH0A0HYM2", "2026-11-26") not in claves and ("IORB", "2026-11-26") not in claves
    assert ("BAMLH0A0HYM2", "2026-11-11") not in claves and ("DGS2", "2026-11-11") not in claves
    assert ("WRESBAL", "2026-11-11") in claves and ("NASDAQ100", "2026-11-11") in claves
    assert ("AUDJPY_BCE", "2026-11-26") in claves
    assert m["BAMLH0A0HYM2"] == {"ok": True, "filas": 1, "ultima": "2026-11-25"}, m
    r = {(f["serie"], f["fecha"]): f["retraso_dias"] for f in out}
    assert r[("BAMLH0A0HYM2", "2026-11-25")] == 1 and r[("SP500", "2026-11-25")] == 2
    # guarda: si el 2Y tiene dato en un día de la lista, ese día estuvo abierto
    assert dt.date(2026, 11, 26) not in calendario_bonos(fs + [fila("DGS2", "2026-11-26", 4.6, "%", "t", c)])
    # 2 años del viernes con la curva del Tesoro (25-dic-2026)
    cv = parse_curva_tesoro('Date,"1 Mo","2 Yr"\n12/18/2026,4.31,4.81\n12/17/2026,4.31,4.80\n12/21/2026,4.31,4.86\nmal,1,1\n')
    assert cv == [("2026-12-17", 4.80), ("2026-12-18", 4.81), ("2026-12-21", 4.86)]
    c18, d0 = dt.date(2026, 12, 18), dt.date(2026, 9, 25)
    fs = [fila("DGS2", "2026-12-17", 4.81, "%", "FRED", c18), fila("DGS2", "2026-12-18", None, "%", "FRED", c18, estado="PENDING")]
    assert completar_dgs2(fs, cv, c18, d0) == ["2026-12-18"] and [(f["fecha"], f["valor"]) for f in fs] == [("2026-12-17", 4.81), ("2026-12-18", 4.81)]
    assert completar_dgs2(fs, cv, c18, d0) == []           # con el viernes ya puesto no añade nada, ni nada posterior al corte
    try:
        completar_dgs2([fila("DGS2", "2026-12-17", 4.60, "%", "FRED", c18)], cv, c18, d0)
        raise SystemExit("debía rechazar una curva que no coincide con FRED")
    except RuntimeError:
        pass
    print("selftest OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--corte")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        sys.exit(0)
    corte = dt.date.fromisoformat(a.corte) if a.corte else ultimo_viernes()
    m = construir(corte)
    sys.exit(0 if m["fuentes_ok"] > 0 else 1)
