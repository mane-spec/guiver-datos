"""PREREGISTRO.md. Se ejecuta en un directorio con replay.py y h1/, tras nivel2.py (nivel.py con nivE y desde 2022)."""
import sys, io, contextlib, json
sys.path.insert(0, '.')
from replay import *
R0 = pd.read_pickle('/tmp/w/R.pkl'); out = {}
SI_ = {'AUDJPY':1,'NZDJPY':1,'CADJPY':1,'GBPJPY':1,'AUDUSD':1,'NZDUSD':1,'AUDCHF':1,'NZDCHF':1,'EURAUD':-1,'GBPAUD':-1,'EURNZD':-1}; FL = ['AUDNZD','EURGBP']; YEN = ['AUDJPY','NZDJPY','CADJPY','GBPJPY']
C_, O_, Hh, Ll, H = {}, {}, {}, {}, {}
for p in list(SI_) + FL + ['SP500']:
    d = pd.read_csv(glob.glob(f'h1/{p}*')[0], sep='\t'); d.columns = [c.strip('<>') for c in d.columns]; t = pd.to_datetime(d.DATE + ' ' + d.TIME, format='%Y.%m.%d %H:%M:%S'); k = (t.dt.dayofweek < 5).values; d, t = d[k], t[k]; f = t.dt.normalize().values
    C_[p], O_[p], Hh[p], Ll[p] = d.groupby(f).CLOSE.last(), d.groupby(f).OPEN.first(), d.groupby(f).HIGH.max(), d.groupby(f).LOW.min(); H[p] = pd.Series(d.OPEN.values, t.values)
C_, O_, Hh, Ll = map(pd.DataFrame, (C_, O_, Hh, Ll)); w = C_.index.to_period('W')
sgn = pd.Series(SI_); wr = np.log(C_.groupby(w).last() / O_.groupby(w).first()); wsd = wr.rolling(52, min_periods=26).std().shift(1); wz = wr / wsd
gr = lambda z, c=list(SI_): (z[c] * sgn[c]).mean(axis=1)
dr = np.log(C_).diff(); dsd = dr.rolling(120, min_periods=60).std().shift(1); LC = np.log(C_)
nota = pd.Series({d: c['nota'] for d, c in R.items()}).astype(float)
PER = {'A': ('2025-12-15', '2026-12-18'), 'B': ('2024-01-01', '2025-12-14'), 'C': ('2022-01-01', '2023-12-31')}
def en(ix, p): a, b = map(pd.Timestamp, PER[p]); s = ix.start_time if isinstance(ix, pd.PeriodIndex) else ix; return (s >= a) & (s <= b)
def rho(x, y, signo):       # signo esperado de la correlación; p por giro circular, una cola
    m = np.isfinite(x) & np.isfinite(y); x, y = pd.Series(x[m]).rank().values, pd.Series(y[m]).rank().values; n = len(x)
    if n < 20: return dict(n=n)
    r = np.corrcoef(x, y)[0, 1]; P = np.array([np.corrcoef(np.roll(x, k), y)[0, 1] for k in range(1, n)]); return dict(n=n, rho=round(float(r), 3), p=round(float((signo * P >= signo * r).mean()), 3))
def cmp(y, a, signo):       # media con/sin, % sube
    m = np.isfinite(y); y, a = y[m], a[m].astype(bool)
    if a.sum() < 3 or (~a).sum() < 3: return dict(n=(int(a.sum()), int((~a).sum())))
    f = lambda b: y[b].mean() - y[~b].mean(); d = f(a); P = np.array([f(np.roll(a, k)) for k in range(1, len(a))]); return dict(n=(int(a.sum()), int((~a).sum())), media=(round(y[a].mean(), 2), round(y[~a].mean(), 2)), sube=(f'{int((y[a] > 0).sum())}/{int(a.sum())}', f'{int((y[~a] > 0).sum())}/{int((~a).sum())}'), p=round(float((signo * P >= signo * d).mean()), 3))
def pon(k, v): out[k] = v; print(k, v)
# ---- semanas
g = R0.index.to_period('W'); W = pd.DataFrame({'niv': R0.niv.groupby(g).mean(), 'pmax': R0.D.groupby(g).max(), 'nte': R0.y.groupby(g).sum()})
W['ult'] = [D.sofr.iloc[max(0, k - 4):k + 1].mean() for k in (int(D.kd[R0.index[g == q][0]]) for q in W.index)]
W['x'] = W.niv - W.ult; sm = [(q.start_time.day - 1) // 7 for q in W.index]; W['sm'] = sm
W['xs'] = W.x - W.groupby('sm').x.transform(lambda s: s.expanding(6).mean().shift(1))
W['par'], W['flo'], W['spx'] = gr(wz).reindex(W.index), wz[FL].mean(axis=1).reindex(W.index), wz.SP500.reindex(W.index)
W['nota'] = nota.groupby(nota.index.to_period('W')).mean().reindex(W.index)
for p in PER:
    T = W[en(W.index, p)]
    for v in ('x', 'xs'):
        for y in ('par', 'nota', 'spx', 'flo'): pon(f'P1 {p} {v} → {y}', rho(T[v].values, T[y].values, -1))
    q = pd.qcut(T.x.rank(method='first'), 3, labels=['se relaja', 'medio', 'se tensa']); pon(f'P1 {p} tercios pares suben', {str(a): f'{int((v > 0).sum())}/{v.notna().sum()} media {v.mean():.2f}' for a, v in T.par.groupby(q, observed=True)})
T = W[W.index.start_time >= pd.Timestamp('2024-01-01')]
for v in ('x', 'xs'): pon(f'P1 A+B {v} → par', rho(T[v].values, T.par.values, -1)); pon(f'P1 A+B {v} → nota', rho(T[v].values, T.nota.values, -1))
# ---- sorpresas
S = (R0.sofr - R0.nivE); S = S / S.rolling(60, min_periods=30).std().shift(1); ix = C_.index
def f3(d, a=0, b=3, cols=list(SI_)):
    i = ix.get_indexer([d])[0]
    if i < 0 or i + b >= len(ix): return np.nan
    r = (LC.iloc[i + b] - LC.iloc[i + a]) / (dsd.iloc[i] * np.sqrt(b - a)); return float((r[cols] * sgn.reindex(cols).fillna(1)).mean())
def n3(d, b=3):
    j = ses.get_indexer([d])[0]; return float(nota.reindex(ses[j + 1:j + 1 + b]).mean()) if j >= 0 and j + b < len(ses) else np.nan
def h9(d, hasta=3):        # desde 9:00 NY (16:00 servidor) de D+1 hasta el cierre de D+3
    i = ix.get_indexer([d])[0]
    if i < 0 or i + hasta >= len(ix) or d < pd.Timestamp('2024-10-15'): return np.nan
    t = ix[i + 1] + pd.Timedelta(hours=16); r = []
    for p in SI_:
        if t not in H[p].index: return np.nan
        r.append(SI_[p] * np.log(C_[p].iloc[i + hasta] / H[p][t]) / (dsd[p].iloc[i] * np.sqrt(hasta - .7)))
    return float(np.mean(r))
Z = pd.DataFrame({'s': S, 'y': R0.y, 'av': R0.D >= .5, 'par': [f3(d) for d in R0.index], 'nota': [n3(d) for d in R0.index], 'h9': [h9(d) for d in R0.index], 'par1': [f3(d, 0, 1) for d in R0.index], 'n1': [n3(d, 1) for d in R0.index]}, index=R0.index)
for p in PER:
    T = Z[en(Z.index, p)]
    for y in ('par', 'nota', 'h9', 'par1', 'n1'): pon(f'S1 {p} sorpresa → {y}', rho(T.s.values, T[y].values, -1))
    k = pd.cut(T.s, [-99, -1, 1, 99], labels=['mejor', 'normal', 'peor']); pon(f'S1 {p} tramos', {str(a): f'n {len(v)} pares {v.par.mean():.2f} suben {(v.par > 0).mean():.2f} nota {v.nota.mean():.2f}' for a, v in T.groupby(k, observed=True)})
sw = [S.iloc[[i for i in range(len(R0)) if (q - 1).start_time - pd.Timedelta(days=3) <= R0.index[i] <= R0.index[max(0, R0.index.searchsorted(q.start_time) - 2)]]].sum() for q in W.index]; W['sw'] = sw
for p in PER:
    T = W[en(W.index, p)]; pon(f'S2 {p} → par', rho(T.sw.values, T.par.values, -1)); pon(f'S2 {p} → nota', rho(T.sw.values, T.nota.values, -1))
# ---- S3 causa
v5 = D.vol.rolling(5).mean(); q75 = v5.rolling(250, min_periods=100).quantile(.75).shift(1); tg5 = D.tga.diff(5); cal_ = (D.fin | D.ini | D.tax | (D.net >= 20)); cal_ = cal_ | cal_.shift(1, fill_value=False)
pr = D.index[(D.Y == 1) & (D.Y.shift(1) != 1)]; pr = pr[pr >= '2022-01-01']
cau = {d: 'escasez' if D.srf[d] >= 5 or tg5[d] >= 30 else 'apalancamiento' if v5[d] > q75[d] else 'calendario' if cal_[d] else 'sin causa' for d in pr}
K = pd.DataFrame({'c': pd.Series(cau)}).join(Z)
for p in ('A', 'B'):
    T = K[en(K.index, p)]; N = Z[en(Z.index, p) & (Z.y == 0)]; pon(f'S3 {p}', {a: f'n {len(v)} pares {v.par.mean():.2f} suben {int((v.par > 0).sum())} nota {v.nota.mean():.2f} nota<0 {int((v.nota < 0).sum())}' for a, v in list(T.groupby('c')) + [('normal', N)]})
# ---- S4
c = pd.read_csv(B + '2026-12-19-fuentes-nuevas/datos/cftc_tff.csv', skipinitialspace=True, low_memory=False); c.columns = [x.strip() for x in c.columns]; c = c[c.iloc[:, 0].str.contains('JAPANESE YEN') & ~c.iloc[:, 0].str.contains('/')]
j = pd.Series((pd.to_numeric(c.Lev_Money_Positions_Long_All, errors='coerce') - pd.to_numeric(c.Lev_Money_Positions_Short_All, errors='coerce')).values / pd.to_numeric(c.Open_Interest_All, errors='coerce').values, pd.to_datetime(c.Report_Date_as_MM_DD_YYYY)).sort_index(); j = j[~j.index.duplicated()]; m52 = j.rolling(52, min_periods=40).median()
W['corto'] = [(lambda a: a[a.index <= q.start_time - pd.Timedelta(days=5)].iloc[-1])(j < m52) for q in W.index]; W['ten'] = W.pmax >= .5; W['yen'] = gr(wz, YEN).reindex(W.index); print('CFTC hasta', j.index[-1])
for p in PER:
    T = W[en(W.index, p) & (W.index.start_time <= j.index[-1] + pd.Timedelta(days=13))]; pon(f'S4 {p} tensión y yen corto → yen', cmp(T.yen.values, (T.ten & T.corto).values, -1)); pon(f'S4 {p} casillas', {str(a): f'n {len(v)} sube {(v > 0).mean():.2f} media {v.mean():.2f}' for a, v in T.yen.groupby([T.ten, T.corto])})
# ---- S5
mx = pd.DataFrame({p: np.log((Hh if SI_[p] > 0 else Ll)[p].groupby(w).agg('max' if SI_[p] > 0 else 'min') / O_[p].groupby(w).first()) * SI_[p] / wsd[p] for p in SI_}).mean(axis=1); mn = pd.DataFrame({p: np.log((Ll if SI_[p] > 0 else Hh)[p].groupby(w).agg('min' if SI_[p] > 0 else 'max') / O_[p].groupby(w).first()) * SI_[p] / wsd[p] for p in SI_}).mean(axis=1)
W['asim'], W['peor'] = (mx + mn).reindex(W.index), mn.reindex(W.index)
for p in PER:
    T = W[en(W.index, p)]
    for y in ('asim', 'peor', 'par', 'nota'): pon(f'S5 {p} tensión prevista → {y}', cmp(T[y].values, T.ten.values, -1))
    if T.ten.sum() > 3: pon(f'S5 {p} percentil 20 con/sin', (round(T.par[T.ten].quantile(.2), 2), round(T.par[~T.ten].quantile(.2), 2)))
# ---- S6
for p in ('A', 'B'):
    T = Z[en(Z.index, p)]; pon(f'S6 {p}', {f'{"aviso" if a else "sin aviso"}/{"tenso" if b else "no tenso"}': f'n {len(v)} pares {v.par.mean():.2f} suben {(v.par > 0).mean():.2f} nota {v.nota.mean():.2f}' for (a, b), v in T.groupby(['av', 'y'])})
    pon(f'S6 {p} falsa alarma → par', cmp(T.par.values, (T.av & (T.y == 0)).values, 1)); pon(f'S6 {p} falsa alarma → nota', cmp(T.nota.values, (T.av & (T.y == 0)).values, 1)); pon(f'S6 {p} sorpresa → par', cmp(T.par.values, (~T.av & (T.y == 1)).values, -1)); pon(f'S6 {p} sorpresa → nota', cmp(T.nota.values, (~T.av & (T.y == 1)).values, -1))
W.to_pickle('/tmp/w/W.pkl'); Z.to_pickle('/tmp/w/Z.pkl'); K.to_pickle('/tmp/w/K.pkl')
json.dump(out, open('resultados.json', 'w'), ensure_ascii=False, indent=1, default=str)
