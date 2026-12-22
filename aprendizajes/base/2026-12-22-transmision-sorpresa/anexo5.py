"""Anexo 5. Tras medir.py."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('medir.py').read().split('# ---- S3')[0])
est = lambda z: 'a favor' if z <= -1 else 'algo a favor' if z < 0 else 'algo en contra' if z < .8 else 'en contra'; ORD = ['a favor', 'algo a favor', 'algo en contra', 'en contra']
raw = R0.sofr - R0.nivE; print('A. desviación de la sorpresa diaria (pb) por año:', raw.groupby(raw.index.year).std().round(2).to_dict())
S2 = raw / 2.1
W['sf'] = [S2.iloc[[i for i in range(len(R0)) if (q - 1).start_time - pd.Timedelta(days=3) <= R0.index[i] <= R0.index[max(0, R0.index.searchsorted(q.start_time) - 2)]]].sum() for q in W.index]
V = W.dropna(subset=['sw', 'sf']).copy(); V['r'] = gr(wr).reindex(V.index) * 100; V = V.dropna(subset=['r']); V['an'] = V.index.start_time.year
NJ = [k for k in SI_ if k not in YEN]; V['nj'] = gr(wr, NJ).reindex(V.index) * 100; V['jp'] = gr(wr, YEN).reindex(V.index) * 100
V['med'] = [D.sofr[:q.start_time - pd.Timedelta(days=3)].iloc[-20:].median() for q in V.index]; V['sp'] = wr.SP500.reindex(V.index) * 100
def lin(T, c, col='r'):
    o = []
    for e in ORD:
        v = T[T[c].map(est) == e]; o.append(f"{e} {len(v)} ({100 * len(v) / max(len(T), 1):.0f} %) {int((v[col] > 0).sum())}/{len(v)} {v[col].mean():+.2f}" if len(v) else f"{e} 0")
    return ' | '.join(o)
def dif(T, c, col='r'):
    e = T[c].map(est); f, k = T[e == 'a favor'][col], T[e == 'en contra'][col]
    if len(f) < 3 or len(k) < 3: return f'fuertes {len(f)}+{len(k)}: pocos'
    d = f.mean() - k.mean(); se = (f.var() / len(f) + k.var() / len(k)) ** .5; return f'fuertes {len(f)}+{len(k)} de {len(T)} ({100 * (len(f) + len(k)) / len(T):.0f} %): dif {d:+.2f} % (error típico {se:.2f}, t {d / se:+.1f})'
print('\nB. saldo con desviación fija 2,1 pb (sf) frente al de 60 sesiones (sw)')
for n, T in list(V.groupby('an')) + [('2022-23', V[V.an <= 2023]), ('2024-26', V[V.an >= 2024])]:
    print(n, '\n   fija :', lin(T, 'sf'), '\n         ', dif(T, 'sf'), '\n   móvil:', lin(T, 'sw'), '\n         ', dif(T, 'sw'))
print('\nB2. por signo con desviación fija'); 
for n, T in list(V.groupby('an')): f, c = T[T.sf < 0], T[T.sf >= 0]; print('  ', n, f'a favor {int((f.r > 0).sum())}/{len(f)} {f.r.mean():+.2f} | en contra {int((c.r > 0).sum())}/{len(c)} {c.r.mean():+.2f}')
print('\nC. sin yen (7 pares) y solo yen (4), por signo del saldo móvil')
for n, T in list(V.groupby('an')) + [('2022-23', V[V.an <= 2023]), ('2024-26', V[V.an >= 2024])]:
    f, c = T[T.sw < 0], T[T.sw >= 0]; print('  ', n, f'sin yen {f.nj.mean():+.2f} vs {c.nj.mean():+.2f} | yen {f.jp.mean():+.2f} vs {c.jp.mean():+.2f} | todos {f.r.mean():+.2f} vs {c.r.mean():+.2f}')
print('\nD. año × régimen (mediana 20 sesiones ≥ −5 pb)')
for (a, g), T in V.groupby(['an', V.med >= -5]): f, c = T[T.sw < 0], T[T.sw >= 0]; print('  ', a, 'cerca' if g else 'lejos', len(T), f'a favor {f.r.mean():+.2f} ({len(f)}) vs en contra {c.r.mean():+.2f} ({len(c)})')
print('\nE. inercia (2024-26): r = a + b·saldo + c·r(-1) + d·bolsa(-1)')
T = V[V.an >= 2024].copy(); T['r1'] = V.r.shift(1).reindex(T.index); T['s1'] = V.sp.shift(1).reindex(T.index); T = T.dropna(subset=['r1', 's1'])
for cols in (['sw'], ['sw', 'r1', 's1']):
    X = np.column_stack([np.ones(len(T))] + [T[c].values for c in cols]); b, *_ = np.linalg.lstsq(X, T.r.values, rcond=None); e = T.r.values - X @ b; se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * e.var(ddof=X.shape[1]))
    print('  ', cols, {c: f'{b[i + 1]:+.3f} (t {b[i + 1] / se[i + 1]:+.1f})' for i, c in enumerate(cols)})
print('   correlación saldo con r(-1):', round(np.corrcoef(T.sw, T.r1)[0, 1], 2), 'con bolsa(-1):', round(np.corrcoef(T.sw, T.s1)[0, 1], 2))
print('\nF. horizonte: media diaria de los pares por día de la semana (%), 2024-26'); dd = gr(dr) * 100; dd = dd[dd.index.year >= 2024]; sg = V.sw.reindex(dd.index.to_period('W')).values
for n, m in (('a favor', sg < 0), ('en contra', sg >= 0)): x = dd[m]; print('  ', n, x.groupby(x.index.dayofweek).mean().round(3).to_dict(), '| lun-mié', round(x[x.index.dayofweek <= 2].mean() * 3, 2), 'jue-vie', round(x[x.index.dayofweek >= 3].mean() * 2, 2))
print('\nG. amplificación: bolsa de la semana × liquidez (pares, %)')
for n, T in (('2022-23', V[V.an <= 2023]), ('2024-26', V[V.an >= 2024])):
    for b, m in (('bolsa sube', T.sp > 0), ('bolsa baja', T.sp <= 0)): f, c = T[m & (T.sw < 0)], T[m & (T.sw >= 0)]; print('  ', n, b, f'a favor {f.r.mean():+.2f} ({len(f)}) vs en contra {c.r.mean():+.2f} ({len(c)})')
