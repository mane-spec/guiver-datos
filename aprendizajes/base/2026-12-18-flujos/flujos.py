#!/usr/bin/env python3
"""Prueba del PREREGISTRO_flujos.md. Datos locales (dias_v21.csv, calendario, cesta-fx/datos). Uso: python3 flujos.py"""
import csv, json, os, math, datetime as dt
from collections import defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, "..")
dias = {r["fecha"]: r["clase"] for r in csv.DictReader(open(os.path.join(B, "2026-12-18-etiqueta-v2", "dias_v21.csv")))}
fechas = sorted(dias)
fomc = set(json.load(open(os.path.join(B, "2026-12-18-datos-opciones-calendario", "calendario_eventos.json")))["fomc"])
def leer(s):
    out = {}
    for r in list(csv.reader(open(os.path.join(B, "2026-12-18-cesta-fx", "datos", f"{s}.csv"))))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out
nq = leer("NASDAQCOM")
y10 = {}
p = os.path.join(B, "2026-12-18-contexto", "datos", "DGS10.csv")
for r in list(csv.reader(open(p)))[1:]:
    try: y10[r[0]] = float(r[1])
    except (ValueError, IndexError): pass
def binom_p(k, n, q): return sum(math.comb(n, j) * q ** j * (1 - q) ** (n - j) for j in range(k, n + 1))
por_mes = defaultdict(list)
for f in fechas: por_mes[f[:7]].append(f)
senales = defaultdict(dict)   # senal -> fecha -> +1 alcista / -1 bajista
idx = {f: i for i, f in enumerate(fechas)}
for f in fomc:
    prev = [x for x in fechas if x < f]
    if prev and f in idx: senales["vispera_fomc"][prev[-1]] = 1
meses = sorted(por_mes)
for i, m in enumerate(meses):
    d = por_mes[m]
    if i + 1 < len(meses):
        for x in [d[-1]] + por_mes[meses[i + 1]][:3]: senales["cambio_mes"][x] = 1
    if len(d) >= 8 and i > 0:
        ini, ref = por_mes[meses[i - 1]][-1], d[-5]
        if ini in nq and ref in nq and ini in y10 and ref in y10:
            dif = (nq[ref] / nq[ini] - 1) * 100 - (-8 * (y10[ref] - y10[ini]))
            if abs(dif) > 2:
                for x in d[-3:]: senales["rebalanceo_fin_mes"][x] = -1 if dif > 0 else 1
    if m[5:] in ("03", "04", "06", "09", "12"):
        tras = [x for x in d if x >= m + "-15"][:2]
        for x in tras: senales["impuestos_empresas"][x] = -1
def tramo(a, b):
    v = [dias[f] for f in fechas if a <= f[:4] <= b and dias[f] != "plano"]
    return sum(c in ("on", "lateral alcista") for c in v) / len(v)
out = {}
for s, mapa in senales.items():
    res = {}
    for nombre, a, b in [("entreno_2007_2017", "2007", "2017"), ("prueba_2018_2026", "2018", "2026")]:
        base_alc = tramo(a, b)
        filas = [(v, dias[f]) for f, v in mapa.items() if a <= f[:4] <= b and f in dias and dias[f] != "plano"]
        n = len(filas); k = sum((v > 0) == (c in ("on", "lateral alcista")) for v, c in filas)
        base = sum((base_alc if v > 0 else 1 - base_alc) for v, _ in filas) / n if n else None
        res[nombre] = {"n": n, "acierto_%": round(100 * k / n, 1) if n else None, "base_%": round(100 * base, 1) if n else None,
                       "p": round(binom_p(k, n, base), 4) if n else None,
                       "fuertes_on": sum(c == "on" for v, c in filas), "fuertes_off": sum(c == "off" for v, c in filas)}
    e, t = res["entreno_2007_2017"], res["prueba_2018_2026"]
    res["PASA"] = bool(t["n"] and t["acierto_%"] >= t["base_%"] + 5 and t["p"] < 0.01 and e["acierto_%"] > e["base_%"])
    out[s] = res
out["VEREDICTO"] = [s for s in senales if out[s]["PASA"]] or "ninguna pasa"
json.dump(out, open(os.path.join(AQUI, "flujos_resultados.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
