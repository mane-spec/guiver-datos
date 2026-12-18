#!/usr/bin/env python3
"""Paso 6 del plan (18-dic-2026): motor 7 reentrenado con la etiqueta v2.1 (20 años) y recalibrado.

Protocolo (el del domingo, como modelo4.py): para cada semana, datos al cierre del viernes (corte) → cada día hábil de la
semana siguiente (h = 1…5). Etiqueta del día objetivo: v2.1 (dias_v21.csv).
Variables (todas conocidas el domingo):
  - VIX al cierre del viernes: log, percentil de 1 año, VIX/VIX3M (VXVCLS, desde dic-2007).
  - Calendario del día objetivo: lunes, viernes, primer día hábil del mes, último día hábil del mes, informe de empleo
    (regla de BLS aproximada: tercer viernes tras la semana que contiene el día 12; puede fallar en festivos) y h1…h5.
  - (FOMC, CPI y subastas solo hay fechas oficiales 2024–2026 en el repo; quedan para el paso 6b.)
Modelo: P(día fuerte) logística. Lado: reparto histórico de los días fuertes (on/off) y de los neutrales, con los días de
entrenamiento (no hay señal del lado demostrada).
Recalibración de Platt con los 5 últimos años del entrenamiento (predichos con un modelo entrenado sin ellos). Se mide con y sin recalibrar.
Validación hacia delante por años: para cada año de 2016 a 2026 se entrena con 2007…año−1. IC 90 % por semanas.
Uso: python3 motor7_v21.py --bajar (en GitHub Actions, baja VXVCLS de FRED) ; python3 motor7_v21.py
"""
import csv, json, os, sys, math, random, datetime as dt, urllib.request, time
from collections import Counter, defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
AQUI = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(AQUI, "..", "2026-12-18-cesta-fx", "datos")
UA = "GuiverResearch-datos/1.0 (+github actions; estudio motor 7 v2.1)"
CLASES = ["on", "lateral alcista", "plano", "lateral bajista", "off"]
VARS = ["vix_log", "vix_pctl", "vix_term", "lunes", "viernes", "inicio_mes", "fin_mes", "empleo", "h1", "h2", "h3", "h4", "h5"]

def bajar():
    os.makedirs(os.path.join(AQUI, "datos"), exist_ok=True)
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=VXVCLS&cosd=2007-01-01&coed=2026-12-17"
    for i in range(3):
        try:
            txt = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read().decode()
            open(os.path.join(AQUI, "datos", "VXVCLS.csv"), "w").write(txt); print("ok VXVCLS", txt.count("\n")); return
        except Exception as e:
            print("reintento", e); time.sleep(5 * (i + 1))

def leer(p):
    out = {}
    for r in list(csv.reader(open(p)))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def empleo(anio, mes):
    """Fecha aproximada del informe de empleo publicado en (anio, mes): referencia = semana (dom–sáb) con el día 12 del mes anterior."""
    am, mm = (anio, mes - 1) if mes > 1 else (anio - 1, 12)
    d12 = dt.date(am, mm, 12); sab = d12 + dt.timedelta(days=(5 - d12.weekday()) % 7)
    return sab + dt.timedelta(days=20)

def cargar():
    dias = [r for r in csv.DictReader(open(os.path.join(AQUI, "dias_v21.csv")))]
    vix = leer(os.path.join(FX, "VIXCLS.csv"))
    p3 = os.path.join(AQUI, "datos", "VXVCLS.csv")
    if not os.path.exists(p3): p3 = os.path.join(AQUI, "..", "2026-12-18-base-historica", "datos", "VXVCLS.csv")
    v3 = leer(p3)
    return dias, vix, v3

def pares(dias, vix, v3):
    fv = sorted(vix); pos = {f: i for i, f in enumerate(fv)}
    fechas = [r["fecha"] for r in dias]; idx = {f: i for i, f in enumerate(fechas)}
    empleos = {empleo(a, m).isoformat() for a in range(2006, 2028) for m in range(1, 13)}
    por_sem = defaultdict(list)
    for r in dias:
        d = dt.date.fromisoformat(r["fecha"]); por_sem[d - dt.timedelta(days=d.weekday())].append(r)
    out = []
    for lun, rs in sorted(por_sem.items()):
        vie = lun - dt.timedelta(days=3)
        k = vie.isoformat(); j = None   # último cierre del VIX hasta el viernes anterior
        lo, hi = 0, len(fv) - 1
        while lo <= hi:
            m = (lo + hi) // 2
            if fv[m] <= k: j = m; lo = m + 1
            else: hi = m - 1
        if j is None or j < 252: continue
        v = vix[fv[j]]; ventana = [vix[fv[t]] for t in range(j - 251, j + 1)]
        base = {"vix_log": math.log(v), "vix_pctl": sum(x <= v for x in ventana) / 252,
                "vix_term": (v / v3[fv[j]]) if fv[j] in v3 else None}
        for h, r in enumerate(sorted(rs, key=lambda x: x["fecha"]), start=1):
            if h > 5: break
            f = r["fecha"]; i = idx[f]; d = dt.date.fromisoformat(f)
            ant = fechas[i - 1] if i > 0 else None; sig = fechas[i + 1] if i + 1 < len(fechas) else None
            x = dict(base, lunes=float(d.weekday() == 0), viernes=float(d.weekday() == 4),
                     inicio_mes=float(ant is not None and ant[5:7] != f[5:7]), fin_mes=float(sig is not None and sig[5:7] != f[5:7]),
                     empleo=float(f in empleos), **{f"h{k}": float(h == k) for k in range(1, 6)})
            out.append({"fecha": f, "semana": lun.isoformat(), "h": h, "x": x, "clase": r["clase"]})
    return out

def matriz(fs, med=None):
    X = np.array([[np.nan if r["x"][v] is None else r["x"][v] for v in VARS] for r in fs], dtype=float)
    if med is None:
        with np.errstate(all='ignore'): med = np.nanmedian(X, 0)
        med = np.where(np.isnan(med), 1.0, med)
    X = np.where(np.isnan(X), med, X); return X, med

def ajustar(train):
    X, med = matriz(train); mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1
    y = np.array([r["clase"] in ("on", "off") for r in train], dtype=int)
    m = LogisticRegression(C=0.3, max_iter=3000).fit((X - mu) / sd, y)
    return {"med": med, "mu": mu, "sd": sd, "m": m}

def p_fuerte(mod, fs):
    X, _ = matriz(fs, mod["med"]); return mod["m"].predict_proba((X - mod["mu"]) / mod["sd"])[:, 1]

def reparto(train):
    c = Counter(r["clase"] for r in train); nf = c["on"] + c["off"]; nn = len(train) - nf
    return c["on"] / nf, np.array([c["lateral alcista"], c["plano"], c["lateral bajista"]]) / nn

def a_clases(pf, q, rep):
    return np.column_stack([pf * q, (1 - pf) * rep[0], (1 - pf) * rep[1], (1 - pf) * rep[2], pf * (1 - q)])

def _logit(p): p = np.clip(p, 1e-4, 1 - 1e-4); return np.log(p / (1 - p)).reshape(-1, 1)

def motor(train, test, recal=True, anios_cal=5):
    """Recalibración de Platt (2 parámetros): los últimos `anios_cal` años del entrenamiento se predicen con un modelo
    entrenado sin ellos y se ajusta p' = σ(a·logit(p) + b). (La isotónica con 3 años se probó y sobreajustaba.)"""
    mod = ajustar(train); pf = p_fuerte(mod, test); cal = None
    if recal:
        anios = sorted({r["fecha"][:4] for r in train}); corte = anios[-anios_cal]
        a = [r for r in train if r["fecha"][:4] < corte]; b = [r for r in train if r["fecha"][:4] >= corte]
        pb = p_fuerte(ajustar(a), b); yb = np.array([r["clase"] in ("on", "off") for r in b], dtype=float)
        cal = LogisticRegression(C=1e6, max_iter=3000).fit(_logit(pb), yb); pf = cal.predict_proba(_logit(pf))[:, 1]
    q, rep = reparto(train)
    return a_clases(pf, q, rep), pf, mod, cal

def puntuar(test, P):
    Y = np.array([np.eye(5)[CLASES.index(r["clase"])] for r in test])
    return (((np.cumsum(P, 1) - np.cumsum(Y, 1)) ** 2)[:, :4].sum(1)) / 4, ((P - Y) ** 2).sum(1)

def bootstrap(test, a, b, n=2000, seed=7):
    g = defaultdict(list)
    for i, r in enumerate(test): g[r["semana"]].append(i)
    ks = list(g); rnd = random.Random(seed); d = a - b; res = []
    for _ in range(n):
        idx = [i for k in (rnd.choice(ks) for _ in ks) for i in g[k]]; res.append(d[idx].mean())
    res.sort(); return [round(float(d.mean()), 4), round(res[int(.05 * n)], 4), round(res[int(.95 * n)], 4)]

def calibracion(pf, y):
    ix = np.argsort(pf); q = len(ix) // 5
    return [{"prevista": round(100 * float(pf[ix[i*q:(i+1)*q if i < 4 else None]].mean()), 1),
             "real": round(100 * float(y[ix[i*q:(i+1)*q if i < 4 else None]].mean()), 1)} for i in range(5)]

def main():
    dias, vix, v3 = cargar(); fs = [r for r in pares(dias, vix, v3) if r["fecha"][:4] >= "2007"]
    test_all, P_raw, P_cal, P_clim, PF_raw, PF_cal, PF_clim = [], [], [], [], [], [], []
    for anio in range(2016, 2027):
        tr = [r for r in fs if r["fecha"][:4] < str(anio)]; te = [r for r in fs if r["fecha"][:4] == str(anio)]
        if not te: continue
        Pr, pr, _, _ = motor(tr, te, recal=False); Pc, pc, _, _ = motor(tr, te, recal=True)
        c = Counter(r["clase"] for r in tr); base = np.array([c[k] / len(tr) for k in CLASES])
        test_all += te; P_raw.append(Pr); P_cal.append(Pc); P_clim.append(np.tile(base, (len(te), 1)))
        PF_raw.append(pr); PF_cal.append(pc); PF_clim.append(np.full(len(te), base[0] + base[4]))
    P_raw, P_cal, P_clim = map(np.vstack, (P_raw, P_cal, P_clim)); PF_raw, PF_cal, PF_clim = map(np.concatenate, (PF_raw, PF_cal, PF_clim))
    y = np.array([r["clase"] in ("on", "off") for r in test_all], dtype=float)
    out = {"pares_prueba": len(test_all), "semanas": len({r["semana"] for r in test_all}),
           "vix_term_disponible_desde": min(v3) if v3 else None}
    for nombre, P, pf in (("motor7_v21_sin_recalibrar", P_raw, PF_raw), ("motor7_v21_recalibrado", P_cal, PF_cal), ("frecuencia", P_clim, PF_clim)):
        rps, br = puntuar(test_all, P); bf = (pf - y) ** 2
        out[nombre] = {"rps": round(float(rps.mean()), 4), "brier_5": round(float(br.mean()), 4), "brier_fuerte": round(float(bf.mean()), 4),
                       "calibracion_dia_fuerte": calibracion(pf, y)}
    rc, bc = puntuar(test_all, P_clim); bfc = (PF_clim - y) ** 2
    for nombre, P, pf in (("motor7_v21_sin_recalibrar", P_raw, PF_raw), ("motor7_v21_recalibrado", P_cal, PF_cal)):
        r, b = puntuar(test_all, P); bf = (pf - y) ** 2
        out[nombre]["menos_frecuencia_IC90"] = {"rps": bootstrap(test_all, r, rc), "brier_5": bootstrap(test_all, b, bc), "brier_fuerte": bootstrap(test_all, bf, bfc)}
        out[nombre]["mejora_brier_fuerte_%"] = round(100 * (1 - bf.mean() / bfc.mean()), 2)
    out["por_h_brier_fuerte"] = {h: {"recalibrado": round(float(((PF_cal - y) ** 2)[[r["h"] == h for r in test_all]].mean()), 4),
                                     "frecuencia": round(float(((PF_clim - y) ** 2)[[r["h"] == h for r in test_all]].mean()), 4)} for h in range(1, 6)}
    _, _, mod, iso = motor(fs, fs[:1], recal=True)
    q, rep = reparto(fs)
    coef = {"vars": VARS, "mediana": mod["med"].tolist(), "media": mod["mu"].tolist(), "desv": mod["sd"].tolist(),
            "intercepto": float(mod["m"].intercept_[0]), "coef": mod["m"].coef_[0].tolist(),
            "platt": {"a": float(iso.coef_[0][0]), "b": float(iso.intercept_[0])},
            "on_si_fuerte": q, "neutral_reparto": dict(zip(["lateral alcista", "plano", "lateral bajista"], rep.tolist())),
            "etiqueta": "v2.1", "pares_entrenamiento": len(fs), "desde": fs[0]["fecha"], "hasta": fs[-1]["fecha"]}
    json.dump(coef, open(os.path.join(AQUI, "motor7_v21_coef.json"), "w"), indent=1)
    out["coeficientes"] = dict(zip(VARS, [round(c, 3) for c in coef["coef"]]))
    json.dump(out, open(os.path.join(AQUI, "motor7_v21_resultados.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: main()
