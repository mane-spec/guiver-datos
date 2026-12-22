"""Descriptivo, visto después: saldo de sorpresas × tensión prevista, valor para la semana del 21-dic y tamaño en porcentaje."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('medir.py').read().split('# ---- S3')[0])
V = W[W.index.start_time >= pd.Timestamp('2024-01-01')].copy(); V['ten'] = V.pmax >= .5; V['r'] = gr(wr).reindex(V.index) * 100
for n, a, b in (('A', '2025-12-15', '2027'), ('B', '2024', '2025-12-14')):
    T = V[(V.index.start_time >= pd.Timestamp(a)) & (V.index.start_time <= pd.Timestamp(b))]; T = T[T.par.notna()]
    print(n, 'todas', f'{int((T.par > 0).sum())}/{len(T)}')
    for k, c in T.groupby([np.where(T.sw > 0, 'peor de lo previsto', 'mejor'), np.where(T.ten, 'tensión prevista', 'sin tensión')]): print('  ', k, f'suben {int((c.par > 0).sum())}/{len(c)} media {c.r.mean():.2f} %')
    for k, c in T.groupby(np.where(T.sw > 0, 'peor de lo previsto', 'mejor')): print('  ', k, f'suben {int((c.par > 0).sum())}/{len(c)} media {c.r.mean():.2f} %')
z = S[(S.index >= '2026-12-11') & (S.index <= '2026-12-17')]; print('sorpresas para la semana del 21-dic', z.round(2).to_dict(), 'saldo', round(z.sum(), 2)); print('percentil', round((V.sw < z.sum()).mean(), 2)); print('SOFR último', D.index[-1], D.sofr.iloc[-5:].tolist(), R0.nivE.iloc[-5:].round(1).tolist())
