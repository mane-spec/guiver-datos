"""Anexo 4. Tras medir.py y replay.py."""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()): exec(open('medir.py').read().split('# ---- S3')[0])
T0 = pd.read_pickle('/tmp/w/T_sin.pkl').set_index('d'); out = {}
est = lambda z: 'a favor' if z <= -1 else 'algo a favor' if z < 0 else 'algo en contra' if z < .8 else 'en contra'; ORD = ['a favor', 'algo a favor', 'algo en contra', 'en contra']
V = W.dropna(subset=['sw', 'par']).copy(); V['e'] = V.sw.map(est); V['r'] = gr(wr).reindex(V.index) * 100; V['fl'] = wr[FL].mean(axis=1).reindex(V.index) * 100; V['an'] = V.index.start_time.year
V['med'] = [D.sofr[:q.start_time - pd.Timedelta(days=3)].iloc[-20:].median() for q in V.index]
def tab(T): return {e: (f"{len(v)} sem ({100 * len(v) / len(T):.0f} %) · suben {int((v.r > 0).sum())}/{len(v)} · media {v.r.mean():+.2f} % · cesta {v.nota.mean():+.2f} · flojos {v.fl.mean():+.2f} %" if len(v) else '0') for e in ORD for v in [T[T.e == e]]}
print('SEMANA'); 
for a, T in list(V.groupby('an')) + [('2024-2026', V[V.an >= 2024]), ('2022-2023', V[V.an <= 2023])]:
    print(a, len(T), 'SOFR−IORB mediano', round(T.med.median(), 1)); [print('   ', k, v) for k, v in tab(T).items()]; out[f'semana {a}'] = tab(T)
    f, c = T[T.sw < 0], T[T.sw >= 0]; print('    a favor (los dos)', f'{int((f.r > 0).sum())}/{len(f)} {f.r.mean():+.2f} %', '| en contra (los dos)', f'{int((c.r > 0).sum())}/{len(c)} {c.r.mean():+.2f} %')
print('\nSEMANA según lo cerca que está el SOFR del IORB (mediana de 20 sesiones)')
for n, m in (('lejos (< −5 pb)', V.med < -5), ('cerca (≥ −5 pb)', V.med >= -5)):
    T = V[m]; f, c = T[T.sw < 0], T[T.sw >= 0]; print('  ', n, len(T), 'a favor', f'{int((f.r > 0).sum())}/{len(f)} {f.r.mean():+.2f} %', '| en contra', f'{int((c.r > 0).sum())}/{len(c)} {c.r.mean():+.2f} %', '| años', sorted(set(T.an)))
print('\nDÍA: aviso de tensión del domingo')
Zd = pd.DataFrame({'p': R0.D, 'y': R0.y}); Zd['an'] = Zd.index.year; Zd['a'] = pd.cut(Zd.p, [-1, .3, .5, 2], labels=['normal', 'vigilar', 'probable'], right=False)
for a, T in Zd.groupby('an'): print(a, {str(k): f"{len(v)} días ({100 * len(v) / len(T):.0f} %), tensos {int(v.y.sum())}" for k, v in T.groupby('a', observed=False)})
print('\nDÍA: lado del motor'); T = T0[T0.lado.notna()].copy(); T['an'] = T.index.year; T['e'] = V.e.reindex(T.index.to_period('W')).values; T['pd'] = gr(dr).reindex(T.index) * 100
for k in ('v691', 'v610'):
    m = T[k].map(lambda p: p['on'] - p['off']); T[k + 'm'] = m; T[k + 's'] = np.where(m >= 0, 'on', 'off'); T[k + 'c'] = m.abs() >= 8
    for a, G in list(T.groupby('an')) + [('todo', T)]:
        ok = G[k + 's'] == G.lado; c = G[k + 'c']; print(k, a, f"probable {int(c.sum())}/{len(G)} ({100 * c.mean():.0f} %) acierta {int(ok[c].sum())}/{int(c.sum())} | ligero acierta {int(ok[~c].sum())}/{int((~c).sum())} | dice on {int((G[k+'s']=='on').sum())}, off {int((G[k+'s']=='off').sum())} | acaban on {(G.lado=='on').mean():.2f}")
print('\nJUNTOS: lado del motor y semana de liquidez'); lq = T.e.map({'a favor': 'on', 'algo a favor': 'on', 'algo en contra': 'off', 'en contra': 'off'}); fu = T.e.isin(['a favor', 'en contra'])
for k in ('v691', 'v610'):
    ok = T[k + 's'] == T.lado; co = T[k + 's'] == lq; sg = np.where(T[k + 's'] == 'on', 1, -1)
    for n, m in (('coinciden', co), ('discrepan', ~co & lq.notna()), ('coinciden y liquidez fuerte', co & fu), ('discrepan y liquidez fuerte', ~co & fu)):
        print(k, n, f"{int(ok[m].sum())}/{int(m.sum())} = {ok[m].mean():.3f} | pares del día a favor del motor {(T.pd[m] * sg[m]).mean():+.3f} %")
    for a, G in T.groupby('an'):
        c2 = (G[k + 's'] == lq.reindex(G.index)) ; o2 = G[k + 's'] == G.lado; print('   ', a, 'coinciden', f"{int(o2[c2].sum())}/{int(c2.sum())}", 'discrepan', f"{int(o2[~c2].sum())}/{int((~c2).sum())}")
print('\nLECTURA DIARIA PROPUESTA (motor v6.9.1; probable si margen ≥ 8 o liquidez fuerte del mismo lado)')
for k in ('v691', 'v610'):
    pr = T[k + 'c'] | ((T[k + 's'] == lq) & fu); ok = T[k + 's'] == T.lado
    for a, G in list(T.groupby('an')) + [('todo', T)]:
        p = pr.reindex(G.index); o = ok.reindex(G.index); print(k, a, f"probable {int(p.sum())}/{len(G)} ({100 * p.mean():.0f} %) acierta {int(o[p].sum())}/{int(p.sum())} = {o[p].mean():.2f} | ligero {int((~p).sum())} acierta {o[~p].mean():.2f}")
print('\nSOLO LIQUIDEZ como lado del día'); ok = lq == T.lado
for a, G in list(T.groupby('an')) + [('todo', T)]:
    o = ok.reindex(G.index); f = fu.reindex(G.index); print(a, f"todos {int(o.sum())}/{len(G)} = {o.mean():.3f} | fuerte {int(o[f].sum())}/{int(f.sum())} = {o[f].mean():.3f} | siempre on {(G.lado == 'on').mean():.3f}")
T.to_pickle('/tmp/w/Tb.pkl'); V.to_pickle('/tmp/w/Vb.pkl')
