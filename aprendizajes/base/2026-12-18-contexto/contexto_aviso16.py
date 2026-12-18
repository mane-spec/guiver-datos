#!/usr/bin/env python3
"""Prueba B del PREREGISTRO_contexto.md: aviso de las 16:00 (Madrid) con los tipos de referencia del BCE (14:15 CET).
Uso: python3 contexto_aviso16.py --bajar (Actions; Frankfurter) ; python3 contexto_aviso16.py
"""
import csv, json, os, sys, time, math, statistics as st, urllib.request
from collections import Counter, defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(AQUI, "..", "2026-12-18-etiqueta-v2", "dias_v21.csv")
FX = os.path.join(AQUI, "..", "2026-12-18-cesta-fx")
sys.path.insert(0, FX)
UA = "GuiverResearch-datos/1.0 (+github actions; estudio contexto)"
BCE = os.path.join(AQUI, "datos", "bce_frankfurter.json")
# pares de la etiqueta (todos con signo de riesgo +1) a partir de tipos BCE (unidades de divisa por 1 EUR)
PARES = {"AUDJPY": lambda r: r["JPY"] / r["AUD"], "NZDJPY": lambda r: r["JPY"] / r["NZD"], "EURJPY": lambda r: r["JPY"],
         "CADJPY": lambda r: r["JPY"] / r["CAD"], "EURCHF": lambda r: r["CHF"], "USDJPY": lambda r: r["JPY"] / r["USD"],
         "AUDUSD": lambda r: r["USD"] / r["AUD"]}

def bajar():
    os.makedirs(os.path.join(AQUI, "datos"), exist_ok=True)
    rates = {}
    for a, b in [("2010-01-01", "2015-12-31"), ("2016-01-01", "2020-12-31"), ("2021-01-01", "2026-12-17")]:
        for base in ("https://api.frankfurter.app", "https://api.frankfurter.dev/v1"):
            u = f"{base}/{a}..{b}?from=EUR&to=USD,JPY,AUD,NZD,CAD,CHF"
            try:
                j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90).read().decode())
                rates.update(j["rates"]); print("ok", a, b, len(j["rates"])); break
            except Exception as e: print("fallo", u, e); time.sleep(5)
    json.dump(rates, open(BCE, "w"))

def binom_p(k, n, p):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))

class Z:
    def __init__(self): self.h = defaultdict(list)
    def __call__(self, k, x, minimo=20):
        h = self.h[k]; out = None
        if len(h) >= minimo:
            sd = st.pstdev(h[-60:]) or None
            if sd: out = max(-3.0, min(3.0, x / sd))
        h.append(x); return out

def pct(p):
    def f(xs):
        s = sorted(xs); return s[min(len(s) - 1, int(p * len(s)))]
    return f

def main():
    import estudio_fx as E
    bce = {f: r for f, r in json.load(open(BCE)).items() if all(k in r for k in ("USD", "JPY", "AUD", "NZD", "CAD", "CHF"))}
    fechas = sorted(bce)
    niv = {f: {k: fn(bce[f]) for k, fn in PARES.items()} for f in fechas}
    z, zb, nota = Z(), Z(), {}
    for i in range(1, len(fechas)):
        f0, f1 = fechas[i - 1], fechas[i]
        zs = [v for v in (z(k, (niv[f1][k] / niv[f0][k] - 1) * 100) for k in PARES) if v is not None]
        if len(zs) >= 3:
            s = zb("B", sum(zs) / len(zs))
            if s is not None: nota[f1] = s
    cal = [v for f, v in nota.items() if "2011" <= f[:4] <= "2017"]
    p10, p90 = pct(0.10)(cal), pct(0.90)(cal)
    # resto del forex: tipos BCE de D (14:15 CET) -> H.10 de D (mediodía NY)
    d, fx, _, _ = E.construir()
    dias = {r["fecha"]: r for r in csv.DictReader(open(EV))}
    res = {"umbral_p10": round(p10, 3), "umbral_p90": round(p90, 3)}
    for nombre, cond, signo in [("off", lambda v: v <= p10, -1), ("on", lambda v: v >= p90, 1)]:
        n = ok = fx_ok = fx_n = 0; clases = Counter()
        for f, v in nota.items():
            if not ("2018" <= f[:4] <= "2026") or f not in dias or not cond(v): continue
            r = dias[f]; rv = float(r["rv"])
            if rv == 0: continue
            n += 1; ok += (rv * signo > 0); clases[r["clase"]] += 1
            resto = [(fx[k][f] / niv[f][k] - 1) for k in PARES if f in fx.get(k, {})]
            if len(resto) >= 5:
                fx_n += 1; fx_ok += (sum(resto) * signo > 0)
        amplio = sum(c for k, c in clases.items() if (k in ("off", "lateral bajista") if signo < 0 else k in ("on", "lateral alcista")))
        res[nombre] = {"dias": n, "bolsa_acierta": ok, "acierto_bolsa": round(ok / n, 3) if n else None,
                       "p_vs_50": round(binom_p(ok, n, 0.5), 4) if n else None,
                       "forex_resto_acierta": round(fx_ok / fx_n, 3) if fx_n else None, "forex_resto_n": fx_n,
                       "clases_dia_completo": dict(clases), "lado_amplio_acierta": round(amplio / n, 3) if n else None,
                       "pasa": bool(n and ok / n >= 0.60 and binom_p(ok, n, 0.5) < 0.05)}
    res["veredicto"] = "PASA" if res["off"]["pasa"] or res["on"]["pasa"] else "NO PASA"
    res["nota"] = ("Bolsa = bloque rv de la etiqueta v2.1 (cierre D-1 -> cierre D; incluye la noche, que a las 16:00 ya se ve en "
                   "futuros, así que la prueba es generosa). Forex resto = tipos BCE D -> H.10 D, media de 7 pares.")
    json.dump(res, open(os.path.join(AQUI, "contexto_aviso16_resultados.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: main()
