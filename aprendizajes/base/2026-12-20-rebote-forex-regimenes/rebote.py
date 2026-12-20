"""Rebote del día 1 (PREREGISTRO.md). Uso: python3 -I rebote.py <aprendizajes/base> <salida.json>"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from scipy.stats import fisher_exact
B = sys.argv[1].rstrip('/') + '/'
def fred(p):
    s = pd.read_csv(B + p); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('f')['v'].sort_index()
t = pd.read_csv(B + '2026-12-19-funding-tension/datos/nyfed_tipos.csv', parse_dates=['fecha'])
sofr = t[t['tipo'] == 'SOFR'].set_index('fecha')['tasa'].dropna().sort_index()
ioer = fred('2026-12-19-funding-tension/datos/fred_IOER.csv'); iorb = fred('2026-12-18-base-historica/datos/IORB.csv')
tope = pd.concat([ioer[ioer.index <= '2021-07-28'], iorb[iorb.index >= '2021-07-29']]).sort_index()
idx = sofr.index
sp = ((sofr - tope.reindex(idx).ffill()) * 100).round(1)
tenso = (sp >= 5) | (sp.diff() >= 2)
dia1 = tenso & ~tenso.shift(1, fill_value=False)
FOMC = ['2018-01-31','2018-03-21','2018-05-02','2018-06-13','2018-08-01','2018-09-26','2018-11-08','2018-12-19','2019-01-30','2019-03-20','2019-05-01',
 '2019-06-19','2019-07-31','2019-09-18','2019-10-30','2019-12-11','2020-01-29','2020-03-03','2020-03-15','2020-04-29','2020-06-10','2020-07-29','2020-09-16',
 '2020-11-05','2020-12-16','2021-01-27','2021-03-17','2021-04-28','2021-06-16','2021-07-28','2021-09-22','2021-11-03','2021-12-15','2022-01-26','2022-03-16',
 '2022-05-04','2022-06-15','2022-07-27','2022-09-21','2022-11-02','2022-12-14','2023-02-01','2023-03-22','2023-05-03','2023-06-14','2023-07-26','2023-09-20',
 '2023-11-01','2023-12-13','2024-01-31','2024-03-20','2024-05-01','2024-06-12','2024-07-31','2024-09-18','2024-11-07','2024-12-18','2025-01-29','2025-03-19',
 '2025-05-07','2025-06-18','2025-07-30','2025-09-17','2025-10-29','2025-12-10','2026-01-28','2026-03-18','2026-04-29','2026-06-17','2026-07-29','2026-09-16',
 '2026-10-28','2026-12-09']
fx = set()
for f in FOMC:
    j = idx.searchsorted(pd.Timestamp(f))
    for k in (j, j + 1):
        if k < len(idx): fx.add(idx[k])
# calendario
s = pd.read_csv(B + '2026-12-19-ronda6-tesoro-boj-gamma/datos/subastas.csv', parse_dates=['issue_date', 'maturity_date'])
s['imp'] = pd.to_numeric(s['offering_amt'], errors='coerce').fillna(pd.to_numeric(s['total_accepted'], errors='coerce')) / 1e9
cup = s[s['security_type'] != 'Bill']
netc = cup.groupby('issue_date')['imp'].sum().reindex(idx).fillna(0) - cup.groupby('maturity_date')['imp'].sum().reindex(idx).fillna(0)
pm = idx.to_period('M'); ult = np.r_[pm[:-1] != pm[1:], False]; pri = np.r_[False, pm[1:] != pm[:-1]]
imp = pd.Series(False, index=idx)
for a in range(2018, 2027):
    for m in (3, 4, 6, 9, 12):
        j = idx.searchsorted(pd.Timestamp(a, m, 15))
        if j < len(idx) and idx[j].month == m: imp.iloc[j] = True
cal = pd.Series(ult | pri, index=idx) | imp | (netc >= 20)
# resultados D−1 → D+2
def ventana(x, signo=1):
    x = x.reindex(idx).ffill(); return signo * (x.shift(-2) / x.shift(1) - 1)
spx = fred('2026-12-18-base-historica/datos/SP500.csv'); aud = fred('2026-12-18-base-historica/datos/DEXUSAL.csv'); jpy = fred('2026-12-18-base-historica/datos/DEXJPUS.csv')
usd = fred('2026-12-18-base-historica/datos/DTWEXBGS.csv'); vix = fred('2026-12-18-base-historica/datos/VIXCLS.csv')
audjpy = (aud * jpy).dropna()
R = pd.DataFrame({'spx': ventana(spx) > 0, 'audjpy': ventana(audjpy) > 0, 'usd': ventana(usd, -1) > 0,
                  'spx_ok': ventana(spx).notna(), 'aud_ok': ventana(audjpy).notna(), 'usd_ok': ventana(usd).notna()}, index=idx)
ma200 = spx.rolling(200).mean(); alcista = (spx > ma200).reindex(idx).ffill().shift(1).fillna(False).astype(bool)
vixa = (vix.reindex(idx).ffill().shift(1) >= 20)
F = pd.DataFrame({'dia1': dia1, 'tenso': tenso, 'cal': cal, 'fomc': idx.isin(list(fx)), 'alcista': alcista, 'vix_alto': vixa}, index=idx).join(R)
F = F[~F['fomc'] & F.index.to_series().ge('2018-04-03').values]
era = pd.Series(np.where(F.index <= '2021-07-28', 'A', np.where(F.index <= '2023-12-31', 'B', 'C')), index=F.index); F['era'] = era
F = F[~((F.index > '2021-07-28') & (F.index < '2021-10-01'))]
def tabla(Z, col):
    ok = Z[col + '_ok'] if col != 'audjpy' else Z['aud_ok']
    Z = Z[ok]
    a = Z[Z['dia1']]; c = Z[Z['cal'] & ~Z['tenso']]
    if not len(a) or not len(c): return {"n_dia1": int(len(a)), "n_control": int(len(c))}
    ka, kc = int(a[col].sum()), int(c[col].sum())
    p = fisher_exact([[ka, len(a) - ka], [kc, len(c) - kc]], alternative='greater')[1]
    return {"n_dia1": int(len(a)), "sube_dia1": round(ka / len(a), 3), "n_control": int(len(c)), "sube_control": round(kc / len(c), 3),
            "dif": round(ka / len(a) - kc / len(c), 3), "p_una_cola": round(float(p), 4)}
out = {}
for e in ('A', 'B', 'C'):
    out[e] = {k: tabla(F[F['era'] == e], k) for k in ('spx', 'audjpy', 'usd')}
AB = F[F['era'].isin(['A', 'B'])]
out['A+B'] = {k: tabla(AB, k) for k in ('spx', 'audjpy', 'usd')}
ctx = {}
for nom, m in (('bolsa_alcista', AB['alcista']), ('bolsa_bajista', ~AB['alcista']), ('vix_bajo', ~AB['vix_alto']), ('vix_alto', AB['vix_alto'])):
    ctx[nom] = {k: tabla(AB[m], k) for k in ('spx', 'audjpy')}
out['contextos_A+B'] = ctx
a_ok = out['A']['spx'].get('dif', -1) >= 0.10
b_ok = out['A+B']['spx'].get('p_una_cola', 1) < 0.05 and out['A+B']['audjpy'].get('dif', -1) > 0
c_ok = sum(1 for v in ctx.values() if v['spx'].get('dif', -1) >= 0) >= 3
out['criterios'] = {"a": bool(a_ok), "b": bool(b_ok), "c": bool(c_ok)}; out['aprueba'] = bool(a_ok and b_ok and c_ok)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
