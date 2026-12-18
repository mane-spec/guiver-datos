import csv, math, os, json, datetime as dt
D = "/home/claude/guiver-datos/aprendizajes/base/2026-12-18-cesta-fx/datos"
def leer(s): return {r[0]: float(r[1]) for r in list(csv.reader(open(f"{D}/{s}.csv")))[1:] if r[1] not in ("", ".")}
s = {k: leer(v) for k, v in dict(EUR="DEXUSEU", GBP="DEXUSUK", AUD="DEXUSAL", NZD="DEXUSNZ", JPY="DEXJPUS", CHF="DEXSZUS", CAD="DEXCAUS").items()}
inv = {"JPY", "CHF", "CAD"}
def usd_val(c, f):
    if c == "USD": return 1.0
    ser = s[c]; k = max(x for x in ser if x <= f); v = ser[k]
    return 1 / v if c in inv else v
C = ["USD", "EUR", "GBP", "CHF", "CAD", "JPY", "AUD", "NZD"]
def fuerza(f0, f1):
    r = {c: math.log(usd_val(c, f1) / usd_val(c, f0)) * 100 for c in C}; m = sum(r.values()) / 8
    return {c: (r[c] - m) * 8 / 7 for c in C}
def par(p, f0, f1): return math.log((usd_val(p[:3], f1) / usd_val(p[3:], f1)) / (usd_val(p[:3], f0) / usd_val(p[3:], f0))) * 100
SEM = {  # informe: (viernes base, viernes fin), sesgos, trades
 "08nov": ("2026-11-06", "2026-11-13", dict(USD=-1, EUR=0, GBP=1, CHF=0, CAD=-1, JPY=0, AUD=0, NZD=1), {"GBPUSD": 1, "GBPCAD": 1, "USDCHF": -1}),
 "15nov": ("2026-11-13", "2026-11-20", dict(USD=1, EUR=-1, GBP=1, CHF=1, CAD=1, JPY=1, AUD=0, NZD=0), {"EURCAD": -1, "EURGBP": -1, "GBPNZD": 1}),
 "22nov": ("2026-11-20", "2026-11-27", dict(USD=0, EUR=0, GBP=-1, CHF=1, CAD=-1, JPY=0, AUD=-1, NZD=0), {}),
 "29nov": ("2026-11-27", "2026-12-04", dict(USD=-1, EUR=-1, GBP=0, CHF=-1, CAD=1, JPY=0, AUD=-1, NZD=-1), {"EURJPY": -1, "EURCAD": -1, "NZDCAD": 1, "GBPCHF": 1}),
 "06dic": ("2026-12-04", "2026-12-11", dict(USD=-1, EUR=-1, GBP=-1, CHF=0, CAD=1, JPY=0, AUD=-1, NZD=-1), {"EURGBP": -1}),
}
tot = ok = tt = tok = mom_ok = mom_n = 0; filas = []; prev = None
for k, (f0, f1, ses, tr) in SEM.items():
    fz = fuerza(f0, f1); fprev = fuerza((dt.date.fromisoformat(f0) - dt.timedelta(days=7)).isoformat(), f0)
    for c, v in ses.items():
        if v == 0: continue
        hit = (fz[c] > 0) == (v > 0); tot += 1; ok += hit
        mom_n += 1; mom_ok += (fz[c] > 0) == (fprev[c] > 0)
        filas.append([k, c, "+" if v > 0 else "-", round(fz[c], 2), hit])
    for p, v in tr.items():
        x = par(p, f0, f1); hit = (x > 0) == (v > 0); tt += 1; tok += hit
        filas.append([k, p, "long" if v > 0 else "short", round(x, 2), hit])
for f in filas: print(*f)
print(f"sesgos con lado: {ok}/{tot} = {100*ok/tot:.0f}%  | inercia (misma dirección que la semana anterior, mismas divisas): {mom_ok}/{mom_n}")
print(f"trades: {tok}/{tt}")
