#!/usr/bin/env python3
"""Etiqueta v2.1 del día y comparación de etiquetas con el mismo modelo (consejo del 18-dic-2026).

Correcciones sobre la v2b (etiqueta_v2.py):
  - Días: los que tienen bolsa (Nasdaq) y forex (H.10) a la vez; ya no se exige el VIX. Si un mercado cierra (festivo de uno
    solo), su cambio se acumula hasta el siguiente día común.
  - Escalas: cada bloque (forex = media de 7 pares; renta variable = media de Nasdaq y S&P) se reescala por su propia σ de
    las 60 sesiones anteriores, para que los umbrales signifiquen lo mismo en los dos.
  - Crédito (Baa − 10Y) solo como veto: no puede ir claramente en contra (z ≤ −0,5 en un on / ≥ +0,5 en un off). No suma a la nota.
  - nota = 0,5·forex + 0,5·renta variable. Día fuerte si |nota| ≥ U, forex y renta variable del mismo lado (≥ 0,25) y sin veto.
    U se fija con 2007–2015 (periodo de calibración) para que los días fuertes sean el mismo % que en la v1 de esos años;
    se mide también con U ± 0,05 (robustez). Laterales con ±0,25·U/0,75.
Comparación (mismo modelo para cada etiqueta, entrena 2007–2015, mide 2016–2026, datos de la víspera):
  - modelo: P(día fuerte) logística con VIX (log, percentil 1 año, cambio 5 días), volatilidad realizada del Nasdaq 10 días,
    |nota| y clase de la víspera, lunes, viernes, inicio y fin de mes; P(on | fuerte) logística con lo mismo; neutrales por
    reparto histórico. Referencias: frecuencia histórica de cada clase y «repetir la víspera» (50 % clase de ayer + 50 % frecuencia).
  - métricas: RPS (5 clases ordenadas) y Brier, y su mejora frente a la frecuencia histórica de la propia etiqueta
    (las etiquetas tienen repartos distintos, así que se comparan mejoras, no valores brutos). IC 90 % por semanas.
Uso: python3 etiqueta_v21.py
"""
import csv, json, os, sys, math, statistics as st, random
from collections import Counter, defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "2026-12-18-cesta-fx")); sys.path.insert(0, AQUI)
import estudio_fx as E
import etiqueta_v2 as V2
CLASES = ["on", "lateral alcista", "plano", "lateral bajista", "off"]

class Z:
    def __init__(self): self.h = defaultdict(list)
    def __call__(self, nombre, x, signo=1, minimo=20):
        h = self.h[nombre]
        if x is None: return None
        out = None
        if len(h) >= minimo:
            sd = st.pstdev(h[-60:]) or None
            if sd: out = max(-3.0, min(3.0, signo * x / sd))
        h.append(x); return out

def bloques():
    d, fx, pu, _ = E.construir()
    dias = sorted(set(d["NASDAQCOM"]) & set(d["DEXUSEU"]))
    signos = E.calibrar_signos(fx, d["NASDAQCOM"], dias)
    pares = [k for k, v in signos.items() if abs(v["corr"]) >= 0.2 and k != "USD_amplio"]
    z, zb = Z(), Z()
    out = []
    for i in range(1, len(dias)):
        f0, f1 = dias[i - 1], dias[i]
        zfx = [v for v in (z(k, E.ret(fx[k], f0, f1), signos[k]["signo"]) for k in pares) if v is not None]
        rvz = [v for v in (z("NQ", E.ret(d["NASDAQCOM"], f0, f1)), z("SP", E.ret(d["SP500"], f0, f1))) if v is not None]
        cr = z("BAA", E.ret(d["BAA10Y"], f0, f1, pct=False), -1)
        fxm = sum(zfx) / len(zfx) if len(zfx) >= 3 else None
        rvm = sum(rvz) / len(rvz) if rvz else None
        fxs = zb("FXB", fxm) if fxm is not None else None
        rvs = zb("RVB", rvm) if rvm is not None else None
        if fxs is None or rvs is None: continue
        out.append({"fecha": f1, "forex": fxs, "rv": rvs, "credito": cr if cr is not None else 0.0,
                    "nq_pct": E.ret(d["NASDAQCOM"], f0, f1), "vix_previo": d["VIXCLS"].get(f0)})
    return out, d

def etiquetar(b, U):
    L = 0.25 * U / 0.75
    filas = []
    for r in b:
        nota = 0.5 * r["forex"] + 0.5 * r["rv"]
        on = nota >= U and r["forex"] >= 0.25 and r["rv"] >= 0.25 and r["credito"] > -0.5
        off = nota <= -U and r["forex"] <= -0.25 and r["rv"] <= -0.25 and r["credito"] < 0.5
        c = "on" if on else "off" if off else "lateral alcista" if nota >= L else "lateral bajista" if nota <= -L else "plano"
        filas.append({**r, "nota": round(nota, 3), "clase": c})
    return filas

def fijar_U(b, objetivo):
    cal = [r for r in b if "2007" <= r["fecha"][:4] <= "2015"]
    mejor = None
    for U in np.arange(0.6, 1.6, 0.01):
        f = etiquetar(cal, U); p = sum(x["clase"] in ("on", "off") for x in f) / len(f)
        if mejor is None or abs(p - objetivo) < abs(mejor[1] - objetivo): mejor = (round(float(U), 2), p)
    return mejor

def v1_filas():
    filas, _ = V2.etiquetas("v1"); m = {"neu": None}
    return [{"fecha": f["fecha"], "nota": f["nota"], "clase": f["resultado"] if f["resultado"] != "neu" else
             (f["tramo"] if f["tramo"] != "plano" else "plano")} for f in filas]

def v2b_filas():
    filas, _ = V2.etiquetas("v2b")
    return [{"fecha": f["fecha"], "nota": f["nota"], "clase": f["resultado"] if f["resultado"] != "neu" else f["tramo"]} for f in filas]

# ---------- variables de la víspera (comunes a todas las etiquetas) ----------
def variables(d):
    vix = d["VIXCLS"]; nq = d["NASDAQCOM"]; fv = sorted(vix); fn = sorted(nq)
    feat = {}
    for i, f in enumerate(fv):
        if i < 252: continue
        v = vix[f]; ventana = [vix[x] for x in fv[i - 251:i + 1]]
        feat[f] = {"vix_log": math.log(v), "vix_pctl": sum(x <= v for x in ventana) / len(ventana),
                   "vix_5d": math.log(v / vix[fv[i - 5]])}
    rv = {}
    for i, f in enumerate(fn):
        if i < 11: continue
        r = [math.log(nq[fn[j]] / nq[fn[j - 1]]) for j in range(i - 9, i + 1)]
        rv[f] = st.pstdev(r) * math.sqrt(252)
    return feat, rv

def dataset(filas, feat, rv):
    out = []
    for i in range(1, len(filas)):
        ay, hoy = filas[i - 1], filas[i]
        f = feat.get(ay["fecha"]); r = rv.get(ay["fecha"])
        if f is None or r is None: continue
        import datetime as dt
        dh = dt.date.fromisoformat(hoy["fecha"]); da = dt.date.fromisoformat(ay["fecha"])
        sig = filas[i + 1]["fecha"] if i + 1 < len(filas) else None
        x = [f["vix_log"], f["vix_pctl"], f["vix_5d"], r, abs(ay["nota"]), ay["clase"] in ("on", "off"),
             ay["clase"] == "on", ay["clase"] == "off", dh.weekday() == 0, dh.weekday() == 4,
             dh.month != da.month, sig is not None and sig[5:7] != hoy["fecha"][5:7]]
        out.append({"fecha": hoy["fecha"], "x": np.array(x, dtype=float), "clase": hoy["clase"], "previa": ay["clase"]})
    return out

def clim(train):
    c = Counter(r["clase"] for r in train); n = len(train)
    return np.array([c[k] / n for k in CLASES])

def modelo(train, test):
    X = np.array([r["x"] for r in train]); mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1
    Xs = (X - mu) / sd
    yf = np.array([r["clase"] in ("on", "off") for r in train], dtype=int)
    mf = LogisticRegression(C=0.3, max_iter=3000).fit(Xs, yf)
    fu = yf == 1
    ml = LogisticRegression(C=0.3, max_iter=3000).fit(Xs[fu], np.array([r["clase"] == "on" for r in train])[fu].astype(int))
    c = Counter(r["clase"] for r in train if r["clase"] not in ("on", "off")); nn = sum(c.values())
    rep = np.array([c["lateral alcista"], c["plano"], c["lateral bajista"]]) / nn
    T = (np.array([r["x"] for r in test]) - mu) / sd
    pf = mf.predict_proba(T)[:, 1]; po = ml.predict_proba(T)[:, 1]
    return np.column_stack([pf * po, (1 - pf) * rep[0], (1 - pf) * rep[1], (1 - pf) * rep[2], pf * (1 - po)]), pf

def persistencia(train, test):
    b = clim(train)
    return np.array([0.5 * b + 0.5 * np.eye(5)[CLASES.index(r["previa"])] for r in test])

def puntuar(test, P):
    Y = np.array([np.eye(5)[CLASES.index(r["clase"])] for r in test])
    rps = (((np.cumsum(P, 1) - np.cumsum(Y, 1)) ** 2)[:, :4].sum(1)) / 4
    brier = ((P - Y) ** 2).sum(1)
    return rps, brier

def semana(f):
    import datetime as dt
    return dt.date.fromisoformat(f).isocalendar()[:2]

def bootstrap(test, a, b, n=2000, seed=1):
    g = defaultdict(list)
    for i, r in enumerate(test): g[semana(r["fecha"])].append(i)
    ks = list(g); rnd = random.Random(seed); d = a - b; res = []
    for _ in range(n):
        idx = [i for k in (rnd.choice(ks) for _ in ks) for i in g[k]]
        res.append(d[idx].mean())
    res.sort()
    return [round(float(d.mean()), 4), round(res[int(0.05 * n)], 4), round(res[int(0.95 * n)], 4)]

def evaluar(nombre, filas, feat, rv):
    ds = dataset(filas, feat, rv)
    train = [r for r in ds if "2007" <= r["fecha"][:4] <= "2015"]; test = [r for r in ds if r["fecha"][:4] >= "2016"]
    P, pf = modelo(train, test); C = np.tile(clim(train), (len(test), 1)); Q = persistencia(train, test)
    out = {"n_train": len(train), "n_test": len(test), "reparto_test": {k: round(100 * sum(r["clase"] == k for r in test) / len(test), 1) for k in CLASES}}
    sm = puntuar(test, P); sc = puntuar(test, C); sq = puntuar(test, Q)
    for j, met in enumerate(("rps", "brier")):
        out[met] = {"modelo": round(float(sm[j].mean()), 4), "frecuencia": round(float(sc[j].mean()), 4), "repetir_vispera": round(float(sq[j].mean()), 4),
                    "mejora_modelo_%": round(100 * (1 - sm[j].mean() / sc[j].mean()), 2),
                    "modelo_menos_frecuencia_IC90": bootstrap(test, sm[j], sc[j])}
    fuerte = np.array([r["clase"] in ("on", "off") for r in test])
    ix = np.argsort(pf); q = len(ix) // 5
    out["calibracion_dia_fuerte"] = [{"prevista": round(100 * float(pf[ix[i*q:(i+1)*q if i < 4 else None]].mean()), 1),
                                      "real": round(100 * float(fuerte[ix[i*q:(i+1)*q if i < 4 else None]].mean()), 1)} for i in range(5)]
    on_f = [P[i, 0] / (P[i, 0] + P[i, 4]) for i in range(len(test)) if fuerte[i]]
    real_on = [test[i]["clase"] == "on" for i in range(len(test)) if fuerte[i]]
    acierto = np.mean([(p >= 0.5) == y for p, y in zip(on_f, real_on)])
    out["lado_en_dias_fuertes"] = {"n": int(fuerte.sum()), "acierto_%": round(100 * float(acierto), 1),
                                   "siempre_on_%": round(100 * float(np.mean(real_on)), 1),
                                   "error_estandar_pts": round(100 * math.sqrt(0.25 / max(1, fuerte.sum())), 1)}
    return out

def main():
    b, d = bloques()
    v1 = v1_filas()
    cal_v1 = [r for r in v1 if "2007" <= r["fecha"][:4] <= "2015"]
    obj = sum(r["clase"] in ("on", "off") for r in cal_v1) / len(cal_v1)
    U, p = fijar_U(b, obj)
    res = {"U": U, "objetivo_dias_fuertes_2007_2015": round(100 * obj, 1)}
    etiq = {"v1": v1, "v2b": v2b_filas(), f"v2.1 (U={U})": etiquetar(b, U),
            f"v2.1 (U={round(U - 0.05, 2)})": etiquetar(b, U - 0.05), f"v2.1 (U={round(U + 0.05, 2)})": etiquetar(b, U + 0.05)}
    feat, rv = variables(d)
    res["reparto"] = {}; res["evaluacion"] = {}
    for k, filas in etiq.items():
        c = Counter(r["clase"] for r in filas); n = len(filas)
        res["reparto"][k] = {"n": n, **{c2: round(100 * c[c2] / n, 1) for c2 in CLASES}}
        res["evaluacion"][k] = evaluar(k, filas, feat, rv)
    principal = etiq[f"v2.1 (U={U})"]
    with open(os.path.join(AQUI, "dias_v21.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["fecha", "clase", "nota", "forex", "rv", "credito", "nq_pct", "vix_previo"])
        w.writeheader(); [w.writerow({k: r[k] for k in w.fieldnames}) for r in principal]
    m1 = {r["fecha"]: r["clase"] for r in v1}; com = [r for r in principal if r["fecha"] in m1]
    gr = lambda c: "on" if c == "on" else "off" if c == "off" else "neu"
    res["v1_a_v21"] = {"dias": len(com), "iguales_3_clases": sum(gr(m1[r["fecha"]]) == gr(r["clase"]) for r in com)}
    json.dump(res, open(os.path.join(AQUI, "resultados_v21.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()
