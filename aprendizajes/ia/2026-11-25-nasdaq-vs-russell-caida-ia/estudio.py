#!/usr/bin/env python3
"""Nasdaq 100 frente a pequeñas compañías en las caídas fuertes de semiconductores/IA.
Datos: FRED (fredgraph.csv), bot identificado. Russell 2000 no está en FRED: se usa el
Nasdaq US Small Cap (NASDAQNQUSS) como sustituto. Uso (desde esta carpeta):
  python3 estudio.py --bajar   # descarga a datos/
  python3 estudio.py           # calcula con datos/ y escribe resultados.json y resultados.md
"""
import csv, io, json, math, os, sys, time, urllib.request
SERIES = {"NASDAQ100": "Nasdaq 100", "NASDAQNQUSS": "Nasdaq US Small Cap (sustituto del Russell 2000)",
          "NASDAQNQUSB10102010": "Nasdaq US Semiconductores", "SP500": "S&P 500",
          "DGS2": "Treasury 2Y (%)", "BAMLH0A0HYM2": "HY OAS (%)"}
DESDE, HASTA = "2016-01-01", "2026-11-27"
UA = "GuiverResearch-datos/1.0 (+github actions; estudio IA)"

def bajar():
    os.makedirs("datos", exist_ok=True)
    for s in SERIES:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd={DESDE}&coed={HASTA}"
        for i in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                txt = urllib.request.urlopen(req, timeout=60).read().decode()
                open(f"datos/{s}.csv", "w").write(txt); print("ok", s, txt.count("\n")); break
            except Exception as e:
                print("reintento", s, e); time.sleep(5 * (i + 1))

def leer(s):
    out = {}
    for r in list(csv.reader(open(f"datos/{s}.csv")))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def media(x): return sum(x) / len(x) if x else float("nan")
def mediana(x):
    x = sorted(x); n = len(x)
    return float("nan") if not n else (x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2)
def tstat(x):
    n = len(x)
    if n < 3: return float("nan")
    m = media(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return m / (sd / math.sqrt(n)) if sd else float("nan")

def calcular():
    d = {s: leer(s) for s in SERIES}
    dias = sorted(set(d["NASDAQ100"]) & set(d["NASDAQNQUSS"]) & set(d["NASDAQNQUSB10102010"]))
    # los índices Nasdaq de FRED repiten el valor en festivos: fuera los días sin movimiento en los tres
    def ret(s, i, k=1): return (d[s][dias[i]] / d[s][dias[i - k]] - 1) * 100
    def prev(serie, fecha):
        ks = [k for k in d[serie] if k < fecha]
        return d[serie][max(ks)] if ks else None
    filas = []
    for i in range(1, len(dias)):
        f = dias[i]
        rs, rn, rq = ret("NASDAQNQUSB10102010", i), ret("NASDAQ100", i), ret("NASDAQNQUSS", i)
        if rs == 0 and rn == 0 and rq == 0: continue
        y0, y1 = prev("DGS2", f), d["DGS2"].get(f)
        h0, h1 = prev("BAMLH0A0HYM2", f), d["BAMLH0A0HYM2"].get(f)
        fila = {"fecha": f, "semis": rs, "ndx": rn, "small": rq,
                "d2y_pb": None if y0 is None or y1 is None else round((y1 - y0) * 100, 1),
                "dhy_pb": None if h0 is None or h1 is None else round((h1 - h0) * 100, 1)}
        if i + 5 < len(dias):
            fila["ndx_5d"] = ret("NASDAQ100", i + 5, 5); fila["small_5d"] = ret("NASDAQNQUSS", i + 5, 5)
        filas.append(fila)
    todos = filas
    ev = [r for r in filas if r["semis"] <= -3.0]          # caída fuerte de semis = susto de IA
    def resumen(g, nombre):
        dif = [r["ndx"] - r["small"] for r in g]
        dif5 = [r["ndx_5d"] - r["small_5d"] for r in g if "ndx_5d" in r]
        return {"grupo": nombre, "n": len(g),
                "ndx_media": round(media([r["ndx"] for r in g]), 2),
                "small_media": round(media([r["small"] for r in g]), 2),
                "ndx_menos_small_media": round(media(dif), 2), "mediana": round(mediana(dif), 2),
                "t": round(tstat(dif), 2), "pct_ndx_cae_mas": round(sum(1 for x in dif if x < 0) / len(dif) * 100) if dif else None,
                "5d_ndx_menos_small": round(media(dif5), 2) if dif5 else None}
    con_y = [r for r in ev if r["d2y_pb"] is not None]
    con_h = [r for r in ev if r["dhy_pb"] is not None]
    grupos = [
        resumen(todos, "todos los días (base)"),
        resumen(ev, "semis ≤ −3 % (susto de IA)"),
        resumen([r for r in con_y if r["d2y_pb"] <= -3], "… y el 2Y baja ≥ 3 pb"),
        resumen([r for r in con_y if r["d2y_pb"] > -3], "… y el 2Y no baja (> −3 pb)"),
        resumen([r for r in con_h if r["dhy_pb"] >= 10], "… y el HY amplía ≥ 10 pb (miedo al crédito)"),
        resumen([r for r in con_h if r["dhy_pb"] < 10], "… y el HY amplía < 10 pb (crédito aguanta)"),
        resumen([r for r in ev if r["d2y_pb"] is not None and r["dhy_pb"] is not None and r["d2y_pb"] <= -3 and r["dhy_pb"] < 10],
                "… 2Y baja ≥ 3 pb y crédito aguanta (el caso del amigo)"),
        resumen([r for r in ev if r["fecha"] >= "2023-01-01"], "… solo desde 2023 (era IA)"),
    ]
    json.dump({"desde": dias[0], "hasta": dias[-1], "n_dias": len(todos), "grupos": grupos,
               "episodios": ev}, open("resultados.json", "w"), indent=1, ensure_ascii=False)
    with open("resultados.md", "w") as fh:
        fh.write(f"# Resultados (FRED, {dias[0]} a {dias[-1]}; {len(todos)} sesiones)\n\n")
        fh.write("Diferencia = Nasdaq 100 − pequeñas (Nasdaq US Small Cap) el mismo día, en puntos %. Negativa = el Nasdaq cae más.\n\n")
        fh.write("| Grupo | n | Nasdaq 100 | Pequeñas | Dif. media | Mediana | t | % días Nasdaq cae más | Dif. 5 días después |\n|---|---|---|---|---|---|---|---|---|\n")
        for g in grupos:
            fh.write(f"| {g['grupo']} | {g['n']} | {g['ndx_media']} | {g['small_media']} | {g['ndx_menos_small_media']} | {g['mediana']} | {g['t']} | {g['pct_ndx_cae_mas']} | {g['5d_ndx_menos_small']} |\n")
        fh.write("\n## Episodios (semis ≤ −3 %)\n\n| Fecha | Semis | Nasdaq 100 | Pequeñas | Δ2Y pb | ΔHY pb |\n|---|---|---|---|---|---|\n")
        for r in ev:
            fh.write(f"| {r['fecha']} | {r['semis']:.2f} | {r['ndx']:.2f} | {r['small']:.2f} | {r['d2y_pb']} | {r['dhy_pb']} |\n")
    print(open("resultados.md").read())

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: calcular()
