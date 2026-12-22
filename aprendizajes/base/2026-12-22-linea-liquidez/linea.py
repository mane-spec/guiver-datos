"""Uso: python3 -I linea.py <aprendizajes/base> <carpeta semanas del informe>"""
import sys, os, json, glob
import numpy as np, pandas as pd
B0 = sys.argv[1].rstrip('/') + '/'; SEM = sys.argv[2]
FT = B0 + '2026-12-19-funding-tension/'
src = open(FT + 'funding.py').read()
a, b = src.split('# comprobación con el zip de Mario')[0], src.split('# caja del Tesoro y calendario')[1].split('# estado conocido')[0]
a = a.replace("AQ = os.path.dirname(os.path.abspath(__file__)) + '/'", f"AQ = {FT!r}").replace('from sklearn.linear_model import LogisticRegression', '')
sys.argv = ['x', B0, 'x']; _b = '#' + b; exec(a); exec(_b)
D['Y'] = ((D['sp'] >= 0) & ((D['sp'] >= 5) | (D['sp'].diff() >= 2))).astype(float)
full = D.copy(); D = D[D.index <= '2026-10-30']
idx = D.index; n = len(D); y = D['Y'].values; mec = D['mec'].values
lun = idx - pd.to_timedelta(idx.weekday, unit='D'); K = np.searchsorted(idx, lun) - 2       # jueves: último SOFR publicado el domingo
ult = np.where(K >= 0, y[np.clip(K, 0, None)], np.nan)
def celdas(k, N=250):
    s = slice(max(0, k - N + 1), k + 1); f = y[s].mean(); out = {}
    for m in (0, 1):
        for u in (0, 1):
            c = (mec[s] == m) & (ult[s] == u); out[(m, u)] = ((y[s][c].sum() + 10 * f) / (c.sum() + 10), int(c.sum()), int(y[s][c].sum()))
    return f, out
r = []
for i in range(n):
    k = K[i]
    if k < 60 or idx[i].year < 2023: continue
    f, c = celdas(k); Yk = y[:k + 1]
    P = Yk[ult[:k + 1] == ult[i]]; M = Yk[mec[:k + 1] == mec[i]]
    r.append((idx[i], y[i], c[(int(mec[i]), int(ult[i]))][0], f, P.mean() if len(P) else f, M.mean() if len(M) else f, mec[i], ult[i]))
T = pd.DataFrame(r, columns=['f', 'y', 'A', 'F250', 'P', 'M', 'mec', 'ult']).set_index('f')
br = lambda Z: {c: round(float(((Z[c] - Z.y) ** 2).mean()), 4) for c in ('A', 'F250', 'P', 'M')} | {'n': len(Z), 'off': int(Z.y.sum())}
rng = np.random.default_rng(22); g = ((T.F250 - T.y) ** 2 - (T.A - T.y) ** 2).values; bl = np.arange(len(T)) // 20
gs = pd.Series(g).groupby(bl).agg(['sum', 'count']).values; kk = rng.integers(0, len(gs), (4000, len(gs)))
res = {'todo': br(T), 'p_A_vs_F250': float(((gs[kk, 0].sum(1) / gs[kk, 1].sum(1)) <= 0).mean()), 'anio': {int(k): br(v) for k, v in T.groupby(T.index.year)}, 'desde_dic25': br(T[T.index >= '2025-12-11'])}
cal = pd.cut(T.A, [0, .1, .2, .3, .5, 1]); res['calibracion'] = {str(k): (round(float(v.A.mean()), 2), round(float(v.y.mean()), 2), len(v)) for k, v in T.groupby(cal, observed=True)}
f, c = celdas(n - 1); res['tabla_congelada'] = {'hasta': str(idx[-1].date()), 'frecuencia': round(f, 3), **{f'marcado={m} jueves_off={u}': [round(x[0], 3), x[1], x[2]] for (m, u), x in c.items()}}
# nov–dic con lo que sabía el informe
viv = []
for p in sorted(glob.glob(SEM + '/*/datos2.json')):
    d2 = json.load(open(p)); d3 = json.load(open(p.replace('datos2', 'datos3')))
    ser = [x for x in d3['series']['sofr_iorb'] if x.get('pb') is not None]; e = ser[-1]['pb'] >= 0 and (ser[-1]['pb'] >= 5 or (len(ser) > 1 and ser[-1]['pb'] - ser[-2]['pb'] >= 2))
    net = {}
    for l in d2['ledger']:
        if l.get('semana') == 'OBJ' and l.get('familia') not in ('Bills', 'CMB') and l.get('nnc_bn') is not None: net[l['settlement']] = net.get(l['settlement'], 0) + l['nnc_bn']
    for x in d3['dias']:
        d = pd.Timestamp(x['fecha']); fm = full.index
        ant, sig = d - pd.offsets.BDay(1), d + pd.offsets.BDay(1)
        m = int(ant.month != d.month or sig.month != d.month or net.get(x['fecha'], 0) >= 20)
        viv.append((x['fecha'], m, int(e), round(c[(m, int(e))][0], 2), (int(full.Y[d]) if d in full.index else None), ser[-1]['fecha']))
res['vivo'] = viv; json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False, indent=1))
