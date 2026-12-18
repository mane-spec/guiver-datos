#!/usr/bin/env python3
"""¿Se puede decir «hoy es probable un día bajista/alcista» con una definición amplia? (pregunta del usuario, 18-dic-2026)
Lado amplio: bajista = off + lateral bajista; alcista = on + lateral alcista; plano aparte. Datos de la VÍSPERA (cierre del
día anterior): VIX log y percentil, VIX/VIX3M, VIX9D/VIX, cambio del VIX 1 y 5 días, nota/forex/bolsa de la víspera y suma de
5 días, día de la semana, inicio/fin de mes. Logística multinomial (bajista/plano/alcista), hacia delante por años 2016–2026.
Mide: acierto del lado frente a «siempre alcista», y en el 10 % / 20 % de días más «bajistas» y más «alcistas» según el
modelo, qué pasó de verdad."""
import csv, json, os, math, bisect, datetime as dt, numpy as np
from sklearn.linear_model import LogisticRegression
AQUI = os.path.dirname(os.path.abspath(__file__))
DD = os.path.join(AQUI, "..", "2026-12-18-datos-opciones-calendario")
dias = list(csv.DictReader(open(os.path.join(AQUI, "dias_v21.csv"))))
op = {r["fecha"]: r for r in csv.DictReader(open(os.path.join(DD, "opciones.csv")))}; fo = sorted(op)
def asof(f, k):
    i = bisect.bisect_left(fo, f) - 1
    while i >= 0 and not op[fo[i]][k]: i -= 1
    return float(op[fo[i]][k]) if i >= 0 else None
lado = lambda c: 0 if c in ("off", "lateral bajista") else 2 if c in ("on", "lateral alcista") else 1
X, Y, F = [], [], []
vix = {f: float(op[f]["vix"]) for f in fo if op[f]["vix"]}; fv = sorted(vix)
for i in range(6, len(dias)):
    f = dias[i]["fecha"]
    if f < "2011-02-01": continue
    v = asof(f, "vix"); v3 = asof(f, "vix3m"); v9 = asof(f, "vix9d")
    j = bisect.bisect_left(fv, f) - 1
    if None in (v, v3, v9) or j < 260: continue
    ventana = [vix[x] for x in fv[j - 251:j + 1]]
    prev = dias[i - 1]; p5 = dias[i - 5:i]; d = dt.date.fromisoformat(f)
    x = [math.log(v), sum(t <= v for t in ventana) / 252, v / v3, v9 / v, math.log(v / vix[fv[j - 1]]), math.log(v / vix[fv[j - 5]]),
         float(prev["nota"]), float(prev["forex"]), float(prev["rv"]), sum(float(r["nota"]) for r in p5),
         d.weekday() == 0, d.weekday() == 4, dias[i - 1]["fecha"][5:7] != f[5:7], i + 1 < len(dias) and dias[i + 1]["fecha"][5:7] != f[5:7]]
    X.append(x); Y.append(lado(dias[i]["clase"])); F.append(f)
X, Y, F = np.array(X, float), np.array(Y), np.array(F)
P = np.zeros((len(Y), 3)); te_mask = F >= "2016"
for a in range(2016, 2027):
    tr = F < str(a); te = (F >= str(a)) & (F < str(a + 1))
    if not te.any(): continue
    mu, sd = X[tr].mean(0), X[tr].std(0); sd[sd == 0] = 1
    m = LogisticRegression(C=0.3, max_iter=3000).fit((X[tr] - mu) / sd, Y[tr]); P[te] = m.predict_proba((X[te] - mu) / sd)
Pt, Yt = P[te_mask], Y[te_mask]; clases = ["bajista", "plano", "alcista"]
out = {"dias": int(te_mask.sum()), "real_%": {c: round(100 * float(np.mean(Yt == k)), 1) for k, c in enumerate(clases)}}
dirm = Yt != 1
out["acierto_lado_%"] = round(100 * float(np.mean((Pt[dirm, 2] > Pt[dirm, 0]) == (Yt[dirm] == 2))), 1)
out["siempre_alcista_%"] = round(100 * float(np.mean(Yt[dirm] == 2)), 1)
for nombre, k in (("bajista", 0), ("alcista", 2)):
    s = Pt[:, k] - Pt[:, 2 - k]; ix = np.argsort(s)
    for frac in (0.1, 0.2):
        sel = ix[-int(frac * len(ix)):]
        out[f"top{int(frac*100)}%_mas_{nombre}"] = {"P_prevista_%": round(100 * float(Pt[sel, k].mean()), 1),
                                                 "real": {c: round(100 * float(np.mean(Yt[sel] == j)), 1) for j, c in enumerate(clases)},
                                                 "off_%": round(100 * float(np.mean([dias_c == "off" for dias_c in [None]])), 1) if False else None}
out["P_bajista_rango_%"] = [round(100 * float(np.percentile(Pt[:, 0], q)), 1) for q in (0, 10, 50, 90, 100)]
out["P_alcista_rango_%"] = [round(100 * float(np.percentile(Pt[:, 2], q)), 1) for q in (0, 10, 50, 90, 100)]
json.dump(out, open(os.path.join(AQUI, "lado_amplio.json"), "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
