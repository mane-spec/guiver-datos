#!/usr/bin/env python3
"""Une la biblioteca (contexto + consenso de la IA) con datos: primera publicación (ALFRED), clase del día (etiqueta v2.1) y
fuerza de las 8 divisas (H.10). Escribe biblioteca.csv y control_calidad.json."""
import json, glob, csv, math, os, datetime as dt
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, "..")
lib = {}
for f in sorted(glob.glob(os.path.join(AQUI, "b_*.json"))): lib.update(json.load(open(f)))
F = {(r["fecha"], r["tipo"]): r for r in csv.DictReader(open(os.path.join(B, "2026-12-18-caso-a-caso", "fichas.csv")))}
dias = {r["fecha"]: r for r in csv.DictReader(open(os.path.join(B, "2026-12-18-etiqueta-v2", "dias_v21.csv")))}
fds = sorted(dias)
D = os.path.join(B, "2026-12-18-cesta-fx", "datos")
def leer(s): return {r[0]: float(r[1]) for r in list(csv.reader(open(f"{D}/{s}.csv")))[1:] if r[1] not in ("", ".")}
S = {k: leer(v) for k, v in dict(EUR="DEXUSEU", GBP="DEXUSUK", AUD="DEXUSAL", NZD="DEXUSNZ", JPY="DEXJPUS", CHF="DEXSZUS", CAD="DEXCAUS").items()}
INV = {"JPY", "CHF", "CAD"}; C = ["USD", "EUR", "GBP", "CHF", "CAD", "JPY", "AUD", "NZD"]
def val(c, f):
    if c == "USD": return 1.0
    v = S[c].get(f); return None if v is None else (1 / v if c in INV else v)
def fuerza(f0, f1):
    v0 = {c: val(c, f0) for c in C}; v1 = {c: val(c, f1) for c in C}
    if None in v0.values() or None in v1.values(): return None
    r = {c: math.log(v1[c] / v0[c]) * 100 for c in C}; m = sum(r.values()) / 8
    return {c: round((r[c] - m) * 8 / 7, 3) for c in C}
fx_dias = sorted(set.intersection(*[set(s) for s in S.values()]))
def vecino(f, paso):
    i = fx_dias.index(f) if f in fx_dias else None
    return fx_dias[i + paso] if i is not None and 0 <= i + paso < len(fx_dias) else None
TOL = {"nfp": 15, "cpi": 0.051, "fomc": 1}
filas, cc = [], {"n": 0, "real_coincide": 0, "real_comparable": 0, "sin_consenso": 0}
for k, v in lib.items():
    f, t = k.split("|"); fi = F.get((f, t), {}); d = dias.get(f)
    r = {"fecha": f, "tipo": t, **{c: v.get(c) for c in ("real", "consenso", "confianza_consenso", "descontado", "que_manda", "geopolitica",
         "macro_global", "liquidez", "riesgo_de_fondo", "importancia", "si_caliente", "si_frio", "nota")}}
    alf = fi.get("_dato_nominas") if t == "nfp" else fi.get("_dato_sub_mm") if t == "cpi" else fi.get("_decision")
    alf = float(alf) * (100 if t == "fomc" else 1) if alf not in (None, "") else None
    r["real_alfred"] = alf; cc["n"] += 1
    if alf is not None and v.get("real") is not None:
        cc["real_comparable"] += 1; cc["real_coincide"] += abs(float(v["real"]) - alf) <= TOL[t]
    # NFP: primera publicación de ALFRED; IPC y FOMC: la cifra redondeada tal como se publicó (la de la IA, que coincide
    # con ALFRED en el 95 %; si falta, ALFRED redondeado)
    if t == "nfp": real = alf if alf is not None else v.get("real")
    else: real = v.get("real") if v.get("real") is not None else (round(alf, 1) if alf is not None else None)
    if real is None or v.get("consenso") is None: r["sorpresa"] = None; cc["sin_consenso"] += 1
    else:
        x = float(real) - float(v["consenso"]); r["sorpresa_valor"] = round(x, 3)
        u = {"nfp": 25, "cpi": 0.05, "fomc": 5}[t]   # umbral de sorpresa fijado antes de mirar resultados
        r["sorpresa"] = "caliente" if x > u else "frio" if x < -u else "en_linea"
    r["clase"] = d["clase"] if d else None
    # divisas: noche a noche del H.10; el FOMC (14:00 NY) se mide de D a D+1
    f0, f1 = (f, vecino(f, 1)) if t == "fomc" else (vecino(f, -1), f)
    fz = fuerza(f0, f1) if f0 and f1 else None
    for c in C: r["fx_" + c] = fz[c] if fz else None
    filas.append(r)
filas.sort(key=lambda r: (r["fecha"], r["tipo"]))
cab = list(filas[0].keys()) + ["sorpresa_valor"]; cab = list(dict.fromkeys(cab))
with open(os.path.join(AQUI, "biblioteca.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cab); w.writeheader(); w.writerows(filas)
json.dump(cc, open(os.path.join(AQUI, "control_calidad.json"), "w"), indent=1)
print(cc, len(filas))
