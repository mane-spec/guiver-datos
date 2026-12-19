import sys, json, numpy as np, pandas as pd
rng = np.random.default_rng(20261219)
lab = pd.read_csv(sys.argv[1], parse_dates=['fecha']).set_index('fecha').sort_index(); lab = lab[lab.index >= '2006-06-01']
g2 = pd.to_numeric(pd.read_csv(sys.argv[2], parse_dates=['observation_date']).set_index('observation_date')['DGS2'], errors='coerce').dropna()
n = lab['nota']; tend = n.rolling(20).sum().shift(1)
d2y = g2.reindex(lab.index, method='ffill'); d2y = (d2y - d2y.shift(63)).shift(1)
D = pd.DataFrame({'nota': n, 'clase': lab['clase'], 'tend': tend, 'd2y': d2y}).dropna()
D['w'] = D['clase'].map({'on': 2, 'off': 2, 'lateral alcista': 1, 'lateral bajista': 1, 'plano': .5}); D['mes'] = D.index.to_period('M')
def boot(g, grupos):
    us = grupos.unique(); gs = np.array([g[grupos == u].sum() for u in us]); ns = np.array([(grupos == u).sum() for u in us])
    b = np.array([gs[k].sum() / ns[k].sum() for k in (rng.integers(0, len(us), len(us)) for _ in range(2000))]); return round(float((b <= 0).mean()), 4)
res = {}
for per, ini in (('2007-2026', '2007-01-01'), ('2020-2026', '2020-01-01')):
    X = D[D.index >= ini]; mid = X.index[len(X) // 2]
    # T1: meses
    m = n[n.index >= ini].groupby(n[n.index >= ini].index.to_period('M')).sum(); M = pd.DataFrame({'prev': m.shift(1), 'y': m}).dropna(); M = M[M.y != 0]
    hit = (np.sign(M.prev) == np.sign(M.y)).astype(float); on = (M.y > 0).astype(float)
    res[f'T1_{per}'] = {'meses': int(len(M)), 'acierto_persistencia_%': round(100 * hit.mean(), 1), 'siempre_on_%': round(100 * on.mean(), 1),
                        'p': boot(hit - on, pd.Series(M.index.year, index=M.index)), 'mitad1': round(100 * (hit - on)[:len(M)//2].mean(), 1), 'mitad2': round(100 * (hit - on)[len(M)//2:].mean(), 1)}
    # T2: días fuertes y todos
    for nombre, S in (('fuertes', X[X.clase.isin(['on', 'off'])]), ('todos', X[X.nota != 0])):
        y = (S.nota > 0); pred = S.tend > 0; w = S.w if nombre == 'todos' else pd.Series(1.0, index=S.index)
        dif = ((pred == y).astype(float) - y.astype(float)) * w
        r = {'dias': int(len(S)), 'acierto_tendencia_%': round(100 * np.average(pred == y, weights=w), 1), 'siempre_on_%': round(100 * np.average(y, weights=w), 1),
             'p': boot(dif / w.mean(), S.mes), 'mitad1': round(100 * dif[S.index < mid].mean() / w.mean(), 1), 'mitad2': round(100 * dif[S.index >= mid].mean() / w.mean(), 1)}
        res[f'T2_{nombre}_{per}'] = r
        if nombre == 'fuertes':
            for k, msk in (('2Y_sube', S.d2y > .25), ('2Y_estable', S.d2y.abs() <= .25), ('2Y_baja', S.d2y < -.25)):
                s = S[msk]; yy = s.nota > 0; pp = s.tend > 0
                res[f'T3_{per}_{k}'] = {'dias_fuertes': int(len(s)), 'acierto_tendencia_%': round(100 * (pp == yy).mean(), 1), 'on_%': round(100 * yy.mean(), 1),
                                        'tend_on→on_%': round(100 * yy[pp].mean(), 1) if pp.any() else None, 'tend_off→off_%': round(100 * (~yy[~pp]).mean(), 1) if (~pp).any() else None}
for k, v in res.items(): print(k, v)
json.dump(res, open(sys.argv[3], 'w'), indent=1, ensure_ascii=False)
