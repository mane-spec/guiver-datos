#!/usr/bin/env python3
"""Paso 8a: prueba preregistrada (PREREGISTRO_lado.md) de dos hipótesis del lado en 2007–2015 con la etiqueta v2.1.
Uso: python3 lado_2007_2015.py --bajar (Actions: DGS2 de FRED) ; python3 lado_2007_2015.py"""
import csv, json, os, sys, random, time, urllib.request, bisect, datetime as dt
from collections import defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(AQUI, "..", "2026-12-18-etiqueta-v2", "dias_v21.csv")
CAL = os.path.join(AQUI, "..", "2026-12-18-datos-opciones-calendario", "calendario_eventos.json")
UA = "GuiverResearch-datos/1.0 (+github actions; estudio lado 2007-2015)"

def bajar():
    os.makedirs(os.path.join(AQUI, "datos"), exist_ok=True)
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2&cosd=2006-01-01&coed=2016-01-31"
    for i in range(3):
        try:
            t = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read().decode()
            open(os.path.join(AQUI, "datos", "DGS2.csv"), "w").write(t); print("ok DGS2", t.count("\n")); return
        except Exception as e: print("reintento", e); time.sleep(5 * (i + 1))

def main():
    dias = list(csv.DictReader(open(EV))); f = [r["fecha"] for r in dias]
    cpi = set(json.load(open(CAL))["cpi"])
    y2 = {}
    for r in list(csv.reader(open(os.path.join(AQUI, "datos", "DGS2.csv"))))[1:]:
        try: y2[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    f2 = sorted(y2)
    def d2y(fecha):  # 5 sesiones hasta la víspera (último dato < fecha)
        i = bisect.bisect_left(f2, fecha) - 1
        return (y2[f2[i]] - y2[f2[i - 5]]) * 100 if i >= 5 else None
    filas = []
    for i, r in enumerate(dias):
        if not ("2007-01-01" <= r["fecha"] <= "2015-12-31") or r["clase"] not in ("on", "off"): continue
        ini = i > 0 and f[i - 1][5:7] != r["fecha"][5:7]; fin = i + 1 < len(f) and f[i + 1][5:7] != r["fecha"][5:7]
        d = d2y(r["fecha"])
        filas.append({"fecha": r["fecha"], "on": r["clase"] == "on", "h1": r["fecha"] in cpi,
                      "h2": (ini or fin) and d is not None and d > 10})
    out = {"dias_fuertes": len(filas), "on_%": round(100 * sum(x["on"] for x in filas) / len(filas), 1)}
    for h, signo in (("h1", 1), ("h2", -1)):
        g = defaultdict(list)
        for x in filas: g[x["fecha"][:7]].append(x)
        def dif(rows):
            a = [x["on"] for x in rows if x[h]]; b = [x["on"] for x in rows if not x[h]]
            return (sum(a) / len(a) - sum(b) / len(b)) if a and b else None
        obs = dif(filas); ks = list(g); rnd = random.Random(9); res = []
        for _ in range(4000):
            rows = [x for k in (rnd.choice(ks) for _ in ks) for x in g[k]]; v = dif(rows)
            if v is not None: res.append(v)
        res.sort(); lo, hi = res[int(.025 * len(res))], res[int(.975 * len(res)) - 1]
        n = sum(x[h] for x in filas)
        out[h] = {"n_con_condicion": n, "on_%_con": round(100 * sum(x["on"] for x in filas if x[h]) / max(1, n), 1),
                  "on_%_resto": round(100 * sum(x["on"] for x in filas if not x[h]) / max(1, len(filas) - n), 1),
                  "dif_pts": round(100 * obs, 1) if obs is not None else None, "IC95": [round(100 * lo, 1), round(100 * hi, 1)],
                  "PASA": bool((signo > 0 and lo > 0) or (signo < 0 and hi < 0))}
    json.dump(out, open(os.path.join(AQUI, "lado_2007_2015_resultados.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: main()
