"""Réplica abr-2018 a feb-2020: base.py y nivel.py con IOER, como comprobar_nivel.py. Se ejecuta en la carpeta de sorpresas-funding. Uso: replica2019.py <base> <paquete>"""
import sys, re
import numpy as np, pandas as pd
base, paq = sys.argv[1:3]
b = open('base.py').read().split("if __name__")[0].replace("D = D[D.index >= '2021-07-29']", "D = D[(D.index >= '2018-04-02') & (D.index <= '2020-02-28')]").replace("io = x.combine_first(io)", "io = pd.read_csv(FT + 'fred_IOER.csv').pipe(lambda q: pd.Series(pd.to_numeric(q.iloc[:, 1], errors='coerce').values, pd.to_datetime(q.iloc[:, 0]))).dropna()").replace("'/tmp/w/D.pkl'", "'/tmp/w/D19.pkl'").replace("'/tmp/w/E.pkl'", "'/tmp/w/E19.pkl'")
sys.argv = ['x', base, paq]; ns = {}; exec(b, ns); X = ns['D']; dt_ = X.tgcr.diff(); ab = (X.net >= 20).values; sub = np.maximum(X.ch.fillna(0).values, dt_.fillna(0).values); inf = np.zeros(len(X), bool)
for i in range(30, len(X)):
    k = X.kd.iloc[i]; r = sub[k - 9:k + 1][ab[k - 9:k + 1]]; pr = X.sofr.iloc[k] >= 0 and (X.tgcr.iloc[k] >= 0 or X.srf.iloc[k + 1] >= 5); inf[i] = (ab[i] and (pr or (r >= 2).any() or (r >= 1).sum() >= 2)) or ((X.fin.iloc[i] or X.tax.iloc[i]) and pr)
X['inf'] = inf; X.to_pickle('/tmp/w/tmp.pkl'); ns = {}
exec(open('nivel.py').read().split("R = pd.DataFrame(r)")[0].replace('/tmp/w/D2.pkl', '/tmp/w/tmp.pkl').replace('.year < 2024', '.year < 2018').replace('n=2000', 'n=1000').replace("k = int(D.kd.iloc[i]); p", "k = int(D.kd.iloc[i])\n    if k < 60: continue\n    p"), ns)
T = pd.DataFrame(ns['r']).set_index('f'); h = base + '/2026-12-18-base-historica/datos/'
e = pd.read_csv(base + '/2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha'); s = e.clase.map({'off': -1, 'lateral bajista': -1, 'on': 1, 'lateral alcista': 1}).fillna(0)
rd = lambda f: pd.to_numeric(pd.read_csv(h + f, index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
aj = (rd('DEXUSAL.csv') * rd('DEXJPUS.csv')).dropna(); sp = rd('SP500.csv')
print('datos desde', s.index[0], sp.index[0], aj.index[0], '| días', len(T), 'tensos', int(T.y.sum()))
def v(x, d, f): i = x.index.searchsorted(d); return f(x, i) if i + 3 < len(x) and x.index[i] == d else np.nan
T['cesta'] = [v(s, d, lambda x, i: x.iloc[i + 1:i + 4].sum()) for d in T.index]
for n, x in (('spx', sp), ('audjpy', aj)): T[n] = [v(x, d, lambda x, i: 100 * np.log(x.iloc[i + 3] / x.iloc[i])) for d in T.index]
for k, a in {'informe': (T.inf == 1) & (T.y == 0), 'nivel 50': (T.D >= .5) & (T.y == 0), 'nivel 30': (T.D >= .3) & (T.y == 0), 'informe cumplido': (T.inf == 1) & (T.y == 1), 'nivel 50 cumplido': (T.D >= .5) & (T.y == 1)}.items():
    for y in ('cesta', 'spx', 'audjpy'):
        q, z = T[y][a].dropna(), T[y][~a].dropna(); P = [(lambda m: T[y][m].mean() - T[y][~m].mean())(np.roll(a.values, j)) for j in range(1, len(a))]
        print(k, y, f'{int((q > 0).sum())}/{len(q)} = {(q > 0).mean():.2f} | resto {(z > 0).mean():.2f} | media {q.mean():.2f} / {z.mean():.2f} | p {np.mean(np.array(P) >= q.mean() - z.mean()):.3f}')
