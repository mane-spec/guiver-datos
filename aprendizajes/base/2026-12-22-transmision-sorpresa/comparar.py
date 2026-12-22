"""Anexo 3: la señal nueva frente a los otros modelos, por semanas. Tras medir.py y replay.py."""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()): exec(open('medir.py').read().split('# ---- S3')[0])
T0 = pd.read_pickle('/tmp/w/T_sin.pkl'); out = {}
V = W[W.index.start_time >= pd.Timestamp('2024-01-08')].copy(); V['r'] = gr(wr).reindex(V.index) * 100; V['sp'] = wr.SP500.reindex(V.index) * 100; V['fl'] = wr[FL].mean(axis=1).reindex(V.index) * 100
for k in ('v691', 'v610'): V[k] = pd.Series({pd.Period(lu, 'W'): np.mean([p['on'] - p['off'] for p in g]) for lu, g in T0.groupby('lu')[k]}).reindex(V.index)
med = mv.rolling(250).median(); V['mv'] = [bool(mv[mv.index < q.start_time].iloc[-1] > med[med.index < q.start_time].iloc[-1]) for q in V.index]; V['ten'] = V.pmax >= .5
S_ = {'v6.9.1': V.v691, 'v6.10': V.v610, 'sesgo de la semana': -(V.ten.astype(int) + V.mv.astype(int)), 'nivel previsto': -V.pmax, 'saldo de sorpresas': -V.sw, 'saldo + tensión prevista': -(V.sw.rank() + V.pmax.rank())}
def fila(s, T, y):
    s, yv, sp = s.reindex(T.index), T[y], T.sp; m = s.notna() & yv.notna(); s, yv, sp = s[m], yv[m], sp[m]
    r = np.corrcoef(s.rank(), yv.rank())[0, 1]; x = s.rank().values; P = [np.corrcoef(np.roll(x, k), yv.rank())[0, 1] for k in range(1, len(x))]
    t = pd.qcut(s.rank(method='first'), 3, labels=['off', 'medio', 'on']); a, b = yv[t == 'on'], yv[t == 'off']
    z = (s - s.mean()) / s.std(); X = np.c_[np.ones(len(z)), sp, z]; c = np.linalg.lstsq(X, yv.values, rcond=None)[0]; e = yv.values - X @ c; se = np.sqrt(e.var(ddof=3) * np.linalg.inv(X.T @ X)[2, 2])
    on, of = t == 'on', t == 'off'; f = lambda q: round(float(yv[q].mean()), 2) if q.sum() > 2 else None
    return dict(n=len(s), rho=round(float(r), 2), p=round(float(np.mean(np.array(P) >= r)), 3), suben_on=f'{int((a > 0).sum())}/{len(a)}', suben_off=f'{int((b > 0).sum())}/{len(b)}', media_on=round(a.mean(), 2), media_off=round(b.mean(), 2), dif=round(a.mean() - b.mean(), 2),
                c=round(float(c[2]), 2), t=round(float(c[2] / se), 1), sp_sube=(f(on & (sp > 0)), f(of & (sp > 0)), int((on & (sp > 0)).sum()), int((of & (sp > 0)).sum())), sp_baja=(f(on & (sp <= 0)), f(of & (sp <= 0)), int((on & (sp <= 0)).sum()), int((of & (sp <= 0)).sum())))
for n, a, b in (('A', '2025-12-15', '2027'), ('B', '2024', '2025-12-14'), ('A+B', '2024', '2027')):
    T = V[(V.index.start_time >= pd.Timestamp(a)) & (V.index.start_time <= pd.Timestamp(b))]; print('\n==', n, len(T), 'pares suben', int((T.r > 0).sum()), 'media', T.r.mean().round(2), 'S&P sube', int((T.sp > 0).sum()), 'beta pares/S&P', round(np.polyfit(T.sp.dropna(), T.r[T.sp.notna()], 1)[0], 2))
    for y in ('r', 'nota', 'fl'):
        for k, s in S_.items(): o = fila(s, T, y); out[f'{n} {y} {k}'] = o; print(y, k, o)
json.dump(out, open('resultados_comparar.json', 'w'), ensure_ascii=False, indent=1, default=str)
