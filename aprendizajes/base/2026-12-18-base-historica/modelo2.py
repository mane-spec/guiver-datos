#!/usr/bin/env python3
"""Búsqueda del mejor modelo de probabilidades diarias (revisión del método, 18-dic-2026).

Parte de dias.csv (estudio.py) y prueba varios modelos con una validación «hacia delante»: para cada mes
desde enero de 2025 se entrena SOLO con los días anteriores y se predice ese mes. Así nada se evalúa con
datos que el modelo haya visto.

Variables, todas conocidas al cierre de la víspera (las semanales con su retraso de publicación):
  volatilidad: VIX (nivel, percentil de 1 año, cambio 5 días), estructura VIX/VIX 3 meses (VXVCLS),
               volatilidad realizada del S&P de 10 días y prima VIX − realizada
  crédito:     HY en cuatro casos (ampliación mala/benigna, estrechamiento bueno/malo) y cambio del OAS en 5 días
  funding:     SOFR − IORB, ON RRP, cambio de 4 semanas de la TGA
  tipos:       2Y y 10Y en 5 días, pendiente 10Y−2Y
  otros:       petróleo y dólar en 5 días, S&P de la víspera y de 5 días, clase de la víspera,
               día de la semana, inicio/fin de mes, NFCI y STLFSI (semanales)
Modelos: base, logística en dos pasos (solo VIX / v1 / todo), gradient boosting en dos pasos, logística de 3 clases.
Uso: python3 modelo2.py --bajar ; python3 modelo2.py
"""
import csv, json, math, os, sys, time, urllib.request, datetime as dt
from collections import Counter
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

AQUI = os.path.dirname(os.path.abspath(__file__))
EXTRA = {"VXVCLS": "VIX 3 meses", "DGS10": "Treasury 10Y", "T10Y2Y": "10Y−2Y", "DCOILWTICO": "WTI",
         "NFCI": "Chicago Fed NFCI (semanal)", "STLFSI4": "St. Louis Fed estrés financiero (semanal)",
         "BAMLH0A0HYM2EY": "Rentabilidad efectiva HY"}
UA = "GuiverResearch-datos/1.0 (+github actions; estudio base historica, modelo2)"
RETRASO_SEMANAL = {"NFCI": 5, "STLFSI4": 6, "WTREGEN": 1}   # días entre la fecha del dato y su publicación

def bajar():
    for s in EXTRA:
        p = os.path.join(AQUI, "datos", f"{s}.csv")
        if os.path.exists(p) and s == "BAMLH0A0HYM2EY": continue
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2016-01-01&coed=2026-12-17"
        for i in range(3):
            try:
                txt = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read().decode()
                open(p, "w").write(txt); print("ok", s); break
            except Exception as e:
                print("reintento", s, e); time.sleep(5 * (i + 1))

if __name__ == "__main__" and "--bajar" in sys.argv:
    bajar(); sys.exit(0)

def leer(s):
    p = os.path.join(AQUI, "datos", f"{s}.csv"); out = {}
    if not os.path.exists(p): return out
    for r in list(csv.reader(open(p)))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

NOMBRES = ["BAMLH0A0HYM2", "BAMLH0A0HYM2EY", "VIXCLS", "VXVCLS", "SOFR", "IORB", "DGS2", "DGS10", "T10Y2Y", "SP500",
           "DCOILWTICO", "DTWEXBGS", "NFCI", "STLFSI4", "RRPONTSYD", "WTREGEN"]
S = {s: leer(s) for s in NOMBRES}
K = {s: sorted(S[s]) for s in NOMBRES}
import bisect
def valor(s, f, atras=0, retraso=0):
    """Último dato de la serie conocido el día f (con retraso de publicación), o el de 'atras' observaciones antes."""
    lim = (dt.date.fromisoformat(f) - dt.timedelta(days=retraso)).isoformat() if retraso else f
    i = bisect.bisect_right(K[s], lim) - 1 - atras
    return S[s][K[s][i]] if i >= 0 and K[s] else None
def cambio(s, f, n=5, pct=False):
    a, b = valor(s, f, n), valor(s, f)
    if a is None or b is None: return None
    return (b / a - 1) * 100 if pct else (b - a) * 100

dias = list(csv.DictReader(open(os.path.join(AQUI, "dias.csv"))))
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def caso_hy(v):
    do, dy = cambio("BAMLH0A0HYM2", v), cambio("BAMLH0A0HYM2EY", v)
    if do is None or dy is None: return None, do
    if do >= 15: return ("amp_mala" if dy > 0 else "amp_benigna"), do
    if do <= -10: return ("est_bueno" if dy < 0 else "est_malo"), do
    return "sin_cambio", do

filas = []
spx_k = K["SP500"]
for i, r in enumerate(dias):
    if r["resultado"] == "nc" or i < 1: continue
    v, f = r["previo"], r["fecha"]; prev = dias[i - 1]
    vix = valor("VIXCLS", v)
    if vix is None: continue
    j = bisect.bisect_right(spx_k, v) - 1
    rets = [(S["SP500"][spx_k[k]] / S["SP500"][spx_k[k - 1]] - 1) for k in range(max(1, j - 9), j + 1)]
    rv10 = (np.std(rets, ddof=1) * math.sqrt(252) * 100) if len(rets) >= 5 else None
    hist_vix = [S["VIXCLS"][k] for k in K["VIXCLS"][max(0, bisect.bisect_right(K["VIXCLS"], v) - 252): bisect.bisect_right(K["VIXCLS"], v)]]
    v3m = valor("VXVCLS", v)
    caso, do = caso_hy(v)
    so, io = valor("SOFR", v), valor("IORB", v)
    tga, tga4 = valor("WTREGEN", v, 0, 1), valor("WTREGEN", v, 4, 1)
    rrp = valor("RRPONTSYD", v)
    d = dt.date.fromisoformat(f)
    x = {
        "vix_log": math.log(vix), "vix_pctl_1a": sum(1 for h in hist_vix if h <= vix) / len(hist_vix) if hist_vix else None,
        "vix_5d": cambio("VIXCLS", v, 5, True), "vix_term": (vix / v3m) if v3m else None,
        "rv10": rv10, "vrp": (vix - rv10) if rv10 is not None else None,
        "hy_oas_5d": do, "hy_amp_mala": caso == "amp_mala", "hy_amp_benigna": caso == "amp_benigna",
        "hy_est_bueno": caso == "est_bueno", "hy_est_malo": caso == "est_malo",
        "sofr_iorb_pb": (so - io) * 100 if so is not None and io is not None else None,
        "rrp_log": math.log(1 + rrp) if rrp is not None else None,
        "tga_4s_bn": (tga - tga4) / 1000 if tga is not None and tga4 is not None else None,
        "d2y_5d": cambio("DGS2", v), "d10y_5d": cambio("DGS10", v), "curva": valor("T10Y2Y", v),
        "wti_5d": cambio("DCOILWTICO", v, 5, True), "usd_5d": cambio("DTWEXBGS", v, 5, True),
        "spx_previo": num(prev["spx_pct"]), "spx_previo_abs": abs(num(prev["spx_pct"]) or 0), "spx_5d": cambio("SP500", v, 5, True),
        "previo_on": prev["resultado"] == "on", "previo_off": prev["resultado"] == "off",
        "lunes": d.weekday() == 0, "viernes": d.weekday() == 4,
        "inicio_mes": f[:7] != v[:7], "fin_mes": i + 1 < len(dias) and dias[i + 1]["fecha"][:7] != f[:7],
        "nfci": valor("NFCI", v, 0, RETRASO_SEMANAL["NFCI"]), "stlfsi": valor("STLFSI4", v, 0, RETRASO_SEMANAL["STLFSI4"]),
    }
    x = {k: (float(val) if val is not None else None) for k, val in x.items()}
    ld = 1 if (r["resultado"] == "on" or r["tramo"] == "lateral alcista") else 0 if (r["resultado"] == "off" or r["tramo"] == "lateral bajista") else None
    filas.append({"fecha": f, "res": r["resultado"], "tramo": r["tramo"], "lado": ld, "x": x})

CONJUNTOS = {
    "solo_vix": ["vix_log", "vix_pctl_1a", "vix_5d", "vix_term", "rv10", "vrp"],
    "v1": ["vix_log", "vix_5d", "hy_amp_mala", "hy_amp_benigna", "hy_est_bueno", "hy_est_malo", "sofr_iorb_pb", "d2y_5d",
           "spx_previo", "spx_previo_abs", "previo_on", "previo_off", "viernes", "lunes", "inicio_mes", "fin_mes"],
}
CONJUNTOS["todo"] = list(filas[0]["x"].keys())
CONJUNTOS["vix_credito_calendario"] = CONJUNTOS["solo_vix"] + ["hy_oas_5d", "hy_amp_mala", "hy_est_bueno", "hy_est_malo",
                                      "d2y_5d", "spx_previo", "spx_previo_abs", "viernes", "inicio_mes", "fin_mes"]

def matriz(fs, claves, med=None):
    X = np.array([[np.nan if r["x"][k] is None else r["x"][k] for k in claves] for r in fs], dtype=float)
    if med is None: med = np.nanmedian(X, axis=0); med = np.where(np.isnan(med), 0.0, med)
    X = np.where(np.isnan(X), med, X)
    return X, med

O = {"on": (1, 0, 0), "neu": (0, 1, 0), "off": (0, 0, 1)}
SUAVE = {"lateral bajista": (0, .75, .25), "lateral alcista": (.25, .75, 0)}
def objetivo(r): return (SUAVE.get(r["tramo"]) if r["res"] == "neu" else None) or O[r["res"]]

def metricas(fs, P):
    P = np.asarray(P); bl = rps = 0; ok = n = okf = nf = 0; bp = 0
    for r, p in zip(fs, P):
        t = objetivo(r); bl += sum((p[i] - t[i]) ** 2 for i in range(3))
        bp += sum((p[i] - O[r["res"]][i]) ** 2 for i in range(3))
        c1 = p[0] - t[0]; c2 = p[0] + p[1] - t[0] - t[1]; rps += (c1 * c1 + c2 * c2) / 2
        if abs(p[0] - p[2]) > 1e-9 and r["lado"] is not None:
            n += 1; ok += (p[0] > p[2]) == (r["lado"] == 1)
            if r["res"] in ("on", "off"): nf += 1; okf += (p[0] > p[2]) == (r["res"] == "on")
    k = len(fs)
    return {"brier_lat": round(bl / k, 4), "brier": round(bp / k, 4), "rps": round(rps / k, 4),
            "dir_lat_pct": round(100 * ok / n, 1) if n else None, "dir_lat": f"{ok}/{n}",
            "dir_fuertes_pct": round(100 * okf / nf, 1) if nf else None, "dir_fuertes": f"{okf}/{nf}",
            "media_on_off": [round(float(P[:, 0].mean()) * 100, 1), round(float(P[:, 2].mean()) * 100, 1)]}

def dos_pasos(tipo, claves):
    def ajustar_predecir(train, test):
        Xtr, med = matriz(train, claves); Xte, _ = matriz(test, claves, med)
        mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1
        Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
        ym = np.array([r["res"] in ("on", "off") for r in train], dtype=int)
        il = [i for i, r in enumerate(train) if r["lado"] is not None]; yl = np.array([train[i]["lado"] for i in il])
        if tipo == "log":
            mm = LogisticRegression(C=0.3, max_iter=2000); ml = LogisticRegression(C=0.3, max_iter=2000)
        else:
            mm = HistGradientBoostingClassifier(max_depth=2, max_iter=150, learning_rate=0.05, l2_regularization=1.0, min_samples_leaf=25)
            ml = HistGradientBoostingClassifier(max_depth=2, max_iter=150, learning_rate=0.05, l2_regularization=1.0, min_samples_leaf=25)
        mm.fit(Xtr, ym); ml.fit(Xtr[il], yl)
        pm = mm.predict_proba(Xte)[:, 1]; pu = ml.predict_proba(Xte)[:, 1]
        return np.column_stack([pm * pu, 1 - pm, pm * (1 - pu)]), (mm, ml)
    return ajustar_predecir

def multinomial(claves):
    def ajustar_predecir(train, test):
        Xtr, med = matriz(train, claves); Xte, _ = matriz(test, claves, med)
        mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1
        y = np.array([{"on": 0, "neu": 1, "off": 2}[r["res"]] for r in train])
        m = LogisticRegression(C=0.3, max_iter=3000).fit((Xtr - mu) / sd, y)
        p = m.predict_proba((Xte - mu) / sd); orden = list(m.classes_)
        return np.column_stack([p[:, orden.index(0)], p[:, orden.index(1)], p[:, orden.index(2)]]), m
    return ajustar_predecir

def base_train(train, test):
    c = Counter(r["res"] for r in train); n = len(train)
    return np.tile([c["on"] / n, c["neu"] / n, c["off"] / n], (len(test), 1)), None

MODELOS = {"base (frecuencia pasada)": base_train,
           "logística 2 pasos · solo VIX": dos_pasos("log", CONJUNTOS["solo_vix"]),
           "logística 2 pasos · v1 (la de antes)": dos_pasos("log", CONJUNTOS["v1"]),
           "logística 2 pasos · VIX + crédito + calendario": dos_pasos("log", CONJUNTOS["vix_credito_calendario"]),
           "logística 2 pasos · todo": dos_pasos("log", CONJUNTOS["todo"]),
           "boosting 2 pasos · todo": dos_pasos("gbm", CONJUNTOS["todo"]),
           "logística 3 clases · todo": multinomial(CONJUNTOS["todo"])}

def hacia_delante(fn, desde="2025-01"):
    meses = sorted({r["fecha"][:7] for r in filas if r["fecha"][:7] >= desde})
    test_all, P_all = [], []
    for m in meses:
        train = [r for r in filas if r["fecha"][:7] < m]; test = [r for r in filas if r["fecha"][:7] == m]
        if len(train) < 200 or not test: continue
        P, _ = fn(train, test); test_all += test; P_all += list(P)
    return test_all, np.array(P_all)

def terciles(fs, P, col):
    v = P[:, 0] + P[:, 2] if col == "mov" else P[:, 0] / np.maximum(P[:, 0] + P[:, 2], 1e-9)
    idx = np.argsort(v); q = len(idx) // 3; out = {}
    for nom, a, b in (("bajo", 0, q), ("medio", q, 2 * q), ("alto", 2 * q, len(idx))):
        sel = [fs[i] for i in idx[a:b]]; c = Counter(r["res"] for r in sel); l = Counter(r["lado"] for r in sel); n = len(sel)
        out[nom] = {"n": n, "on": round(100 * c["on"] / n, 1), "neu": round(100 * c["neu"] / n, 1), "off": round(100 * c["off"] / n, 1),
                    "sube": l[1], "baja": l[0], "plano": l[None]}
    return out

def main():
    res = {"dias": len(filas), "test": {}, "por_ano": {}}
    mejor = None
    for nom, fn in MODELOS.items():
        fs, P = hacia_delante(fn)
        res["test"][nom] = metricas(fs, P)
        res["por_ano"][nom] = {a: metricas([r for r in fs if r["fecha"][:4] == a], P[[r["fecha"][:4] == a for r in fs]]) for a in ("2025", "2026")}
        if mejor is None or res["test"][nom]["brier_lat"] < res["test"][mejor[0]]["brier_lat"]: mejor = (nom, fs, P)
        print(nom, res["test"][nom])
    nom, fs, P = mejor
    res["mejor"] = nom
    res["mejor_terciles_movimiento"] = terciles(fs, P, "mov"); res["mejor_terciles_lado"] = terciles(fs, P, "lado")
    # importancia de variables: logística «todo» entrenada con todo hasta 2025-12, coeficientes estandarizados
    claves = CONJUNTOS["todo"]; train = [r for r in filas if r["fecha"] < "2026-01-01"]
    _, (mm, ml) = dos_pasos("log", claves)(train, train[:1])
    res["coef_movimiento"] = dict(sorted(zip(claves, [round(float(c), 3) for c in mm.coef_[0]]), key=lambda t: -abs(t[1])))
    res["coef_lado_sube"] = dict(sorted(zip(claves, [round(float(c), 3) for c in ml.coef_[0]]), key=lambda t: -abs(t[1])))
    json.dump(res, open(os.path.join(AQUI, "modelo2_resultados.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# Búsqueda del mejor modelo (validación hacia delante, mes a mes desde ene-2025)", "",
         f'{res["dias"]} días con datos. Cada mes se predice con un modelo entrenado solo con los días anteriores.', "",
         "| Modelo | Brier con laterales | Brier | RPS | Dirección con laterales | Dirección días fuertes | media on/off |", "|---|---|---|---|---|---|---|"]
    for k, v in res["test"].items():
        L.append(f'| {k} | {v["brier_lat"]} | {v["brier"]} | {v["rps"]} | {v["dir_lat"]} ({v["dir_lat_pct"]} %) | {v["dir_fuertes"]} ({v["dir_fuertes_pct"]} %) | {v["media_on_off"]} |')
    L += ["", "## Por año (Brier con laterales · dirección con laterales)", "", "| Modelo | 2025 | 2026 |", "|---|---|---|"]
    for k, v in res["por_ano"].items():
        L.append(f'| {k} | {v["2025"]["brier_lat"]} · {v["2025"]["dir_lat_pct"]} % | {v["2026"]["brier_lat"]} · {v["2026"]["dir_lat_pct"]} % |')
    L += ["", f'## Mejor por Brier con laterales: {res["mejor"]}', "", "| Tercil de P(movimiento) | n | on % | neu % | off % |", "|---|---|---|---|---|"]
    for k, v in res["mejor_terciles_movimiento"].items(): L.append(f'| {k} | {v["n"]} | {v["on"]} | {v["neu"]} | {v["off"]} |')
    L += ["", "| Tercil de inclinación alcista | n | suben | bajan | planos |", "|---|---|---|---|---|"]
    for k, v in res["mejor_terciles_lado"].items(): L.append(f'| {k} | {v["n"]} | {v["sube"]} | {v["baja"]} | {v["plano"]} |')
    L += ["", "## Variables que más pesan (logística «todo», entrenada hasta dic-2025, estandarizadas)", "", "| Movimiento | coef | | Lado (sube) | coef |", "|---|---|---|---|---|"]
    a, b = list(res["coef_movimiento"].items()), list(res["coef_lado_sube"].items())
    for i in range(12): L.append(f"| {a[i][0]} | {a[i][1]} | | {b[i][0]} | {b[i][1]} |")
    open(os.path.join(AQUI, "modelo2_resultados.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    main()
