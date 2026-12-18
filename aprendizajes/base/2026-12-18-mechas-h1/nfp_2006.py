"""Preregistro 2b: NFP 2006-2020 con DTWEXBGS (fijación de las 12:00 de NY)."""
import csv, json, datetime as dt
from math import comb
S = {}
for r in csv.DictReader(open('../2026-12-18-caso-a-caso/datos/DTWEXBGS.csv')):
    k = list(r.keys()); v = r[k[1]]
    if v not in ('', '.'): S[r[k[0]]] = float(v)
F = sorted(S)
nfp = sorted({r['fecha'] for r in csv.DictReader(open('../2026-12-18-biblioteca/biblioteca.csv')) if r['tipo'] == 'nfp' and '2006-01-01' <= r['fecha'] < '2021-02-01'})
def medida(d):
    if d not in S: return None
    i = F.index(d); prev = F[i-1]
    x = dt.date.fromisoformat(d); viernes = (x - dt.timedelta(days=(x.weekday() - 4) % 7 or 7)).isoformat()
    base = [f for f in F if f <= viernes]
    if not base: return None
    pre = S[prev] - S[base[-1]]; reac = S[d] - S[prev]
    if pre == 0 or reac == 0 or prev <= base[-1]: return None
    return (pre > 0) != (reac > 0)
ev = [m for m in (medida(d) for d in nfp) if m is not None]
ctl = [m for m in (medida(d) for d in F if '2006-02-01' <= d < '2021-02-01' and dt.date.fromisoformat(d).weekday() == 4 and d not in nfp) if m is not None]
k, n = sum(ev), len(ev); kc, nc = sum(ctl), len(ctl)
p = sum(comb(n, i) for i in range(k, n+1)) / 2**n
N = n + nc; r1 = n; c1 = k + kc
fisher = sum(comb(c1, j) * comb(N - c1, r1 - j) / comb(N, r1) for j in range(k, min(r1, c1) + 1))
res = dict(nfp_n=n, nfp_en_contra=k, pct=round(100*k/n, 1), p_unilateral=round(p, 4), control_n=nc, control_en_contra=kc, control_pct=round(100*kc/nc, 1), fisher_p=round(fisher, 4))
json.dump(res, open('nfp_2006_resultados.json', 'w'), indent=1); print(res)
