"""D y E: nivel previsto de SOFR − IORB (PREREGISTRO.md). Uso: nivel.py  (tras senal.py)"""
import json, os
import numpy as np, pandas as pd
D = pd.read_pickle('/tmp/w/D2.pkl'); N = len(D); s = D.sofr.values; Y = D.Y.values
X = np.c_[D.netC / 10, D.netL / 10, D.fin, D.ini, D.tax].astype(float); med = D.sofr.rolling(20, min_periods=10).median().values
rng = np.random.default_rng(22); LIQ = {(0, 0): .11, (0, 1): .24, (1, 0): .57, (1, 1): .57}
def ajusta(k, W=250):
    j = np.arange(max(21, k - W + 1), k + 1); m = med[j - 1]
    A = np.c_[np.ones(len(j)), s[j - 1] - m, X[j]]; y = s[j] - m; b, *_ = np.linalg.lstsq(A, y, rcond=None); return b, y - A @ b
cache = {}
def prev(i, k, n=2000):
    if k not in cache: cache[k] = ajusta(k)
    b, e = cache[k]; m = med[k]; x = np.full(n, s[k]); 
    for t in range(k + 1, i + 1):
        a = x; x = m + b[0] + b[1] * (a - m) + X[t] @ b[2:] + rng.choice(e, n)
    x, a = np.round(x), np.round(a); return ((x >= 0) & ((x >= 5) | (x - a >= 2))).mean(), x.mean()
r = []
for i in range(N):
    if D.index[i].year < 2022: continue
    k = int(D.kd.iloc[i]); p, x = prev(i, k); pe, xe = prev(i, i - 1); j = slice(k - 249, k + 1)
    r.append(dict(f=D.index[i], y=Y[i], sofr=s[i], ch=D.ch.iloc[i], kn=s[k], inf=int(D.inf.iloc[i]), tab=LIQ[(int(D.inf.iloc[i]), int(Y[k]))], D=p, niv=x, E=pe, nivE=xe, F=Y[j].mean(), netC=D.netC.iloc[i], netL=D.netL.iloc[i]))
R = pd.DataFrame(r).set_index('f'); R.to_pickle('/tmp/w/R.pkl')
auc = lambda p, y: float(((p[y == 1][:, None] > p[y == 0]).mean() + .5 * (p[y == 1][:, None] == p[y == 0]).mean()))
res = {}
per = {'último año': R['2025-12-11':], '2025': R['2025':'2025-12-10'], '2024': R['2024']} if False else {'último año': R[R.index >= '2025-12-11'], '2025': R[(R.index >= '2025') & (R.index < '2025-12-11')], '2024': R[R.index < '2025']}
for n, T in per.items():
    y = T.y.values; print('==', n, len(T), y.sum()); o = {}
    av = {'informe': T.inf == 1, 'D ≥50': T.D >= .5, 'D ≥40': T.D >= .4, 'D ≥30': T.D >= .3, 'informe o D≥50': (T.inf == 1) | (T.D >= .5), 'informe y D≥30': (T.inf == 1) & (T.D >= .3), 'E ≥50': T.E >= .5, 'E ≥30': T.E >= .3, 'nivel ≥ 5': T.kn >= 5, 'nunca': T.inf > 9}
    for k, a in av.items():
        a = a.values; o[k] = dict(avisos=int(a.sum()), aciertos=int(y[a].sum()), falsas=int((1 - y[a]).sum()), sorpresas=int(y[~a].sum())); o[k]['errores'] = o[k]['falsas'] + o[k]['sorpresas']; print('  ', k, o[k])
    for k in ('tab', 'D', 'E', 'F'): o['p ' + k] = (round(float(((T[k] - y) ** 2).mean()), 4), round(auc(T[k].values, y), 3)); print('   Brier/AUC', k, o['p ' + k])
    w = T.index.to_period('W'); u = w.unique(); g = ((T.tab - y) ** 2 - (T.D - y) ** 2).values; z = np.array([[g[w == q].sum(), (w == q).sum()] for q in u]); b = z[rng.integers(0, len(u), (5000, len(u)))].sum(1); b = b[:, 0] / b[:, 1]
    o['tabla − D'] = [round(float(v), 4) for v in (g.mean(), *np.percentile(b, [5, 95]), (b <= 0).mean())]; print('   tabla − D', o['tabla − D'])
    print(T.groupby([T.netC >= 20, T.inf])['y'].agg(['size', 'sum']).to_string()); print(T[T.inf == 1].groupby([T.netC >= 20, T.kn >= 0]).y.agg(['size', 'sum']).to_string())
    c = pd.cut(T.D, [-.01, .1, .2, .3, .5, 1]); print(T.groupby(c, observed=True).agg(p=('D', 'mean'), y=('y', 'mean'), n=('y', 'size')).round(2).to_string()); res[n] = o
b = ajusta(N - 1)[0]; res['coef'] = dict(zip(['cte', 'r', 'cupones/10', 'letras/10', 'fin', 'ini', 'tax'], map(lambda v: round(float(v), 2), b))); print(res['coef']); k = D.index.searchsorted(pd.Timestamp('2025-12-10')); print('coef dic-25', ajusta(k)[0].round(2))
json.dump(res, open('resultados_nivel.json', 'w'), ensure_ascii=False, indent=1)
A = per['último año']; print(A[(A.y == 1)].round(2).to_string())
