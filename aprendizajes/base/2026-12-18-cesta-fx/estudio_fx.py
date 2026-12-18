#!/usr/bin/env python3
"""Cesta 50 % forex / 50 % resto e histórico largo (2007–2026), revisión del método del 18-dic-2026.

Petición del usuario: el risk-on/off le sirve para operar forex (ir contra el USD, GBP frente a EUR…) y renta variable,
así que el forex debe pesar la mitad de la definición del día.

Definición del día (propuesta, para validar con el usuario):
  - z de cada activo = cambio del día / σ de las 60 sesiones anteriores (solo pasado), con el signo del riesgo, recortado a ±3.
  - Bloque FOREX (50 %): media de los pares de riesgo. El signo de cada par (qué movimiento es risk-on) se fija con los datos:
    signo de su correlación con el Nasdaq en 2007–2015 (periodo de calibración, distinto del de prueba).
  - Resto (50 %): renta variable (Nasdaq Composite y, desde 2016, S&P 500), crédito (Moody's Baa − Treasury 10Y, BAA10Y,
    porque el HY de FRED solo cubre 3 años) y refugio (VIX), a partes iguales.
  - nota = 0,5·forex + 0,5·media(resto). Día fuerte si |nota| ≥ 0,75 y el forex y al menos 2 de los 3 canales del resto
    apuntan igual (|canal| ≥ 0,25). Lateral alcista/bajista si |nota| ≥ 0,25; plano en el resto.
  - Además, por día: el lado del USD (índice amplio), de EUR/USD, GBP/USD y EUR/GBP, para ver qué hicieron los pares del usuario.
Datos: FRED, bot identificado.
Uso: python3 estudio_fx.py --bajar ; python3 estudio_fx.py
"""
import csv, json, os, sys, time, math, urllib.request, statistics as st
from collections import Counter, defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__))
UA = "GuiverResearch-datos/1.0 (+github actions; estudio cesta forex 50/50)"
SERIES = {"DEXUSAL": "USD por AUD", "DEXUSNZ": "USD por NZD", "DEXJPUS": "JPY por USD", "DEXSZUS": "CHF por USD",
          "DEXUSEU": "USD por EUR", "DEXUSUK": "USD por GBP", "DEXCAUS": "CAD por USD", "DTWEXBGS": "dólar amplio Fed",
          "NASDAQCOM": "Nasdaq Composite", "SP500": "S&P 500", "BAA10Y": "Baa − 10Y (%)", "VIXCLS": "VIX",
          "BAMLH0A0HYM2": "HY OAS (solo contraste)"}
DESDE = "2006-01-01"

def bajar():
    os.makedirs(os.path.join(AQUI, "datos"), exist_ok=True)
    for s in SERIES:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd={DESDE}&coed=2026-12-17"
        for i in range(3):
            try:
                txt = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read().decode()
                open(os.path.join(AQUI, "datos", f"{s}.csv"), "w").write(txt); print("ok", s, txt.count("\n")); break
            except Exception as e:
                print("reintento", s, e); time.sleep(5 * (i + 1))

def leer(s):
    p = os.path.join(AQUI, "datos", f"{s}.csv"); out = {}
    if not os.path.exists(p): return out
    for r in list(csv.reader(open(p)))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def construir():
    d = {s: leer(s) for s in SERIES}
    # cruces de forex (USD por unidad salvo donde se indica)
    jpy = d["DEXJPUS"]; chf = d["DEXSZUS"]; cad = d["DEXCAUS"]
    def cruce(fn, *ss):
        out = {}
        for f in set.intersection(*[set(x) for x in ss]):
            try: out[f] = fn(*[x[f] for x in ss])
            except ZeroDivisionError: pass
        return out
    fx = {"AUDJPY": cruce(lambda a, j: a * j, d["DEXUSAL"], jpy), "NZDJPY": cruce(lambda n, j: n * j, d["DEXUSNZ"], jpy),
          "EURJPY": cruce(lambda e, j: e * j, d["DEXUSEU"], jpy), "CADJPY": cruce(lambda c, j: j / c, cad, jpy),
          "EURCHF": cruce(lambda e, c: e * c, d["DEXUSEU"], chf), "USDJPY": jpy, "AUDUSD": d["DEXUSAL"],
          "USD_amplio": d["DTWEXBGS"]}
    pares_usuario = {"EURUSD": d["DEXUSEU"], "GBPUSD": d["DEXUSUK"], "EURGBP": cruce(lambda e, g: e / g, d["DEXUSEU"], d["DEXUSUK"]),
                     "USD_amplio": d["DTWEXBGS"], "USDJPY": jpy, "USDCHF": chf}
    rv = d["NASDAQCOM"]
    dias = sorted(set(rv) & set(d["VIXCLS"]) & set(d["DEXUSEU"]))
    return d, fx, pares_usuario, dias

def ret(serie, f0, f1, pct=True):
    a, b = serie.get(f0), serie.get(f1)
    if a is None or b is None: return None
    return (b / a - 1) * 100 if pct else (b - a) * 100

def calibrar_signos(fx, rv, dias, hasta="2015-12-31"):
    """Signo de riesgo de cada par: correlación de su cambio diario con el del Nasdaq en el periodo de calibración."""
    out = {}
    for k, s in fx.items():
        xs, ys = [], []
        for i in range(1, len(dias)):
            if dias[i] > hasta: break
            a, b = ret(s, dias[i - 1], dias[i]), ret(rv, dias[i - 1], dias[i])
            if a is not None and b is not None: xs.append(a); ys.append(b)
        if len(xs) > 200:
            mx, my = st.mean(xs), st.mean(ys)
            c = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
            out[k] = {"corr": round(c, 3), "signo": 1 if c > 0 else -1, "n": len(xs)}
    return out

def clasificar():
    d, fx, pu, dias = construir()
    signos = calibrar_signos(fx, d["NASDAQCOM"], dias)
    pares_riesgo = [k for k, v in signos.items() if abs(v["corr"]) >= 0.2]   # solo los pares que de verdad se mueven con el riesgo
    hist = defaultdict(list)
    filas = []
    def z(nombre, x, signo):
        h = hist[nombre]
        if x is None: return None
        out = None
        if len(h) >= 20:
            sd = st.pstdev(h[-60:]) or None
            if sd: out = max(-3.0, min(3.0, signo * x / sd))
        h.append(x)
        return out
    for i in range(1, len(dias)):
        f0, f1 = dias[i - 1], dias[i]
        zfx = [z(k, ret(fx[k], f0, f1), signos[k]["signo"]) for k in pares_riesgo]
        zfx = [v for v in zfx if v is not None]
        rv_z = [v for v in (z("NASDAQCOM", ret(d["NASDAQCOM"], f0, f1), 1), z("SP500", ret(d["SP500"], f0, f1), 1)) if v is not None]
        cr = z("BAA10Y", ret(d["BAA10Y"], f0, f1, pct=False), -1)
        rf = z("VIXCLS", ret(d["VIXCLS"], f0, f1), -1)
        canales = {"renta_variable": sum(rv_z) / len(rv_z) if rv_z else None, "credito": cr, "refugio": rf}
        fxb = sum(zfx) / len(zfx) if len(zfx) >= 3 else None
        resto = [v for v in canales.values() if v is not None]
        if fxb is None or len(resto) < 3:
            continue
        nota = 0.5 * fxb + 0.5 * sum(resto) / len(resto)
        ac_on = (fxb >= 0.25) + sum(v >= 0.25 for v in resto); ac_off = (fxb <= -0.25) + sum(v <= -0.25 for v in resto)
        if nota >= 0.75 and fxb >= 0.25 and sum(v >= 0.25 for v in resto) >= 2: res, tramo = "on", ""
        elif nota <= -0.75 and fxb <= -0.25 and sum(v <= -0.25 for v in resto) >= 2: res, tramo = "off", ""
        else:
            res = "neu"; tramo = "lateral alcista" if nota >= 0.25 else "lateral bajista" if nota <= -0.25 else "lateral"
        fila = {"fecha": f1, "previo": f0, "resultado": res, "tramo": tramo, "nota": round(nota, 3), "forex": round(fxb, 3),
                **{k: (None if v is None else round(v, 3)) for k, v in canales.items()},
                "nasdaq_pct": ret(d["NASDAQCOM"], f0, f1)}
        for k, s in pu.items():
            r = ret(s, f0, f1)
            fila[f"{k}_pct"] = None if r is None else round(r, 4)
        filas.append(fila)
    return filas, signos, pares_riesgo

def resumen(filas, signos, pares_riesgo):
    def rec(fs):
        c = Counter(r["resultado"] for r in fs); t = Counter(r["tramo"] for r in fs if r["resultado"] == "neu"); n = len(fs) or 1
        return {"n": len(fs), "on": round(100 * c["on"] / n, 1), "neu": round(100 * c["neu"] / n, 1), "off": round(100 * c["off"] / n, 1),
                "lat_alcista": t["lateral alcista"], "lat_bajista": t["lateral bajista"], "plano": t["lateral"]}
    por_ano = {a: rec([r for r in filas if r["fecha"][:4] == a]) for a in sorted({r["fecha"][:4] for r in filas})}
    # qué hicieron los pares del usuario en días on y off: % de días en que el par subió
    pares = {}
    for k in ("EURUSD", "GBPUSD", "EURGBP", "USD_amplio", "USDJPY", "USDCHF"):
        pares[k] = {}
        for o in ("on", "off", "neu"):
            v = [r[f"{k}_pct"] for r in filas if r["resultado"] == o and r.get(f"{k}_pct") is not None]
            if v: pares[k][o] = {"n": len(v), "sube_%": round(100 * sum(x > 0 for x in v) / len(v), 1), "media_%": round(st.mean(v), 3)}
    # concordancia con la cesta de 4 canales del estudio anterior
    previa = {}
    p = os.path.join(AQUI, "..", "2026-12-18-base-historica", "dias.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)): previa[r["fecha"]] = r["resultado"]
    comun = [(r["resultado"], previa[r["fecha"]]) for r in filas if r["fecha"] in previa and previa[r["fecha"]] != "nc"]
    conc = {"dias": len(comun), "iguales": sum(a == b for a, b in comun), "matriz": dict(Counter(f"{b}→{a}" for a, b in comun))}
    return {"periodo": [filas[0]["fecha"], filas[-1]["fecha"]], "total": rec(filas), "por_ano": por_ano,
            "signos_forex": signos, "pares_en_el_bloque": pares_riesgo, "pares_usuario_por_dia": pares, "concordancia_cesta_anterior": conc}

def main():
    filas, signos, pr = clasificar()
    with open(os.path.join(AQUI, "dias_fx.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
    res = resumen(filas, signos, pr)
    json.dump(res, open(os.path.join(AQUI, "resultados_fx.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# Cesta 50 % forex / 50 % resto, 2007–2026", "", f'Periodo {res["periodo"][0]} → {res["periodo"][1]}.', "",
         "## Signo de riesgo de cada par (correlación con el Nasdaq, 2007–2015)", "", "| Par | correlación | risk-on = | ¿en el bloque? |", "|---|---|---|---|"]
    for k, v in res["signos_forex"].items():
        L.append(f'| {k} | {v["corr"]} | {"sube" if v["signo"] > 0 else "baja"} | {"sí" if k in pr else "no (|corr| < 0,2)"} |')
    L += ["", "## Reparto de días", "", "| Año | n | on % | neu % | off % | lat. alc. | lat. baj. | plano |", "|---|---|---|---|---|---|---|---|"]
    t = res["total"]; L.append(f'| **Total** | {t["n"]} | {t["on"]} | {t["neu"]} | {t["off"]} | {t["lat_alcista"]} | {t["lat_bajista"]} | {t["plano"]} |')
    for a, v in res["por_ano"].items(): L.append(f'| {a} | {v["n"]} | {v["on"]} | {v["neu"]} | {v["off"]} | {v["lat_alcista"]} | {v["lat_bajista"]} | {v["plano"]} |')
    L += ["", "## Tus pares en días on, neutrales y off (% de días que el par subió · cambio medio %)", "", "| Par | on | neutral | off |", "|---|---|---|---|"]
    for k, v in res["pares_usuario_por_dia"].items():
        L.append(f"| {k} | " + " | ".join(f'{v[o]["sube_%"]} % · {v[o]["media_%"]}' if o in v else "—" for o in ("on", "neu", "off")) + " |")
    c = res["concordancia_cesta_anterior"]
    L += ["", f'Concordancia con la cesta anterior (4 canales, 2023–2026): {c["iguales"]}/{c["dias"]} días iguales. Cambios: {c["matriz"]}']
    open(os.path.join(AQUI, "resultados_fx.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: main()
