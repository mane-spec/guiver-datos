#!/usr/bin/env python3
import csv, json, math, os, statistics as st
AQUI = os.path.dirname(os.path.abspath(__file__))
R = [r for r in csv.DictReader(open(os.path.join(AQUI, "biblioteca.csv"))) if r["clase"] and r["clase"] != "plano"]
ALC = ("on", "lateral alcista")
def wilson(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(100 * (c - h)), round(100 * (c + h)))
def binom_p(k, n, q): return sum(math.comb(n, j) * q ** j * (1 - q) ** (n - j) for j in range(k, n + 1))
def manda(r): return "inflacion" if r["que_manda"] == "inflacion" else "resto"
def celda(r): return (r["tipo"], r["sorpresa"], manda(r))
out = {"celdas": {}, "prueba": {}, "escenarios_ia": {}}
tr = [r for r in R if r["fecha"] < "2019"]; te = [r for r in R if "2019" <= r["fecha"] < "2026"]
for t in ("cpi", "nfp"):
    for s in ("caliente", "frio", "en_linea"):
        for m in ("inflacion", "resto"):
            for nombre, X in (("2006_2018", tr), ("2019_2025", te)):
                g = [r for r in X if celda(r) == (t, s, m)]; n = len(g)
                if not n: continue
                k = sum(r["clase"] in ALC for r in g); on = sum(r["clase"] == "on" for r in g); off = sum(r["clase"] == "off" for r in g)
                fx = {c: round(st.mean(float(r["fx_" + c]) for r in g if r["fx_" + c]), 2) for c in ("USD", "JPY", "CHF", "AUD", "NZD", "EUR", "GBP", "CAD") if any(r["fx_" + c] for r in g)}
                out["celdas"][f"{t}|{s}|manda {m}|{nombre}"] = {"n": n, "alcista_%": round(100 * k / n), "IC95": wilson(k, n), "on": on, "off": off, "fuerza_media": fx}
# prueba: regla aprendida en 2006-2018 (celdas con n>=15) aplicada a 2019-2025
for t in ("cpi", "nfp"):
    base_tr = sum(r["clase"] in ALC for r in tr if r["tipo"] == t) / max(1, sum(r["tipo"] == t for r in tr))
    P = {}
    for r in tr:
        if r["tipo"] != t or not r["sorpresa"]: continue
        P.setdefault(celda(r), []).append(r["clase"] in ALC)
    P = {c: sum(v) / len(v) for c, v in P.items() if len(v) >= 15}
    g = [r for r in te if r["tipo"] == t and r["sorpresa"]]
    y = [r["clase"] in ALC for r in g]; p = [P.get(celda(r), base_tr) for r in g]
    br = sum((a - b) ** 2 for a, b in zip(p, y)) / len(y); bb = sum((base_tr - b) ** 2 for b in y) / len(y)
    ac = sum((a >= 0.5) == b for a, b in zip(p, y)); base_ac = max(sum(y), len(y) - sum(y))
    out["prueba"][t] = {"n": len(y), "brier_celdas": round(br, 4), "brier_base": round(bb, 4), "acierto": ac, "acierto_mayoritario": base_ac,
                        "p_vs_base": round(binom_p(ac, len(y), base_ac / len(y)), 4), "celdas_usadas": {str(k): round(v, 2) for k, v in P.items()}}
# escenarios de la IA con la sorpresa real (descriptivo)
for t in ("cpi", "nfp", "fomc"):
    for nombre, X in (("2006_2018", tr), ("2019_2025", te)):
        g = [r for r in X if r["tipo"] == t and r["sorpresa"] in ("caliente", "frio")]
        pred = [(r["si_caliente"] if r["sorpresa"] == "caliente" else r["si_frio"]) for r in g]
        h = [(pr == "on") == (r["clase"] in ALC) for pr, r in zip(pred, g) if pr in ("on", "off")]
        if h: out["escenarios_ia"][f"{t}|{nombre}"] = {"n": len(h), "acierto_%": round(100 * sum(h) / len(h)), "IC95": wilson(sum(h), len(h))}
json.dump(out, open(os.path.join(AQUI, "resultados.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out["prueba"], indent=1, ensure_ascii=False)); print(json.dumps(out["escenarios_ia"], indent=1, ensure_ascii=False))
for k, v in out["celdas"].items(): print(k, v["n"], v["alcista_%"], v["IC95"], "on", v["on"], "off", v["off"], "USD", v["fuerza_media"].get("USD"), "JPY", v["fuerza_media"].get("JPY"), "AUD", v["fuerza_media"].get("AUD"))
