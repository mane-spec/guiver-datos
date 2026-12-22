"""S2 en 2018-20 (tras replica2019.py, misma carpeta y mismos argumentos)."""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): exec(open('replica2019.py').read().replace('E=pe,', 'E=pe,').replace(".replace('n=2000', 'n=1000')", ".replace('n=2000', 'n=1000').replace('E=pe,', 'E=pe, nivE=xe,')"))
S = T.sofr - T.nivE; S = S / S.rolling(60, min_periods=30).std().shift(1); L = pd.date_range(S.dropna().index[0], '2020-02-24', freq='W-MON'); r = []
for lu in L:
    m = T.index.searchsorted(lu); w = S.iloc[max(0, m - 6):m - 1]; w = w[w.index >= lu - pd.Timedelta(days=10)]; fr_ = lu + pd.Timedelta(days=4)
    f = lambda x: 100 * np.log(x[:fr_].iloc[-1] / x[:lu - pd.Timedelta(days=1)].iloc[-1]); r.append((w.sum(), f(sp), f(aj), s[lu:fr_].mean()))
r = pd.DataFrame(r, columns=['sw', 'spx', 'audjpy', 'cesta'], index=L).dropna()
for c in ('spx', 'audjpy', 'cesta'):
    x, y = r.sw.rank().values, r[c].rank().values; q = np.corrcoef(x, y)[0, 1]; P = [np.corrcoef(np.roll(x, k), y)[0, 1] for k in range(1, len(x))]; t = pd.qcut(r.sw.rank(method='first'), 3, labels=['mejor', 'medio', 'peor'])
    print('2018-20', c, 'n', len(r), 'rho', round(q, 3), 'p', round(np.mean(np.array(P) <= q), 3), {str(a): f'{int((v > 0).sum())}/{len(v)}' for a, v in r[c].groupby(t, observed=True)})
