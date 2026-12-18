#!/usr/bin/env python3
"""Idea de Mario (18-dic): la semana descuenta el dato antes. Medido con datos de cierre:
movimiento previo = cambio del 2Y y del Nasdaq en las 4 sesiones antes del dato (hasta la víspera).
(a) ¿anticipa la sorpresa frente al consenso? (b) ¿anticipa el lado del día? (c) ¿cambia la reacción a la sorpresa
(dato caliente tras una semana con el 2Y ya subiendo = ya descontado)? Construcción 2006-2018, prueba 2019-2025."""
import csv, json, os, math, bisect
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, "..")
L = [r for r in csv.DictReader(open(os.path.join(AQUI, "biblioteca.csv"))) if r["tipo"] in ("cpi", "nfp")]
def serie(p):
    return {r[0]: float(r[1]) for r in list(csv.reader(open(p)))[1:] if r[1] not in ("", ".")}
y2 = serie(os.path.join(B, "2026-12-18-caso-a-caso", "datos", "DGS2.csv")); nq = serie(os.path.join(B, "2026-12-18-cesta-fx", "datos", "NASDAQCOM.csv"))
f2, fn = sorted(y2), sorted(nq)
def previo(s, fs, f, n=4, pct=False):
    i = bisect.bisect_left(fs, f) - 1
    if i - n < 0: return None
    a, b = s[fs[i - n]], s[fs[i]]
    return (b / a - 1) * 100 if pct else b - a
ALC = ("on", "lateral alcista")
def binom_p(k, n, q): return sum(math.comb(n, j) * q ** j * (1 - q) ** (n - j) for j in range(k, n + 1))
out = {}
for t in ("cpi", "nfp"):
    for tramo, a, b in (("2006_2018", "2006", "2019"), ("2019_2025", "2019", "2026")):
        g = [r for r in L if r["tipo"] == t and a <= r["fecha"] < b]
        res = {}
        # (a) 2Y previo sube -> sorpresa caliente
        h = [(previo(y2, f2, r["fecha"]) > 0) == (r["sorpresa"] == "caliente") for r in g if r["sorpresa"] in ("caliente", "frio") and previo(y2, f2, r["fecha"]) not in (None, 0)]
        res["a_2Y_previo_anticipa_sorpresa"] = f"{sum(h)}/{len(h)}"
        # (b) Nasdaq previo -> lado del día (continuación)
        gg = [r for r in g if r["clase"] and r["clase"] != "plano" and previo(nq, fn, r["fecha"], pct=True) is not None]
        h = [(previo(nq, fn, r["fecha"], pct=True) > 0) == (r["clase"] in ALC) for r in gg]
        res["b_nasdaq_previo_mismo_lado_del_dia"] = f"{sum(h)}/{len(h)}"
        y = [r["clase"] in ALC for r in gg]; res["base_alcista"] = f"{sum(y)}/{len(y)}"
        # (c) reacción a la sorpresa según si el 2Y ya se movió en esa dirección
        for s in ("caliente", "frio"):
            for desc in ("ya_descontado", "no_descontado"):
                sel = []
                for r in gg:
                    if r["sorpresa"] != s: continue
                    p = previo(y2, f2, r["fecha"])
                    if p is None: continue
                    ya = (p > 0.05) if s == "caliente" else (p < -0.05)
                    if (desc == "ya_descontado") == ya: sel.append(r["clase"] in ALC)
                if sel: res[f"c_{s}_{desc}_alcista"] = f"{sum(sel)}/{len(sel)} ({round(100*sum(sel)/len(sel))} %)"
        out[f"{t}|{tramo}"] = res
json.dump(out, open(os.path.join(AQUI, "descuento_previo_resultados.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
