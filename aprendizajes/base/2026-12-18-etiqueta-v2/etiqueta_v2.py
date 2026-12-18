#!/usr/bin/env python3
"""Etiqueta v2 del día (paso 5 del plan del 18-dic-2026). Parte de la cesta 50/50 (estudio_fx.py) y corrige tres cosas:
  1. Circularidad: el cambio del VIX sale de la etiqueta (el VIX revierte a la media y fabricaba «on» tras VIX alto).
  2. Dólar amplio: sale del bloque forex, para que la futura señal del dólar no se mida contra sí misma.
  3. Horarios: las divisas de FRED (H.10) son del mediodía de NY y la bolsa del cierre. No hay cierres de divisas en fuentes
     oficiales gratuitas, así que no se puede alinear; se MIDE el desfase (correlación del bloque forex con la bolsa del mismo
     día y del día anterior) y se deja documentado.
Variantes medidas (z = cambio/σ60 con signo de riesgo, recorte ±3, como en v1):
  v1  : forex (8 pares) 50 % + media(renta variable, crédito, VIX) 50 %; fuerte si |nota|≥0,75, forex de acuerdo y 2 de 3.
  v2a : sin VIX. Resto = media(renta variable, crédito). Fuerte si |nota|≥0,75, forex y renta variable de acuerdo (|z|≥0,25)
        y el crédito no en contra (no ≤ −0,25 en un on, no ≥ +0,25 en un off).
  v2b : v2a y además sin el dólar amplio en el bloque forex (7 pares).   ← propuesta
Uso: python3 etiqueta_v2.py   (usa los CSV de FRED ya bajados en ../2026-12-18-cesta-fx/datos)
"""
import csv, json, os, sys, statistics as st, math
from collections import Counter, defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__))
FX_DIR = os.path.join(AQUI, "..", "2026-12-18-cesta-fx")
sys.path.insert(0, FX_DIR)
import estudio_fx as E

def etiquetas(variante):
    d, fx, pu, dias = E.construir()
    signos = E.calibrar_signos(fx, d["NASDAQCOM"], dias)
    pares = [k for k, v in signos.items() if abs(v["corr"]) >= 0.2]
    if variante == "v2b": pares = [k for k in pares if k != "USD_amplio"]
    hist = defaultdict(list)
    def z(nombre, x, signo):
        h = hist[nombre]
        if x is None: return None
        out = None
        if len(h) >= 20:
            sd = st.pstdev(h[-60:]) or None
            if sd: out = max(-3.0, min(3.0, signo * x / sd))
        h.append(x); return out
    filas = []
    for i in range(1, len(dias)):
        f0, f1 = dias[i - 1], dias[i]
        zfx = [v for v in (z(k, E.ret(fx[k], f0, f1), signos[k]["signo"]) for k in pares) if v is not None]
        rvz = [v for v in (z("NQ", E.ret(d["NASDAQCOM"], f0, f1), 1), z("SP", E.ret(d["SP500"], f0, f1), 1)) if v is not None]
        cr = z("BAA", E.ret(d["BAA10Y"], f0, f1, pct=False), -1)
        rf = z("VIX", E.ret(d["VIXCLS"], f0, f1), -1)
        rv = sum(rvz) / len(rvz) if rvz else None
        fxb = sum(zfx) / len(zfx) if len(zfx) >= 3 else None
        if fxb is None or rv is None or cr is None or rf is None: continue
        if variante == "v1":
            resto = [rv, cr, rf]; nota = 0.5 * fxb + 0.5 * sum(resto) / 3
            on = nota >= 0.75 and fxb >= 0.25 and sum(v >= 0.25 for v in resto) >= 2
            off = nota <= -0.75 and fxb <= -0.25 and sum(v <= -0.25 for v in resto) >= 2
        else:
            nota = 0.5 * fxb + 0.5 * (rv + cr) / 2
            on = nota >= 0.75 and fxb >= 0.25 and rv >= 0.25 and cr > -0.25
            off = nota <= -0.75 and fxb <= -0.25 and rv <= -0.25 and cr < 0.25
        res = "on" if on else "off" if off else "neu"
        tramo = "" if res != "neu" else "lateral alcista" if nota >= 0.25 else "lateral bajista" if nota <= -0.25 else "plano"
        filas.append({"fecha": f1, "resultado": res, "tramo": tramo, "nota": round(nota, 3), "forex": round(fxb, 3),
                      "renta_variable": round(rv, 3), "credito": round(cr, 3), "vix_z": round(rf, 3),
                      "vix_cierre_previo": d["VIXCLS"].get(f0)})
    return filas, pares

def pct(xs, k): return round(100 * sum(x == k for x in xs) / len(xs), 1) if xs else None

def reparto(filas):
    r = [f["resultado"] for f in filas]; t = Counter(f["tramo"] for f in filas)
    return {"n": len(r), "on": pct(r, "on"), "neu": pct(r, "neu"), "off": pct(r, "off"),
            "lat_alcista": t["lateral alcista"], "lat_bajista": t["lateral bajista"], "plano": t["plano"]}

def circularidad(filas):
    """¿Qué pasa el día siguiente a un VIX alto? Si con VIX en la etiqueta salen más on que sin él, era mecánico."""
    out = {}
    for nombre, cond in (("VIX previo < 15", lambda v: v < 15), ("VIX previo 15–25", lambda v: 15 <= v < 25),
                         ("VIX previo ≥ 25", lambda v: v >= 25), ("VIX previo ≥ 30", lambda v: v >= 30)):
        sel = [f["resultado"] for f in filas if f["vix_cierre_previo"] is not None and cond(f["vix_cierre_previo"])]
        out[nombre] = {"n": len(sel), "on": pct(sel, "on"), "off": pct(sel, "off"),
                       "on_entre_fuertes": round(100 * sel.count("on") / max(1, sel.count("on") + sel.count("off")), 1)}
    return out

def corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))

def desfase(filas):
    fx = [f["forex"] for f in filas]; rv = [f["renta_variable"] for f in filas]
    return {"forex_t_con_bolsa_t": round(corr(fx, rv), 3), "forex_t+1_con_bolsa_t": round(corr(fx[1:], rv[:-1]), 3),
            "forex_t_con_bolsa_t+1": round(corr(fx[:-1], rv[1:]), 3)}

def main():
    res = {}; por = {}
    for v in ("v1", "v2a", "v2b"):
        filas, pares = etiquetas(v); por[v] = {f["fecha"]: f for f in filas}
        res[v] = {"pares_forex": pares, "total": reparto(filas),
                  "por_ano": {a: reparto([f for f in filas if f["fecha"][:4] == a]) for a in sorted({f["fecha"][:4] for f in filas})},
                  "circularidad_vix": circularidad(filas), "desfase_horario": desfase(filas)}
        if v == "v2b":
            with open(os.path.join(AQUI, "dias_v2.csv"), "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    comun = sorted(set(por["v1"]) & set(por["v2b"]))
    res["v1_a_v2b"] = {"dias": len(comun), "iguales": sum(por["v1"][f]["resultado"] == por["v2b"][f]["resultado"] for f in comun),
                       "cambios": dict(Counter(f'{por["v1"][f]["resultado"]}→{por["v2b"][f]["resultado"]}' for f in comun
                                               if por["v1"][f]["resultado"] != por["v2b"][f]["resultado"]))}
    json.dump(res, open(os.path.join(AQUI, "resultados_v2.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# Etiqueta v2 del día", "", "## Reparto (2006–2026)", "", "| Variante | n | on % | neu % | off % | lat. alc. | lat. baj. | plano |", "|---|---|---|---|---|---|---|---|"]
    for v in ("v1", "v2a", "v2b"):
        t = res[v]["total"]; L.append(f'| {v} | {t["n"]} | {t["on"]} | {t["neu"]} | {t["off"]} | {t["lat_alcista"]} | {t["lat_bajista"]} | {t["plano"]} |')
    L += ["", "## Circularidad: día siguiente según el VIX de la víspera (% on · % off · % on entre los días fuertes)", "",
          "| Tramo | n | v1 | v2a | v2b |", "|---|---|---|---|---|"]
    for k in res["v1"]["circularidad_vix"]:
        L.append(f'| {k} | {res["v1"]["circularidad_vix"][k]["n"]} | ' + " | ".join(
            f'{res[v]["circularidad_vix"][k]["on"]} · {res[v]["circularidad_vix"][k]["off"]} · {res[v]["circularidad_vix"][k]["on_entre_fuertes"]}' for v in ("v1", "v2a", "v2b")) + " |")
    L += ["", "## Desfase horario (correlación del bloque forex con la renta variable)", "", f'{res["v2b"]["desfase_horario"]}', "",
          f'v1 → v2b: {res["v1_a_v2b"]["iguales"]}/{res["v1_a_v2b"]["dias"]} días iguales. Cambios: {res["v1_a_v2b"]["cambios"]}', "",
          "## Por año (v2b)", "", "| Año | n | on % | neu % | off % |", "|---|---|---|---|---|"]
    for a, t in res["v2b"]["por_ano"].items(): L.append(f'| {a} | {t["n"]} | {t["on"]} | {t["neu"]} | {t["off"]} |')
    open(os.path.join(AQUI, "resultados_v2.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__": main()
