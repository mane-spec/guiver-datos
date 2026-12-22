"""F: días de estrés en crédito, MOVE y expectativas según lo conocido el domingo (PREREGISTRO.md)."""
import json, glob
import numpy as np, pandas as pd
B = '..'; P = '/home/user/guiver-datos/paquete'
def h(p):
    z = pd.read_csv(p); return pd.Series(pd.to_numeric(z.iloc[:, 1], errors='coerce').values, pd.to_datetime(z.iloc[:, 0])).dropna()
q = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(P + '/*/series.csv'))]); s = lambda n: (lambda z: pd.Series(pd.to_numeric(z.valor, errors='coerce').values, pd.to_datetime(z.fecha)).dropna().groupby(level=0).last())(q[q.serie == n])
b = B + '/2026-12-18-base-historica/datos/'; hy = s('BAMLH0A0HYM2').combine_first(h(b + 'BAMLH0A0HYM2.csv')) * 100; hy = hy[hy.index.dayofweek < 5]; dg = s('DGS2').combine_first(h(b + 'DGS2.csv')) * 100; mv = h('/mnt/project-files/uploads/move_diario_2021.csv')
print(len(hy), hy.index[[0, -1]], len(dg), dg.index[[0, -1]], len(mv))
c = pd.read_csv(B + '/2026-12-18-datos-opciones-calendario/calendario.csv', parse_dates=['fecha']).set_index('fecha')
dom = lambda x: x - pd.Timedelta(days=x.dayofweek)
capas = {'crédito (HY +10 pb)': (hy.diff() >= 10), 'MOVE (+5 %)': (mv.pct_change() >= .05), 'expectativas (2 años +8 pb)': (dg.diff() >= 8)}
rng = np.random.default_rng(3); res = {}
for n, y in capas.items():
    y = y[y.index >= '2021-06-01'].astype(int); i = y.index
    if n.startswith('créd'): y = y[y.index >= hy.index[30]]; i = y.index
    C = c.reindex(i).fillna(0)
    prev = lambda z, d: z[z.index < dom(d)]
    med = mv.rolling(250, min_periods=60).median()
    X = pd.DataFrame({'empleo, IPC': (C.cpi + C.nfp > 0).astype(int), 'FOMC o el día después': (C.fomc + C.post_fomc > 0).astype(int), 'MOVE del viernes sobre su mediana': [int(prev(mv, d).iloc[-1] > prev(med, d).iloc[-1]) for d in i], 'HY +15 pb la semana antes': [int(len(prev(hy, d)) > 6 and prev(hy, d).iloc[-1] - prev(hy, d).iloc[-6] >= 15) for d in i]}, i)
    m = i[len(i) // 2]; o = {'días': len(y), 'estrés': int(y.sum()), 'normal %': round(100 * y.mean(), 1), 'desde': str(i[0].date())}
    for k in X:
        a = X[k] == 1; f = lambda z: (int(y[z].sum()), int(z.sum())); dif = y[a].mean() - y[~a].mean(); w = i.to_period('W'); u = w.unique(); codes = pd.factorize(w)[0]; blo = [np.where(codes == j)[0] for j in range(len(u))]
        yy, aa = y.values, a.values; bs = []
        T = np.array([[yy[g][aa[g]].sum(), aa[g].sum(), yy[g][~aa[g]].sum(), (~aa[g]).sum()] for g in blo]); S = T[rng.integers(0, len(u), (10000, len(u)))].sum(1); bs = S[:, 0] / S[:, 1] - S[:, 2] / S[:, 3]
        d2 = [round(100 * (y[a & h_].mean() - y[~a & h_].mean()), 1) for h_ in (i < m, i >= m)]
        ult = i >= '2025-12-11'; o[k] = {'con': f(a), 'con %': round(100 * y[a].mean(), 1), 'sin %': round(100 * y[~a].mean(), 1), 'mitades': d2, 'p una cola': round(float((bs <= 0).mean()), 4), 'último año con': f(a & ult), 'último año sin': f(~a & ult)}
        o[k]['aprueba'] = bool(min(d2) > 0 and o[k]['p una cola'] < .05 / 12)
    res[n] = o; print('==', n); [print('  ', k, v) for k, v in o.items()]
json.dump(res, open('resultados_capas.json', 'w'), ensure_ascii=False, indent=1)
