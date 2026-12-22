"""Comprobaciones de D y E: anuncio antes del domingo, referencia diaria justa, bootstrap, ventanas y 2019 (IOER), que no se había mirado."""
import re, json
import numpy as np, pandas as pd
R = pd.read_pickle('/tmp/w/R.pkl'); D = pd.read_pickle('/tmp/w/D2.pkl'); E = pd.read_pickle('/tmp/w/E.pkl'); res = {}
Z = E[(E.iss >= '2025-06-20') & E.ann.notna()]; dom = Z.iss - pd.to_timedelta(Z.iss.dt.dayofweek + 1, unit='D'); t = Z[Z.ann > dom]
res['anunciadas después del domingo'] = {'emisiones': len(t), 'de': len(Z), 'días': sorted(set(str(x.date()) for x in t.iss))}; print(res)
rng = np.random.default_rng(5); y1 = D.Y.shift(1).reindex(R.index).values
R['tabE'] = np.where(R.inf == 1, .57, np.where(y1 == 1, .24, .11)); R['avE'] = ((R.inf == 1) | (y1 == 1)).astype(int)
def comp(T, a, b, f=lambda p, y: (p - y) ** 2):
    y = T.y.values; g = f(T[a].values, y) - f(T[b].values, y); w = T.index.to_period('W'); u = w.unique(); z = np.array([[g[w == q].sum(), (w == q).sum()] for q in u]); q = z[rng.integers(0, len(u), (5000, len(u)))].sum(1); q = q[:, 0] / q[:, 1]; return [round(float(v), 4) for v in (g.mean(), *np.percentile(q, [5, 95]), (q <= 0).mean())]
def tb(a, y): a = np.asarray(a, bool); return f"avisos {a.sum()} aciertos {int(y[a].sum())} falsas {int((1-y[a]).sum())} sorpresas {int(y[~a].sum())} errores {int((1-y[a]).sum()+y[~a].sum())}"
for n, T in (('último año', R[R.index >= '2025-12-11']), ('2025', R[(R.index >= '2025') & (R.index < '2025-12-11')]), ('los dos', R[R.index >= '2025'])):
    y = T.y.values; err = lambda p, y: (p != y).astype(float); T = T.assign(aE=(T.E >= .3).astype(int), aD=(T.D >= .5).astype(int), aD3=(T.D >= .3).astype(int))
    o = {'informe+ayer tenso (diario)': tb(T.avE, y), 'E≥30': tb(T.aE, y), 'E≥40': tb(T.E >= .4, y), 'D≥50': tb(T.aD, y), 'D≥30': tb(T.aD3, y), 'brier tabla−D': comp(T, 'tab', 'D'), 'brier tablaDiaria−E': comp(T, 'tabE', 'E'), 'errores informe−E30': comp(T, 'inf', 'aE', err), 'errores informe−D50': comp(T, 'inf', 'aD', err), 'errores diario−E30': comp(T, 'avE', 'aE', err)}
    ep = (T.y == 1) & (D.Y.shift(1).reindex(T.index) != 1); o['primer día de racha'] = {k: f"{int(T[c][ep].sum())}/{int(ep.sum())}" for k, c in (('informe', 'inf'), ('D50', 'aD'), ('D30', 'aD3'), ('E30', 'aE'))}
    res[n] = o; print('==', n); [print('  ', k, v) for k, v in o.items()]
src = open('nivel.py').read()
def correr(Dx, W, desde):
    ns = {}; Dx.to_pickle('/tmp/w/tmp.pkl'); exec(src.split("R = pd.DataFrame(r)")[0].replace('/tmp/w/D2.pkl', '/tmp/w/tmp.pkl').replace('W=250', f'W={W}').replace('.year < 2024', f'.year < {desde}').replace('n=2000', 'n=1000'), ns); return pd.DataFrame(ns['r']).set_index('f')
for W in (125, 500):
    Q = correr(D, W, 2025)
    for n, T in (('último año', Q[Q.index >= '2025-12-11']), ('2025', Q[Q.index < '2025-12-11'])): y = T.y.values; res[f'ventana {W} {n}'] = [tb(T.D >= .5, y), tb(T.E >= .3, y), round(((T.D - y) ** 2).mean(), 4), round(((T.E - y) ** 2).mean(), 4)]; print(W, n, res[f'ventana {W} {n}'])
# 2019 con IOER
b = open('base.py').read().split("if __name__")[0].replace("D = D[D.index >= '2021-07-29']", "D = D[(D.index >= '2018-04-02') & (D.index <= '2020-02-28')]").replace("io = x.combine_first(io)", "io = pd.read_csv(FT + 'fred_IOER.csv').pipe(lambda q: pd.Series(pd.to_numeric(q.iloc[:, 1], errors='coerce').values, pd.to_datetime(q.iloc[:, 0]))).dropna()").replace("'/tmp/w/D.pkl'", "'/tmp/w/D19.pkl'").replace("'/tmp/w/E.pkl'", "'/tmp/w/E19.pkl'")
import sys; sys.argv = ['x', '..', '/home/user/guiver-datos/paquete']; ns = {}; exec(b, ns); X = ns['D']; print(X[['sofr', 'tgcr', 'netL', 'netC', 'Y']].describe().round(1).to_string())
dt_ = X.tgcr.diff(); ab = (X.net >= 20).values; sub = np.maximum(X.ch.fillna(0).values, dt_.fillna(0).values); inf = np.zeros(len(X), bool)
for i in range(30, len(X)):
    k = X.kd.iloc[i]; r = sub[k - 9:k + 1][ab[k - 9:k + 1]]; pr = X.sofr.iloc[k] >= 0 and (X.tgcr.iloc[k] >= 0 or X.srf.iloc[k + 1] >= 5); inf[i] = (ab[i] and (pr or (r >= 2).any() or (r >= 1).sum() >= 2)) or ((X.fin.iloc[i] or X.tax.iloc[i]) and pr)
X['inf'] = inf; T = correr(X, 250, 2019); T = T[T.index >= '2019-01-02']; y = T.y.values; y1 = X.Y.shift(1).reindex(T.index)
T['avE'] = ((T.inf == 1) | (y1 == 1)).astype(int)
A = (T.kn > -99); res['2019'] = {'días': len(T), 'tensos': int(y.sum()), 'informe': tb(T.inf == 1, y), 'informe+ayer': tb(T.avE, y), 'D≥50': tb(T.D >= .5, y), 'D≥30': tb(T.D >= .3, y), 'E≥50': tb(T.E >= .5, y), 'E≥30': tb(T.E >= .3, y), 'brier': {c: round(float(((T[c] - y) ** 2).mean()), 4) for c in ('tab', 'D', 'E', 'F')}, 'tabla−D': comp(T, 'tab', 'D')}
[print('2019', k, v) for k, v in res['2019'].items()]; json.dump(res, open('resultados_comprobar.json', 'w'), ensure_ascii=False, indent=1)
