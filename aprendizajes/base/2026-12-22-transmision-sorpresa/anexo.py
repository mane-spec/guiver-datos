"""Anexo del PREREGISTRO. Tras medir.py, en el mismo directorio."""
import io, contextlib, json, sys
with contextlib.redirect_stdout(io.StringIO()): exec(open('medir.py').read().split('# ---- S3')[0])
out = {}; Z['inf'] = R0.inf == 1; Z['p'] = R0.D
Z['cal'] = (D.fin | D.ini | D.tax | (D.net >= 20)).reindex(Z.index)
AB = Z[Z.index >= '2024-01-01']; per = {'A': Z[en(Z.index, 'A')], 'B': Z[en(Z.index, 'B')], 'A+B': AB}
def epi(a):          # primera de cada racha de 5 sesiones
    r, u = np.zeros(len(a), bool), -9
    for i, x in enumerate(a):
        if x and i - u >= 5: r[i] = True; u = i
    return r
defs = {'informe': lambda T: T.inf & (T.y == 0), **{f'nivel {u}': (lambda u: lambda T: (T.p >= u / 100) & (T.y == 0))(u) for u in (30, 40, 50, 60)}}
for n, T in per.items():
    for k, f in defs.items():
        a = f(T).values
        for y in ('par', 'nota', 'h9'): pon(f'{n} {k} → {y}', cmp(T[y].values, a, 1))
    for k in ('informe', 'nivel 50'):
        a = defs[k](T).values; pon(f'{n} {k} episodios → nota', cmp(T.nota.values, epi(a), 1)); pon(f'{n} {k} episodios → par', cmp(T.par.values, epi(a), 1))
        c = T.cal.values & ~a & (T.y == 0).values; M = T[a | c]; pon(f'{n} {k} mismo calendario → nota', cmp(M.nota.values, a[a | c], 1)); pon(f'{n} {k} mismo calendario → par', cmp(M.par.values, a[a | c], 1))
    pon(f'{n} informe: aviso cumplido', cmp(T.nota.values, (T.inf & (T.y == 1)).values, -1)); pon(f'{n} informe: aviso cumplido par', cmp(T.par.values, (T.inf & (T.y == 1)).values, -1))
T = W[W.index.start_time >= pd.Timestamp('2024-01-01')]
pon('S2 A+B → par', rho(T.sw.values, T.par.values, -1)); pon('S2 A+B → nota', rho(T.sw.values, T.nota.values, -1))
for p in ('A', 'B'):
    V = W[en(W.index, p)]; q = pd.qcut(V.sw.rank(method='first'), 3, labels=['mejor', 'medio', 'peor']); pon(f'S2 {p} tercios', {str(a): f'pares {int((v.par > 0).sum())}/{len(v)} {v.par.mean():.2f} | cesta {int((v.nota > 0).sum())}/{len(v)} {v.nota.mean():.2f}' for a, v in V.groupby(q, observed=True)})
