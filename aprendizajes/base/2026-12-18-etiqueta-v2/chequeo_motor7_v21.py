#!/usr/bin/env python3
"""Chequeos del consejo (18-dic-2026) sobre el motor 7 v2.1 antes de aceptarlo como referencia:
  1. Referencia justa: frecuencia de días fuertes de los 5 años anteriores (la tasa ha bajado desde 2007–2011).
  2. ¿Aporta el VIX? Mismo modelo y misma recalibración de Platt pero solo con calendario (sin VIX).
  3. IC por bloques de mes además de por semanas (regímenes como 2020 o 2022).
  4. Estabilidad año a año.
Uso: python3 chequeo_motor7_v21.py"""
import json, os, random, numpy as np
from collections import defaultdict
import motor7_v21 as M
AQUI = os.path.dirname(os.path.abspath(__file__))

def bootstrap_por(test, a, b, clave, n=2000, seed=11):
    g = defaultdict(list)
    for i, r in enumerate(test): g[clave(r)].append(i)
    ks = list(g); rnd = random.Random(seed); d = a - b; res = []
    for _ in range(n):
        idx = [i for k in (rnd.choice(ks) for _ in ks) for i in g[k]]; res.append(d[idx].mean())
    res.sort(); return [round(float(d.mean()), 4), round(res[int(.05 * n)], 4), round(res[int(.95 * n)], 4)]

def main():
    dias, vix, v3 = M.cargar(); fs = [r for r in M.pares(dias, vix, v3) if r["fecha"][:4] >= "2007"]
    T, PM, PF5, PCAL = [], [], [], []
    vars_m = list(M.VARS)
    for anio in range(2016, 2027):
        tr = [r for r in fs if r["fecha"][:4] < str(anio)]; te = [r for r in fs if r["fecha"][:4] == str(anio)]
        M.VARS = vars_m; _, pm, _, _ = M.motor(tr, te)
        M.VARS = [v for v in vars_m if not v.startswith("vix")]; _, pc, _, _ = M.motor(tr, te); M.VARS = vars_m
        rec = [r for r in tr if r["fecha"][:4] >= str(anio - 5)]
        f5 = np.mean([r["clase"] in ("on", "off") for r in rec])
        T += te; PM.append(pm); PCAL.append(pc); PF5.append(np.full(len(te), f5))
    PM, PF5, PCAL = map(np.concatenate, (PM, PF5, PCAL)); y = np.array([r["clase"] in ("on", "off") for r in T], float)
    bm, bf, bc = (PM - y) ** 2, (PF5 - y) ** 2, (PCAL - y) ** 2
    sem = lambda r: r["semana"]; mes = lambda r: r["fecha"][:7]
    out = {"brier_fuerte": {"motor7_v21": round(bm.mean(), 4), "frecuencia_5_anios": round(bf.mean(), 4), "solo_calendario_platt": round(bc.mean(), 4)},
           "motor_menos_frec5": {"mejora_%": round(100 * (1 - bm.mean() / bf.mean()), 2), "IC_semanas": bootstrap_por(T, bm, bf, sem), "IC_meses": bootstrap_por(T, bm, bf, mes)},
           "motor_menos_solo_calendario": {"mejora_%": round(100 * (1 - bm.mean() / bc.mean()), 2), "IC_semanas": bootstrap_por(T, bm, bc, sem), "IC_meses": bootstrap_por(T, bm, bc, mes)},
           "calendario_menos_frec5": {"mejora_%": round(100 * (1 - bc.mean() / bf.mean()), 2), "IC_meses": bootstrap_por(T, bc, bf, mes)},
           "por_anio_mejora_%_frente_frec5": {}}
    for a in range(2016, 2027):
        m = np.array([r["fecha"][:4] == str(a) for r in T])
        if m.any(): out["por_anio_mejora_%_frente_frec5"][a] = round(100 * (1 - bm[m].mean() / bf[m].mean()), 1)
    # decil alto como «semana de colas»: ¿cuántos días fuertes de verdad?
    ix = np.argsort(PM); d = len(ix) // 10
    out["decil_alto"] = {"prevista_%": round(100 * PM[ix[-d:]].mean(), 1), "real_%": round(100 * y[ix[-d:]].mean(), 1)}
    out["decil_bajo"] = {"prevista_%": round(100 * PM[ix[:d]].mean(), 1), "real_%": round(100 * y[ix[:d]].mean(), 1)}
    out["base_prueba_%"] = round(100 * y.mean(), 1)
    json.dump(out, open(os.path.join(AQUI, "chequeo_motor7_v21.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()
