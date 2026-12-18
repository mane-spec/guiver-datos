#!/usr/bin/env python3
"""Las 8 divisas que opera el usuario (EUR, GBP, CHF, CAD, USD, AUD, NZD, JPY) en días on / neutral / off.

Dos etiquetas:
  A) la cesta 50 % forex / 50 % resto (estudio_fx.py);
  B) una etiqueta SIN forex (solo renta variable, crédito y VIX), para comprobar sin circularidad
     si lo que hacen las divisas en días on/off es real o sale de la propia definición.
Para cada divisa: fuerza del día = media de su cambio frente a las otras 7 (log %). Para cada uno de los 28 pares:
% de días que sube y cambio medio. Datos: los CSV de FRED que ya descargó estudio_fx.py (carpeta datos/).
"""
import csv, json, math, os, statistics as st
from itertools import combinations
import estudio_fx as ef
AQUI = os.path.dirname(os.path.abspath(__file__))
ORDEN = ["EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "JPY"]   # orden convencional de cotización

def precios_en_usd():
    """USD por unidad de cada divisa."""
    d = {s: ef.leer(s) for s in ("DEXUSEU", "DEXUSUK", "DEXUSAL", "DEXUSNZ", "DEXCAUS", "DEXSZUS", "DEXJPUS")}
    p = {"EUR": d["DEXUSEU"], "GBP": d["DEXUSUK"], "AUD": d["DEXUSAL"], "NZD": d["DEXUSNZ"],
         "CAD": {f: 1 / v for f, v in d["DEXCAUS"].items()}, "CHF": {f: 1 / v for f, v in d["DEXSZUS"].items()},
         "JPY": {f: 1 / v for f, v in d["DEXJPUS"].items()}}
    return p

def main():
    filas, _, _ = ef.clasificar()
    resto_hist = []
    p = precios_en_usd()
    registros = []
    for r in filas:
        f0, f1 = r["previo"], r["fecha"]
        lr = {"USD": 0.0}
        ok = True
        for c, s in p.items():
            if f0 in s and f1 in s: lr[c] = 100 * math.log(s[f1] / s[f0])
            else: ok = False
        if not ok: continue
        canales = [r["renta_variable"], r["credito"], r["refugio"]]
        m = sum(canales) / 3
        if m >= 0.75 and sum(v >= 0.25 for v in canales) >= 2: sin_fx = "on"
        elif m <= -0.75 and sum(v <= -0.25 for v in canales) >= 2: sin_fx = "off"
        else: sin_fx = "neu"
        fuerza = {c: sum(lr[c] - lr[x] for x in ORDEN if x != c) / 7 for c in ORDEN}
        pares = {a + b: lr[a] - lr[b] for a, b in combinations(ORDEN, 2)}   # sube = la primera divisa se aprecia
        registros.append({"A": r["resultado"], "B": sin_fx, "fuerza": fuerza, "pares": pares})
    out = {}
    for etiq in ("A", "B"):
        cuenta = {o: sum(1 for x in registros if x[etiq] == o) for o in ("on", "neu", "off")}
        fz = {c: {o: round(st.mean([x["fuerza"][c] for x in registros if x[etiq] == o]), 3) for o in ("on", "neu", "off")} for c in ORDEN}
        pr = {}
        for k in registros[0]["pares"]:
            pr[k] = {}
            for o in ("on", "off"):
                v = [x["pares"][k] for x in registros if x[etiq] == o]
                pr[k][o] = {"sube_%": round(100 * sum(y > 0 for y in v) / len(v), 1), "media_%": round(st.mean(v), 3)}
            pr[k]["separacion"] = round(pr[k]["on"]["sube_%"] - pr[k]["off"]["sube_%"], 1)
        out[etiq] = {"dias": cuenta, "fuerza_divisa": fz, "pares": pr}
    json.dump(out, open(os.path.join(AQUI, "resultados_divisas.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# Las 8 divisas en días on / off", ""]
    for etiq, tit in (("A", "Etiqueta 50 % forex / 50 % resto"), ("B", "Etiqueta SIN forex (bolsa + crédito + VIX): prueba limpia")):
        o = out[etiq]
        L += [f"## {tit}", "", f'Días: on {o["dias"]["on"]}, neutral {o["dias"]["neu"]}, off {o["dias"]["off"]}.', "",
              "### Fuerza de cada divisa frente a las otras 7 (cambio medio %, log)", "", "| Divisa | on | neutral | off |", "|---|---|---|---|"]
        for c in sorted(ORDEN, key=lambda c: -o["fuerza_divisa"][c]["on"]):
            v = o["fuerza_divisa"][c]; L.append(f'| {c} | {v["on"]:+.3f} | {v["neu"]:+.3f} | {v["off"]:+.3f} |')
        L += ["", "### Los 28 pares, ordenados por lo que los separa el on/off (% de días que sube el par)", "",
              "| Par | sube en on | sube en off | separación (pts) | media on % | media off % |", "|---|---|---|---|---|---|"]
        for k, v in sorted(o["pares"].items(), key=lambda kv: -abs(kv[1]["separacion"])):
            L.append(f'| {k} | {v["on"]["sube_%"]} | {v["off"]["sube_%"]} | {v["separacion"]:+} | {v["on"]["media_%"]:+.3f} | {v["off"]["media_%"]:+.3f} |')
        L.append("")
    open(os.path.join(AQUI, "resultados_divisas.md"), "w").write("\n".join(L)); print("\n".join(L))

if __name__ == "__main__":
    main()
