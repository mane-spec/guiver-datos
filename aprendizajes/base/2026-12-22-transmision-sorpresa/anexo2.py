"""Tras medir.py (W.pkl) y replica2019.py."""
import numpy as np, pandas as pd, json, sys
sys.path.insert(0, '.')
W = pd.read_pickle('/tmp/w/W.pkl'); V = W[W.index.start_time >= pd.Timestamp('2024-01-01')].copy(); V['ant'] = V.par.shift(1)
def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y); x, y = pd.Series(x[m]).rank().values, pd.Series(y[m]).rank().values; r = np.corrcoef(x, y)[0, 1]; P = [np.corrcoef(np.roll(x, k), y)[0, 1] for k in range(1, len(x))]; return len(x), round(r, 3), round(float(np.mean(np.array(P) <= r)), 3)
rk = lambda s: s.rank().values.astype(float)
for n, a, b in (('A', '2025-12-15', '2027'), ('B', '2024', '2025-12-14'), ('2024', '2024', '2024-12-29'), ('2025', '2024-12-30', '2025-12-14'), ('A+B', '2024', '2027')):
    T = V[(V.index.start_time >= pd.Timestamp(a)) & (V.index.start_time <= pd.Timestamp(b))]
    s = T.drop(T.sw.abs().nlargest(3).index); T2 = T.dropna(subset=['ant', 'sw', 'par']); X = np.c_[np.ones(len(T2)), rk(T2.ant)]; res = lambda y: y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    print(n, 'pares', rho(T.sw.values, T.par.values), 'cesta', rho(T.sw.values, T.nota.values), 'S&P', rho(T.sw.values, T.spx.values), '| sin 3 extremas', rho(s.sw.values, s.par.values), '| sin inercia', rho(res(rk(T2.sw)), res(rk(T2.par))), '| flojos', rho(T.sw.values, T.flo.values))
# walk-forward
def logit(x, y, l=1.):
    b = np.zeros(2); X = np.c_[np.ones(len(x)), x]
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b)); g = X.T @ (y - p) - np.array([0, l * b[1]]); H = (X * (p * (1 - p))[:, None]).T @ X + np.diag([1e-6, l]); b = b + np.linalg.solve(H, g)
    return b
T = V.dropna(subset=['sw', 'par']); y = (T.par > 0).values.astype(float); x = T.sw.values; sd = T.sw.expanding(20).std().shift(1).values; r = []
for i in range(40, len(T)):
    z = x[:i] / sd[i]; b = logit(z, y[:i]); f = y[:i].mean(); lf = np.log(f / (1 - f)); q = 1 / (1 + np.exp(-(lf + .5 * min(0, b[1]) * (x[i] / sd[i] - z.mean())))); r.append((T.index[i], q, f, y[i], b[1]))
r = pd.DataFrame(r, columns=['w', 'p', 'f', 'y', 'b']).set_index('w')
for n, a in (('2024-10 a dic-2025', r.index.start_time < pd.Timestamp('2025-12-15')), ('A', r.index.start_time >= pd.Timestamp('2025-12-15'))):
    q = r[a]; print('walk-forward', n, len(q), 'Brier', round(((q.p - q.y) ** 2).mean(), 4), 'frecuencia', round(((q.f - q.y) ** 2).mean(), 4), 'rango p', q.p.min().round(2), q.p.max().round(2), 'dice>=.55', f'{int(q.y[q.p >= .55].sum())}/{(q.p >= .55).sum()}', 'dice<.5', f'{int(q.y[q.p < .5].sum())}/{(q.p < .5).sum()}')
print('última', W[['sw', 'x', 'pmax', 'par']].tail(4).round(2), r.tail(2))
