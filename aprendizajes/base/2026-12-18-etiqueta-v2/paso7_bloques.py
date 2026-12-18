#!/usr/bin/env python3
"""Paso 7: cascada preregistrada (PREREGISTRO_paso7.md, commit a92d378). Un intento por bloque.
Bloque 1: calendario oficial (fomc, cpi, nfp oficiales en lugar de la regla aproximada de empleo).
Bloque 2: VIX9D/VIX al cierre del viernes (muestra desde 2011; la referencia se reajusta en la misma muestra).
Bloque 3: log(VVIX).  Bloque 4: SKEW.
Criterio: Brier de día fuerte con IC 95 % bilateral (bootstrap por meses) entero < 0 frente a la referencia vigente, RPS medio
no peor, quintil alto a ≤ 3 puntos de lo real. Si entra, pasa a ser la referencia.
Datos de opciones: cierres de Cboe, último cierre ≤ viernes de corte (asof). Calendario: calendario_eventos.json del hilo de datos.
Adaptación necesaria (igual para referencia y candidato): si el entrenamiento tiene menos de 7 años, Platt usa los últimos
(años − 2) en lugar de 5.
Uso: python3 paso7_bloques.py"""
import csv, json, os, math, random, datetime as dt, bisect
import numpy as np
from collections import defaultdict
import motor7_v21 as M
AQUI = os.path.dirname(os.path.abspath(__file__))
DD = os.path.join(AQUI, "..", "2026-12-18-datos-opciones-calendario")

def cargar_opciones():
    o = {}
    for r in csv.DictReader(open(os.path.join(DD, "opciones.csv"))):
        o[r["fecha"]] = {k: (float(v) if v not in ("", None) else None) for k, v in r.items() if k != "fecha"}
    return o, sorted(o)

def asof(o, fo, fecha, campo):
    i = bisect.bisect_right(fo, fecha) - 1
    while i >= 0:
        v = o[fo[i]].get(campo)
        if v is not None: return v if (dt.date.fromisoformat(fecha) - dt.date.fromisoformat(fo[i])).days <= 7 else None
        i -= 1
    return None

def ampliar(fs):
    cal = json.load(open(os.path.join(DD, "calendario_eventos.json")))
    fomc, cpi, nfp = set(cal["fomc"]), set(cal["cpi"]), set(cal["nfp"])
    o, fo = cargar_opciones()
    for r in fs:
        f = r["fecha"]; vie = (dt.date.fromisoformat(r["semana"]) - dt.timedelta(days=3)).isoformat()
        r["x"].update({"fomc": float(f in fomc), "cpi": float(f in cpi), "nfp": float(f in nfp)})
        v9 = asof(o, fo, vie, "vix9d"); v = asof(o, fo, vie, "vix"); vv = asof(o, fo, vie, "vvix"); sk = asof(o, fo, vie, "skew")
        r["x"]["vix9d_vix"] = (v9 / v) if v9 and v else None
        r["x"]["vvix_log"] = math.log(vv) if vv else None
        r["x"]["skew"] = sk
    return fs

def motor_n(train, test, vars_):
    M.VARS = vars_
    anios = sorted({r["fecha"][:4] for r in train}); n = 5 if len(anios) >= 7 else max(2, len(anios) - 2)
    _, pf, _, _ = M.motor(train, test, recal=True, anios_cal=n)
    q, rep = M.reparto(train)
    return M.a_clases(pf, q, rep), pf

def hacia_delante(fs, vars_):
    T, P, PF = [], [], []
    for a in range(2016, 2027):
        tr = [r for r in fs if r["fecha"][:4] < str(a)]; te = [r for r in fs if r["fecha"][:4] == str(a)]
        if not te: continue
        p, pf = motor_n(tr, te, vars_); T += te; P.append(p); PF.append(pf)
    return T, np.vstack(P), np.concatenate(PF)

def ic_meses(T, d, n=4000, seed=3, nivel=0.95):
    g = defaultdict(list)
    for i, r in enumerate(T): g[r["fecha"][:7]].append(i)
    ks = list(g); rnd = random.Random(seed); res = []
    for _ in range(n):
        idx = [i for k in (rnd.choice(ks) for _ in ks) for i in g[k]]; res.append(d[idx].mean())
    res.sort(); a = (1 - nivel) / 2
    return [round(float(d.mean()), 5), round(res[int(a * n)], 5), round(res[int((1 - a) * n) - 1], 5)]

def comparar(fs, ref, cand):
    T, Pr, pr = hacia_delante(fs, ref); _, Pc, pc = hacia_delante(fs, cand)
    y = np.array([r["clase"] in ("on", "off") for r in T], float)
    br, bc = (pr - y) ** 2, (pc - y) ** 2; rr, _ = M.puntuar(T, Pr); rc, _ = M.puntuar(T, Pc)
    cal = M.calibracion(pc, y); q5 = cal[-1]
    ic = ic_meses(T, bc - br)
    ok = ic[2] < 0 and rc.mean() <= rr.mean() and abs(q5["prevista"] - q5["real"]) <= 3
    return {"n": len(T), "brier_ref": round(br.mean(), 5), "brier_cand": round(bc.mean(), 5), "mejora_%": round(100 * (1 - bc.mean() / br.mean()), 2),
            "dif_IC95_meses": ic, "rps_ref": round(rr.mean(), 5), "rps_cand": round(rc.mean(), 5), "calibracion_cand": cal, "ENTRA": bool(ok)}

def main():
    dias, vix, v3 = M.cargar(); fs = ampliar([r for r in M.pares(dias, vix, v3) if r["fecha"][:4] >= "2007"])
    base = list(M.VARS); out = {}
    # bloque 1
    cand1 = [v for v in base if v != "empleo"] + ["fomc", "cpi", "nfp"]
    out["bloque1_calendario_oficial"] = r1 = comparar(fs, base, cand1)
    ref = cand1 if r1["ENTRA"] else base
    # bloque 2: muestra desde 2011 (con VIX9D)
    fs11 = [r for r in fs if r["fecha"] >= "2011-01-10" and r["x"]["vix9d_vix"] is not None]
    import statistics as st
    a = [r["x"]["vix9d_vix"] for r in fs11]; b = [r["x"]["vix_term"] for r in fs11 if r["x"]["vix_term"] is not None]
    out["corr_vix9d_vix_con_vix_vix3m"] = round(float(np.corrcoef([r["x"]["vix9d_vix"] for r in fs11 if r["x"]["vix_term"] is not None], b)[0, 1]), 3)
    out["bloque2_vix9d_vix"] = r2 = comparar(fs11, ref, ref + ["vix9d_vix"])
    if r2["ENTRA"]: ref = ref + ["vix9d_vix"]; muestra = fs11
    else: muestra = fs
    # bloque 3 y 4 sobre la muestra vigente
    m3 = [r for r in muestra if r["x"]["vvix_log"] is not None]
    out["bloque3_vvix"] = r3 = comparar(m3, ref, ref + ["vvix_log"])
    if r3["ENTRA"]: ref = ref + ["vvix_log"]; muestra = m3
    m4 = [r for r in muestra if r["x"]["skew"] is not None]
    out["bloque4_skew"] = r4 = comparar(m4, ref, ref + ["skew"])
    if r4["ENTRA"]: ref = ref + ["skew"]
    out["referencia_final"] = ref
    json.dump(out, open(os.path.join(AQUI, "paso7_resultados.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()
