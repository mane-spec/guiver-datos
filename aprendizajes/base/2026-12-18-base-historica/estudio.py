#!/usr/bin/env python3
"""Base histórica de días risk-on / neutral / risk-off (revisión del método, 18-dic-2026).

Objetivo: tener muchos más días clasificados con la MISMA cesta del motor (clasificar_cesta de
sistema/motor/motor.py), para fijar la base fuera de muestra y probar factores, en vez de usar
solo los 27 días evaluados del sistema.

Datos: FRED (fredgraph.csv), bot identificado. Limitaciones conocidas:
- ICE BofA (HY/CCC) en FRED solo trae unos 3 años: ese es el tramo útil.
- Sin MOVE (no está en FRED): el canal tipos/colateral queda vacío; se clasifica con 4 canales.
- Sin Russell 2000 ni RSP: Nasdaq US Small Cap (NASDAQNQUSS) y S&P 500 como sustitutos.
- DXY → índice amplio del dólar de la Fed (DTWEXBGS). AUD/JPY = DEXUSAL × DEXJPUS (fixing de mediodía NY).
- Sin oro/cobre.
Uso (desde esta carpeta):
  python3 estudio.py --bajar   # descarga a datos/
  python3 estudio.py           # clasifica y escribe dias.csv, resultados.json, resultados.md
"""
import csv, json, os, sys, time, statistics as st, urllib.request, importlib.util
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
spec = importlib.util.spec_from_file_location("motor", os.path.join(RAIZ, "sistema", "motor", "motor.py"))
motor = importlib.util.module_from_spec(spec); spec.loader.exec_module(motor)

SERIES = {
    "NASDAQ100": "Nasdaq 100", "SP500": "S&P 500 (sustituto de RSP)",
    "NASDAQNQUSS": "Nasdaq US Small Cap (sustituto del Russell 2000)",
    "BAMLH0A0HYM2": "HY OAS (%)", "BAMLH0A3HYC": "CCC OAS (%)",
    "VIXCLS": "VIX", "DTWEXBGS": "Dólar amplio Fed (sustituto del DXY)",
    "DEXJPUS": "USD/JPY", "DEXUSAL": "AUD/USD",
    # para probar factores
    "SOFR": "SOFR (%)", "IORB": "IORB (%)", "RRPONTSYD": "ON RRP (bn)", "WTREGEN": "TGA semanal (mn)", "DGS2": "Treasury 2Y (%)",
}
DESDE, HASTA = "2016-01-01", "2026-12-17"
UA = "GuiverResearch-datos/1.0 (+github actions; estudio base historica)"

def bajar():
    os.makedirs(os.path.join(AQUI, "datos"), exist_ok=True)
    for s in SERIES:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd={DESDE}&coed={HASTA}"
        for i in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                txt = urllib.request.urlopen(req, timeout=60).read().decode()
                open(os.path.join(AQUI, "datos", f"{s}.csv"), "w").write(txt); print("ok", s, txt.count("\n")); break
            except Exception as e:
                print("reintento", s, e); time.sleep(5 * (i + 1))

def leer(s):
    p = os.path.join(AQUI, "datos", f"{s}.csv")
    out = {}
    if not os.path.exists(p): return out
    for r in list(csv.reader(open(p)))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def pct(a, b): return None if a is None or b is None or a == 0 else (b / a - 1) * 100

def clasificar_todo():
    d = {s: leer(s) for s in SERIES}
    aud = {f: d["DEXUSAL"][f] * d["DEXJPUS"][f] for f in d["DEXUSAL"] if f in d["DEXJPUS"]}
    hy_dias = sorted(set(d["BAMLH0A0HYM2"]) & set(d["SP500"]))
    filas, hist_hy, hist_ccc = [], [], []
    prev = None
    for f in hy_dias:
        if prev is None: prev = f; continue
        def ch(s, k=None):
            src = aud if s == "AUDJPY" else d[s]
            return pct(src.get(prev), src.get(f))
        spx, ndx = ch("SP500"), ch("NASDAQ100")
        if spx == 0 and (ndx in (0, None)):  # festivo arrastrado
            continue
        hy = (d["BAMLH0A0HYM2"][f] - d["BAMLH0A0HYM2"][prev]) * 100
        ccc = None
        if f in d["BAMLH0A3HYC"] and prev in d["BAMLH0A3HYC"]:
            ccc = (d["BAMLH0A3HYC"][f] - d["BAMLH0A3HYC"][prev]) * 100
        sig = {}
        if len(hist_hy) >= 10: sig["hy_pb"] = round(st.stdev(hist_hy[-20:]), 3)
        if len(hist_ccc) >= 10: sig["ccc_pb"] = round(st.stdev(hist_ccc[-20:]), 3)
        x = {"spx_pct": spx, "ndx_pct": ndx, "rut_pct": ch("NASDAQNQUSS"), "hy_pb": hy, "ccc_pb": ccc,
             "move_pct": None, "dxy_pct": ch("DTWEXBGS"), "audjpy_pct": ch("AUDJPY"), "usdjpy_pct": ch("DEXJPUS"),
             "vix_pct": ch("VIXCLS"), "oro_cobre_pct": None}
        c = motor.clasificar_cesta(x, sig)
        hist_hy.append(hy)
        if ccc is not None: hist_ccc.append(ccc)
        filas.append({"fecha": f, "previo": prev, "resultado": c["resultado"], "tramo": c.get("tramo") or "",
                      "nota": c.get("nota"), "canales": len(c.get("canales", {})),
                      **{k: (None if v is None else round(v, 3)) for k, v in x.items()}})
        prev = f
    return filas, d

def lado(r):
    if r["resultado"] == "on" or r["tramo"] == "lateral alcista": return "sube"
    if r["resultado"] == "off" or r["tramo"] == "lateral bajista": return "baja"
    return "plano"

def recuento(fs):
    c = Counter(r["resultado"] for r in fs if r["resultado"] != "nc")
    t = Counter(r["tramo"] for r in fs if r["resultado"] == "neu")
    n = sum(c.values()) or 1
    return {"n": sum(c.values()), "on": c["on"], "neu": c["neu"], "off": c["off"],
            "pct": [round(100 * c[k] / n, 1) for k in ("on", "neu", "off")],
            "lat_alcista": t["lateral alcista"], "lat_bajista": t["lateral bajista"], "plano": t["lateral"],
            "nc": sum(1 for r in fs if r["resultado"] == "nc")}

def ultimo_le(serie, f):
    ks = [k for k in serie if k <= f]
    return serie[max(ks)] if ks else None

def factores(filas, d):
    """Frecuencias condicionadas con datos conocidos la víspera (ex ante)."""
    out = {}
    def prueba(nombre, cond):
        sel = [r for r in filas if r["resultado"] != "nc" and cond(r)]
        if sel: out[nombre] = recuento(sel)
    sofr, iorb = d["SOFR"], d["IORB"]
    prueba("sofr_ge_iorb (víspera)", lambda r: (lambda s, i: s is not None and i is not None and s >= i)(ultimo_le(sofr, r["previo"]), ultimo_le(iorb, r["previo"])))
    prueba("sofr_lt_iorb (víspera)", lambda r: (lambda s, i: s is not None and i is not None and s < i)(ultimo_le(sofr, r["previo"]), ultimo_le(iorb, r["previo"])))
    hy = d["BAMLH0A0HYM2"]; dias_hy = sorted(hy)
    def hy5(f):
        ks = [k for k in dias_hy if k <= f]
        return None if len(ks) < 6 else (hy[ks[-1]] - hy[ks[-6]]) * 100
    prueba("hy_5d_ge_+15pb (víspera)", lambda r: (hy5(r["previo"]) or 0) >= 15)
    prueba("hy_5d_le_-10pb (víspera)", lambda r: (hy5(r["previo"]) or 0) <= -10)
    prueba("rebote: S&P víspera <= -2%", lambda r: any(p["fecha"] == r["previo"] and (p["spx_pct"] or 0) <= -2 for p in filas))
    prueba("tras día on", lambda r: any(p["fecha"] == r["previo"] and p["resultado"] == "on" for p in filas))
    prueba("tras día off", lambda r: any(p["fecha"] == r["previo"] and p["resultado"] == "off" for p in filas))
    prueba("primer día hábil del mes", lambda r: r["fecha"][:7] != r["previo"][:7])
    prueba("último día hábil del mes", lambda r: r is not None and _ultimo_mes(r, filas))
    vix = d["VIXCLS"]
    prueba("VIX víspera >= 25", lambda r: (ultimo_le(vix, r["previo"]) or 0) >= 25)
    prueba("VIX víspera < 15", lambda r: (ultimo_le(vix, r["previo"]) or 99) < 15)
    return out

def _ultimo_mes(r, filas):
    i = next((k for k, p in enumerate(filas) if p["fecha"] == r["fecha"]), None)
    return i is not None and i + 1 < len(filas) and filas[i + 1]["fecha"][:7] != r["fecha"][:7]

# Resultado oficial del sistema (historial.json + viernes cerrados el 18-dic) para medir la concordancia de esta cesta de 4 canales
OFICIAL = {"2026-11-02":"neu","2026-11-03":"neu","2026-11-04":"on","2026-11-05":"off","2026-11-09":"on","2026-11-10":"neu","2026-11-12":"neu",
 "2026-11-13":"neu","2026-11-16":"neu","2026-11-17":"neu","2026-11-18":"neu","2026-11-19":"neu","2026-11-20":"off","2026-11-23":"on",
 "2026-11-24":"neu","2026-11-25":"neu","2026-11-27":"on","2026-11-30":"neu","2026-12-01":"on","2026-12-02":"neu","2026-12-03":"neu",
 "2026-12-04":"neu","2026-12-07":"off","2026-12-08":"neu","2026-12-09":"neu","2026-12-10":"off","2026-12-11":"neu"}

def concordancia(filas):
    m = {r["fecha"]: r["resultado"] for r in filas}
    par = [(k, v, m.get(k)) for k, v in OFICIAL.items() if m.get(k) not in (None, "nc")]
    return {"dias": len(par), "iguales": sum(1 for _, a, b in par if a == b),
            "distintos": [{"fecha": k, "oficial": a, "historico": b} for k, a, b in par if a != b]}

def calcular():
    filas, d = clasificar_todo()
    with open(os.path.join(AQUI, "dias.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
    por_ano = defaultdict(list); por_trim = defaultdict(list); por_mes = defaultdict(list)
    for r in filas:
        por_ano[r["fecha"][:4]].append(r)
        por_trim[f'{r["fecha"][:4]}-T{(int(r["fecha"][5:7]) - 1) // 3 + 1}'].append(r)
        por_mes[r["fecha"][5:7]].append(r)
    res = {"periodo": [filas[0]["fecha"], filas[-1]["fecha"]], "total": recuento(filas),
           "por_ano": {k: recuento(v) for k, v in sorted(por_ano.items())},
           "por_trimestre": {k: recuento(v) for k, v in sorted(por_trim.items())},
           "por_mes_del_ano": {k: recuento(v) for k, v in sorted(por_mes.items())},
           "dias_semana": {k: recuento([r for r in filas if __import__("datetime").date.fromisoformat(r["fecha"]).weekday() == i])
                           for i, k in enumerate(["lun", "mar", "mie", "jue", "vie"])},
           "lados": dict(Counter(lado(r) for r in filas if r["resultado"] != "nc")),
           "factores": factores(filas, d),
           "concordancia_con_oficial": concordancia(filas),
           "limitaciones": "4 canales (sin MOVE ni oro/cobre); RSP→S&P 500; Russell→Nasdaq US Small Cap; DXY→DTWEXBGS; AUD/JPY y USD/JPY con fixing de mediodía NY."}
    json.dump(res, open(os.path.join(AQUI, "resultados.json"), "w"), indent=1, ensure_ascii=False)
    L = [f'# Base histórica risk-on / neutral / risk-off', '',
         f'Periodo {res["periodo"][0]} → {res["periodo"][1]}. {res["limitaciones"]}', '',
         '| Tramo | n | on % | neu % | off % | lat. alcista | lat. bajista | plano |', '|---|---|---|---|---|---|---|---|']
    def fila(k, v): return f'| {k} | {v["n"]} | {v["pct"][0]} | {v["pct"][1]} | {v["pct"][2]} | {v["lat_alcista"]} | {v["lat_bajista"]} | {v["plano"]} |'
    L.append(fila("**Total**", res["total"]))
    for k, v in res["por_ano"].items(): L.append(fila(k, v))
    L += ['', '## Por trimestre', '', '| Trimestre | n | on % | neu % | off % | lat. alc. | lat. baj. | plano |', '|---|---|---|---|---|---|---|---|']
    for k, v in res["por_trimestre"].items(): L.append(fila(k, v))
    L += ['', '## Por mes del año', '', '| Mes | n | on % | neu % | off % | lat. alc. | lat. baj. | plano |', '|---|---|---|---|---|---|---|---|']
    for k, v in res["por_mes_del_ano"].items(): L.append(fila(k, v))
    L += ['', '## Por día de la semana', '', '| Día | n | on % | neu % | off % | lat. alc. | lat. baj. | plano |', '|---|---|---|---|---|---|---|---|']
    for k, v in res["dias_semana"].items(): L.append(fila(k, v))
    cc = res["concordancia_con_oficial"]
    L += ['', f'Concordancia con la clasificación oficial (27 días de nov–dic 2026): {cc["iguales"]}/{cc["dias"]} iguales. Distintos: ' + (", ".join(f'{x["fecha"]} {x["oficial"]}→{x["historico"]}' for x in cc["distintos"]) or "ninguno")]
    L += ['', '## Factores (condición conocida la víspera)', '', '| Factor | n | on % | neu % | off % | lat. alc. | lat. baj. | plano |', '|---|---|---|---|---|---|---|---|']
    for k, v in res["factores"].items(): L.append(fila(k, v))
    open(os.path.join(AQUI, "resultados.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: calcular()
