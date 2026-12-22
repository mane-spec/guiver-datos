import glob, json
import numpy as np, pandas as pd
R = pd.read_pickle('/tmp/w/R.pkl'); R = R[R.index >= '2025']
SI = {'AUDJPY':1,'NZDJPY':1,'CADJPY':1,'GBPJPY':1,'AUDUSD':1,'NZDUSD':1,'AUDCHF':1,'NZDCHF':1,'EURAUD':-1,'GBPAUD':-1,'EURNZD':-1}
FL = ['EURGBP','EURCHF','AUDNZD','GBPCAD','EURCAD','GBPCHF']
C, O = {}, {}
for p in list(SI) + FL:
    d = pd.read_csv(glob.glob(f'/tmp/h1/{p}-STD*')[0], sep='\t'); d.columns = [c.strip('<>') for c in d.columns]
    f = pd.to_datetime(d.DATE); d = d[f.dt.dayofweek < 5]; f = f[f.dt.dayofweek < 5]; C[p] = d.groupby(f).CLOSE.last(); O[p] = d.groupby(f).OPEN.first()
C, O = pd.DataFrame(C), pd.DataFrame(O); w = C.index.to_period('W')
r = np.log(C.groupby(w).last() / O.groupby(w).first()) ; z = r / r.rolling(52, min_periods=26).std().shift(1)
rd = np.log(C).diff(); sd = rd.rolling(120, min_periods=60).std().shift(1)
rie = lambda q: (q[list(SI)] * pd.Series(SI)).mean(axis=1)
mv = pd.read_csv('/mnt/project-files/uploads/move_diario_2021.csv'); mv = pd.Series(mv.iloc[:,1].values, pd.to_datetime(mv.iloc[:,0])).sort_index(); med = mv.rolling(250).median()
et = pd.read_csv('/home/user/guiver-datos/registro/referencia_dias_v21.csv', parse_dates=['fecha']).set_index('fecha'); nota = et.nota.groupby(et.index.to_period('W')).mean()
g = R.index.to_period('W'); W = pd.DataFrame({'carga': R.groupby(g).D.max() >= .5, 'esper': R.groupby(g).D.sum(), 'real': R.groupby(g).y.max() == 1, 'nreal': R.groupby(g).y.sum()})
W['riesgo'] = rie(z).reindex(W.index); W['rie_r'] = rie(r).reindex(W.index) * 100; W['nota'] = nota.reindex(W.index); W['tam'] = (z[list(SI)].abs().mean(axis=1) - z[FL].abs().mean(axis=1)).reindex(W.index)
W['move'] = [mv[mv.index < q.start_time].iloc[-1] > med[med.index < q.start_time].iloc[-1] for q in W.index]; W['conf'] = W.carga & W.move
def tramo(q, col):
    s = R[g == q]; a = s[s[col] >= .5]; return a.index[0] if len(a) else None
x = rd / sd
def ret(d):
    i = x.index.searchsorted(d); return rie(x.iloc[i:i + 3].sum().to_frame().T).iloc[0]
rng = np.random.default_rng(7); res = {}
def dif(y, a):
    ok = y.notna()
    if a[ok].sum() < 3: return {'n': int(a[ok].sum()), 'nota': 'sin casos'}
    y, a = y[ok].values, a[ok].values.astype(bool); d = y[a].mean() - y[~a].mean(); P = np.array([(lambda b: y[b].mean() - y[~b].mean())(rng.permutation(a)) for _ in range(5000)])
    return {'n': (int(a.sum()), int((~a).sum())), 'con': round(y[a].mean(), 2), 'sin': round(y[~a].mean(), 2), 'sube con/sin %': (round(100 * (y[a] > 0).mean()), round(100 * (y[~a] > 0).mean())), 'p dos colas': round(float((abs(P) >= abs(d)).mean()), 3)}
cor = pd.Period('2025-12-15', 'W')
for n, T in (('desde dic-25', W[W.index >= cor]), ('2025', W[W.index < cor])):
    o = {}
    for k, c in (('previsto', 'carga'), ('real', 'real')):
        o[f'1 dirección riesgo · {k}'] = dif(T.riesgo, T[c]); o[f'2 cesta · {k}'] = dif(T.nota, T[c]); o[f'3 tamaño riesgo − flojos · {k}'] = dif(T.tam, T[c])
        col = 'D' if c == 'carga' else 'y'; ev = [(q, tramo(q, col)) for q in T.index]; dow = [d.dayofweek for _, d in ev if d is not None]
        y = [ret(d) for _, d in ev if d is not None]; ct = [np.mean([ret(q.start_time + pd.Timedelta(days=j)) for j in dow]) for q, d in ev if d is None]
        o[f'4 tramo D a D+2 · {k}'] = dif(pd.Series(y + ct), pd.Series([1] * len(y) + [0] * len(ct)))
    o['5 con MOVE alto'] = dif(T.riesgo, T.conf); o['MOVE alto solo (descriptivo)'] = dif(T.riesgo, T.move); o['Spearman días esperados–riesgo'] = round(T.esper.rank().corr(T.riesgo.rank()), 2)
    o['pares, media % con / sin (previsto)'] = {p: (round(100 * r[p].reindex(T.index)[T.carga].mean(), 2), round(100 * r[p].reindex(T.index)[~T.carga].mean(), 2)) for p in r}
    res[n] = o; print('==', n, len(T)); [print('  ', k, v) for k, v in o.items()]
json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1, default=str)

# Réplica del MOVE alto en años sin mirar para esto (2022–2024) y con giro circular, porque las semanas de MOVE alto van seguidas
A = pd.DataFrame({'riesgo': rie(z)}).dropna(); A = A[A.index < pd.Period('2026-12-21', 'W')]
mvw = [(mv[mv.index < q.start_time], med[med.index < q.start_time]) for q in A.index]; A['move'] = [bool(a.iloc[-1] > b.iloc[-1]) if len(b.dropna()) else None for a, b in mvw]; A = A.dropna()
def circ(T):
    y, a = T.riesgo.values, T.move.values.astype(bool); f = lambda b: y[b].mean() - y[~b].mean(); d = f(a); P = np.array([f(np.roll(a, k)) for k in range(1, len(a))]); return {'n': (int(a.sum()), int((~a).sum())), 'con': round(y[a].mean(), 2), 'sin': round(y[~a].mean(), 2), 'sube %': (round(100 * (y[a] > 0).mean()), round(100 * (y[~a] > 0).mean())), 'p giro': round(float((P <= d).mean()), 3)}
for n, a, b in (('2022', '2022', '2022'), ('2023', '2023', '2023'), ('2024', '2024', '2024'), ('2022–2024', '2022', '2024'), ('2025', '2025', '2025'), ('desde dic-25', '2025-12-15', '2026')):
    T = A[(A.index.start_time >= a) & (A.index.start_time <= b + ('-12-31' if len(b) == 4 else ''))]
    if T.move.sum() > 2 and (T.move == False).sum() > 2: res['MOVE alto ' + n] = circ(T); print('MOVE', n, res['MOVE alto ' + n])
T = W[W.index >= cor]; print(T.groupby(['carga', 'move']).riesgo.agg(['size', 'mean', lambda v: (v > 0).mean()]).round(2)); T2 = T[['riesgo', 'conf']].dropna(); y, a = T2.riesgo.values, T2.conf.values; f = lambda b: y[b].mean() - y[~b].mean(); print('conf giro', np.mean([f(np.roll(a, k)) <= f(a) for k in range(1, len(a))]))
print(T[T.conf][['esper', 'nreal', 'riesgo', 'rie_r', 'nota']].round(2))
for p in ('NZDJPY', 'NZDUSD', 'AUDNZD', 'EURGBP'): v = r[p].reindex(T.index); print(p, [(round(100 * v[m].mean(), 2), int((v[m] > 0).sum()), int(m.sum())) for m in (T.carga & T.move, ~(T.carga & T.move))])
json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1, default=str)
