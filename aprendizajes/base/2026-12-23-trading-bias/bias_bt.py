"""Pruebas 219-226 (PREREGISTRO.md). Tras senal.py y nivel2.py (/tmp/w/D2.pkl, /tmp/w/R.pkl). Uso: bias_bt.py <h1dir> <freddir> <move.csv>"""
import sys, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
H1, F, MV = sys.argv[1:4]
def h1(p):
    d = pd.read_csv(glob.glob(f'{H1}/{p}[-.]*')[0], sep='\t'); d.columns = [c.strip('<>') for c in d.columns]; t = pd.to_datetime(d.DATE + ' ' + d.TIME, format='%Y.%m.%d %H:%M:%S'); k = (t.dt.dayofweek < 5).values; d, t = d[k], t[k]; f = t.dt.normalize().values
    return d.groupby(f).CLOSE.last(), d.groupby(f).OPEN.first()
A = ['NAS100', 'US2000', 'SP500', 'USDX', 'EURUSD', 'USDJPY', 'AUDJPY', 'NZDJPY']; C, O = {}, {}
for p in A: C[p], O[p] = h1(p)
C, O = pd.DataFrame(C), pd.DataFrame(O); w = C.index.to_period('W'); wr = np.log(C.groupby(w).last() / O.groupby(w).first()) * 100
def fr(s): x = pd.read_csv(f'{F}/{s}.csv'); return pd.Series(pd.to_numeric(x.iloc[:, 1], errors='coerce').values, pd.to_datetime(x.iloc[:, 0])).dropna()
y2, y10, hy, io = fr('DGS2'), fr('DGS10'), fr('BAMLH0A0HYM2'), fr('IORB'); mv = pd.read_csv(MV, index_col=0, parse_dates=True).move; mv = mv[~mv.index.duplicated()]
io = io.reindex(y2.index).ffill()                       # tipo oficial en sesiones (no en días naturales)
D, R0 = pd.read_pickle('/tmp/w/D2.pkl'), pd.read_pickle('/tmp/w/R.pkl')
S = R0.sofr - R0.nivE; sd = S.rolling(60, min_periods=30).std().shift(1).clip(lower=2.1); S = S / sd
g = R0.index.to_period('W'); W = pd.DataFrame({'pmax': R0.D.groupby(g).max()})
W['sw'] = [S.iloc[[i for i in range(len(R0)) if (q - 1).start_time - pd.Timedelta(days=3) <= R0.index[i] <= R0.index[max(0, R0.index.searchsorted(q.start_time) - 2)]]].sum() for q in W.index]
def ant(s, q, n): x = s.sort_index()[:q.start_time - pd.Timedelta(days=2)]; return (x.iloc[-1], x.iloc[-1 - n]) if len(x) > n else (np.nan, np.nan)
rows = []
for q in W.index:
    a, b = ant(y2, q, 50); i1, i0 = ant(io, q, 50); a5, b5 = ant(y2, q, 5); a20, b20 = ant(y2, q, 20); h1_, h0 = ant(hy, q, 5); m1, m0 = ant(mv, q, 5)
    rows.append(dict(apr=(i1 > i0) and (a - b) * 100 >= 25, d5=(a5 - b5) * 100, d20=(a20 - b20) * 100, hy5=(h1_ - h0) * 100, mv5=(m1 / m0 - 1) * 100))
W = W.join(pd.DataFrame(rows, index=W.index)); W = W.dropna(subset=['sw'])
est = lambda s: 2 if s <= -1 else 1 if s < 0 else -1 if s < .8 else -2
W['e'] = np.where(W.apr, -1, W.sw.map(est)); W['lado'] = np.sign(W.e); W['fuerte'] = np.where(W.e.abs() == 2, np.sign(W.e), 0)
W['estres'] = np.where((W.d5 >= 10) | (W.hy5 >= 15) | (W.pmax >= .5) | (W.mv5 >= 5), -1, 1)
W['t5'] = np.where(W.d5 >= 5, 1, np.where(W.d5 <= -5, -1, 0)); W['t20'] = np.where(W.d20 >= 10, 1, np.where(W.d20 <= -10, -1, 0))
wk = np.log(C.groupby(w).last()); mom = np.sign(wk.shift(1) - wk.shift(14))           # tendencia de 13 semanas, conocida el viernes
yw2, yw10 = (y2.groupby(y2.index.to_period('W')).last().diff() * 100), (y10.groupby(y10.index.to_period('W')).last().diff() * 100)
Rw = wr.reindex(W.index); Rw['Y2'], Rw['Y10'] = yw2.reindex(W.index), yw10.reindex(W.index); an = W.index.start_time.year
PER = (('2022-23', an <= 2023), ('2024-26', an >= 2024), ('todo', an > 0))
def linea(nom, r, s):
    o = []; ok = []
    for n, m in PER:
        x, z = r[m], pd.Series(np.asarray(s), r.index)[m]; k = x.notna() & z.notna(); x, z = x[k], z[k]; a, b = x[z > 0], x[z < 0]
        if len(a) < 5 or len(b) < 5: o.append(f'{n}: pocos casos ({len(a)}/{len(b)})'); ok.append(np.nan); continue
        d = a.mean() - b.mean(); t = d / np.sqrt(a.var() / len(a) + b.var() / len(b)); ok.append(d if n != 'todo' else t)
        o.append(f'{n}: alc {a.mean():+.2f} ({int((a > 0).sum())}/{len(a)}) · baj {b.mean():+.2f} ({int((b > 0).sum())}/{len(b)}) · dif {d:+.2f} (t {t:+.1f}) · con signo {(np.sign(z) * x)[z != 0].mean():+.2f} · siempre largo {x.mean():+.2f}')
    v = 'APRUEBA' if ok[0] > 0 and ok[1] > 0 and ok[2] >= 2 else 'pista' if ok[0] > 0 and ok[1] > 0 else 'no vale'
    print(f'  {nom:38s} [{v}]'); [print('       ', l) for l in o]
print(f'Semanas {len(W)} ({W.index[0]} a {W.index[-1]}). Lectura: a favor {int((W.e == 2).sum())}, algo a favor {int((W.e == 1).sum())}, algo en contra {int((W.e == -1).sum())}, en contra {int((W.e == -2).sum())}; aprieta {int(W.apr.sum())}. Estrés {int((W.estres < 0).sum())}.')
print('\n219 · AUD/JPY y NZD/JPY con la lectura del domingo')
for p in ('AUDJPY', 'NZDJPY'): linea(p + ' lado', Rw[p], W.lado); linea(p + ' solo estados fuertes', Rw[p], W.fuerte)
print('\n220 · Bolsa con la lectura del domingo')
for p in ('NAS100', 'US2000', 'SP500'): linea(p + ' lado', Rw[p], W.lado); linea(p + ' solo estados fuertes', Rw[p], W.fuerte)
print('\n221 · Bolsa con «capas en estrés» (lo que hace hoy el informe, en mecánico)')
for p in ('NAS100', 'US2000', 'SP500', 'AUDJPY', 'NZDJPY'): linea(p + ' estrés → bajista', Rw[p], W.estres)
for c, nom in (('d5', '2 años +10 pb'), ('hy5', 'HY +15 pb'), ('pmax', 'tensión prevista'), ('mv5', 'MOVE +5 %')):
    s = np.where(W[c] >= {'d5': 10, 'hy5': 15, 'pmax': .5, 'mv5': 5}[c], -1, 1)
    for p in ('NAS100', 'US2000'): linea(f'   {p} solo {nom}', Rw[p], s)
print('\n222-224 · Dólar, euro y yen')
for p, sg in (('USDX', 1), ('EURUSD', -1), ('USDJPY', 1)):
    linea(p + ' 2 años 5 ses (±5 pb)', Rw[p], sg * W.t5); linea(p + ' 2 años 20 ses (±10 pb)', Rw[p], sg * W.t20); linea(p + ' tendencia 13 sem', Rw[p], mom[p].reindex(W.index))
print('\n225 · Bonos (cambio de rentabilidad la semana siguiente, pb; «alc» = se esperaba que la rentabilidad subiera)')
for p in ('Y2', 'Y10'): linea(p + ' 2 años 5 ses', Rw[p], W.t5); linea(p + ' 2 años 20 ses', Rw[p], W.t20)
print('\n226 · Bolsa y pares con su tendencia de 13 semanas')
for p in ('NAS100', 'US2000', 'SP500', 'AUDJPY', 'NZDJPY'): linea(p + ' tendencia 13 sem', Rw[p], mom[p].reindex(W.index))
print('\nBASE: semanas al alza y media (%), por mitad'); 
for n, m in PER: print('  ', n, {p: f'{int((Rw[p][m] > 0).sum())}/{int(Rw[p][m].notna().sum())} {Rw[p][m].mean():+.2f}' for p in A})
W.join(Rw).to_pickle('/tmp/w/Wbias.pkl'); W.join(Rw).to_csv('semanas_bias.csv')
