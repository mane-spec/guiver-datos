#!/usr/bin/env python3
"""Paso 7b (preregistrado en PREREGISTRO_paso7.md): ¿el reparto on/off del motor v6.9 mejora al histórico en los días fuertes?
q_v69 = on/(on+off) de probabilidades() de motor.py con solo sus factores de crédito (hy_ge_15, hy_5_15, hy_le_m10 con P-037,
ccc_ge_40), calculados con FRED (OAS HY, rentabilidad HY, OAS CCC) en las 5 sesiones hasta el jueves (el HY del viernes no está
publicado el domingo), modo normal, confianza alta, base inicial 20/50/30. q_hist = % de on entre los días fuertes de los 5 años
anteriores al año del día. Días fuertes de la etiqueta v2.1, dic-2023 → dic-2026. Brier binario (on=1). IC 90 % por meses. Un intento."""
import csv, json, os, sys, random, datetime as dt
import numpy as np
from collections import defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, "..", "..", "..")
sys.path.insert(0, os.path.join(RAIZ, "sistema", "motor")); import motor as MV
DH = os.path.join(AQUI, "..", "2026-12-18-base-historica", "datos")

def leer(n):
    out = {}
    for r in list(csv.reader(open(os.path.join(DH, n + ".csv"))))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def main():
    hy, hyr, ccc = leer("BAMLH0A0HYM2"), leer("BAMLH0A0HYM2EY"), leer("BAMLH0A3HYC"); fh = sorted(hy)
    dias = list(csv.DictReader(open(os.path.join(AQUI, "dias_v21.csv"))))
    filas = []
    for r in dias:
        if r["clase"] not in ("on", "off"): continue
        d = dt.date.fromisoformat(r["fecha"]); lun = d - dt.timedelta(days=d.weekday()); jue = (lun - dt.timedelta(days=4)).isoformat()
        idx = [i for i, f in enumerate(fh) if f <= jue]
        if not idx or idx[-1] < 5: continue
        j = idx[-1]; f0, f1 = fh[j - 5], fh[j]
        d_hy = (hy[f1] - hy[f0]) * 100; d_ccc = (ccc.get(f1, np.nan) - ccc.get(f0, np.nan)) * 100
        d_rent = (hyr[f1] - hyr[f0]) * 100 if f0 in hyr and f1 in hyr else None
        fondo = []
        if d_hy >= 15: fondo.append({"id": "hy_ge_15"})
        elif d_hy >= 5: fondo.append({"id": "hy_5_15"})
        elif d_hy <= -10: fondo.append({"id": "hy_le_m10", "rent_delta_pb": d_rent})
        if d_ccc == d_ccc and d_ccc >= 40: fondo.append({"id": "ccc_ge_40"})
        pf = MV.puntos_fondo(fondo, False, False); p = MV.probabilidades(pf["off"], pf["on"], False, "alta")
        q69 = p["on"] / (p["on"] + p["off"])
        filas.append({"fecha": r["fecha"], "on": r["clase"] == "on", "q69": q69, "factores": [x["id"] for x in fondo]})
    todos = [x for x in dias if x["clase"] in ("on", "off")]
    for f in filas:
        a = int(f["fecha"][:4]); prev = [x for x in todos if a - 5 <= int(x["fecha"][:4]) < a]
        f["qh"] = sum(x["clase"] == "on" for x in prev) / len(prev)
    y = np.array([f["on"] for f in filas], float); q69 = np.array([f["q69"] for f in filas]); qh = np.array([f["qh"] for f in filas])
    b69, bh = (q69 - y) ** 2, (qh - y) ** 2
    g = defaultdict(list)
    for i, f in enumerate(filas): g[f["fecha"][:7]].append(i)
    ks = list(g); rnd = random.Random(5); d = b69 - bh; res = []
    for _ in range(4000):
        idx = [i for k in (rnd.choice(ks) for _ in ks) for i in g[k]]; res.append(d[idx].mean())
    res.sort()
    con = [f for f in filas if f["factores"]]
    out = {"dias_fuertes": len(filas), "on_real_%": round(100 * y.mean(), 1), "q_hist_media_%": round(100 * qh.mean(), 1),
           "q_v69_media_%": round(100 * q69.mean(), 1), "brier_v69": round(b69.mean(), 4), "brier_hist": round(bh.mean(), 4),
           "v69_menos_hist_IC90_meses": [round(d.mean(), 4), round(res[200], 4), round(res[3800], 4)],
           "dias_con_algun_factor": len(con),
           "con_factor_off": {"n": sum(1 for f in con if f["q69"] < 0.5), "on_real_%": round(100 * np.mean([f["on"] for f in con if f["q69"] < 0.5] or [np.nan]), 1)},
           "con_factor_on": {"n": sum(1 for f in con if f["q69"] > 0.5), "on_real_%": round(100 * np.mean([f["on"] for f in con if f["q69"] > 0.5] or [np.nan]), 1)},
           "sin_factor": {"n": len(filas) - len(con), "on_real_%": round(100 * np.mean([f["on"] for f in filas if not f["factores"]]), 1)}}
    json.dump(out, open(os.path.join(AQUI, "paso7b_resultados.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()
