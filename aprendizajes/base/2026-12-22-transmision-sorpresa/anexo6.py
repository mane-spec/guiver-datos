"""Anexo 6. Tras medir.py. Uso: python3 anexo6.py <carpeta base-historica/datos>"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): exec(open('medir.py').read().split('# ---- S3')[0])
B = sys.argv[1]; y2 = pd.read_csv(B + '/DGS2.csv'); y2 = pd.Series(pd.to_numeric(y2.iloc[:, 1], errors='coerce').values, pd.to_datetime(y2.iloc[:, 0])).dropna()
V = W.dropna(subset=['sw']).copy(); V['r'] = gr(wr).reindex(V.index) * 100; V = V.dropna(subset=['r']); V['an'] = V.index.start_time.year
def hasta(s, q, n): x = s[:q.start_time - pd.Timedelta(days=2)]; return x.iloc[-1], x.iloc[-1 - n]
c1, c2, c3 = [], [], []
for q in V.index:
    a, b = hasta(D.iorb, q, 65); c1.append('sube' if a > b else 'baja' if a < b else 'igual')
    a2, b2 = hasta(y2, q, 65); d = (a2 - b2) * 100; c2.append('sube' if d >= 25 else 'baja' if d <= -25 else 'plano'); c3.append('sube' if a2 > a else 'baja')
V['C1'], V['C2'], V['C3'] = c1, c2, c3; PER = (('2022-23', V.an <= 2023), ('2024-26', V.an >= 2024))
print('1. EL CICLO SOLO: pares de riesgo por estado (semanas, suben, media %)')
for c in ('C1', 'C2', 'C3'):
    for n, m in PER: print('  ', c, n, {k: f'{len(v)} sem, {int((v.r > 0).sum())}/{len(v)}, {v.r.mean():+.2f}' for k, v in V[m].groupby(c)})
    print('  ', c, 'por año', {a: dict(T[c].value_counts()) for a, T in V.groupby('an')})
print('\n2. EL SALDO DENTRO DE CADA ESTADO DEL CICLO: a favor (saldo < 0) frente a en contra')
for c in ('C1', 'C2', 'C3'):
    for n, m in PER + (('todo', V.an > 0),):
        o = {}
        for k, T in V[m].groupby(c): f, e = T[T.sw < 0].r, T[T.sw >= 0].r; o[k] = f'{f.mean():+.2f} ({len(f)}) vs {e.mean():+.2f} ({len(e)}) → {f.mean() - e.mean():+.2f}'
        print('  ', c, n, o)
print('\n3. REGLAS con el ciclo delante: rendimiento con signo (lado × pares, % semanal) por año, y diferencia on − off')
sal = np.where(V.sw < 0, 1, -1)
def regla(c, R):
    cy = V[c].map({'sube': -1, 'baja': 1}).fillna(0).values
    if R == 'R1': return np.where(cy != 0, cy, sal)
    if R == 'R2': return np.where(cy == -1, -1, sal)
    s = cy + sal; return np.where(s != 0, np.sign(s), sal)
def res(L, nombre):
    V['_l'] = L; g = (V._l * V.r).groupby(V.an).mean().round(2).to_dict(); T = V[V.an >= 2024]; d = T[T._l > 0].r.mean() - T[T._l < 0].r.mean(); U = V[V.an == 2022]; d22 = U[U._l > 0].r.mean() - U[U._l < 0].r.mean() if (U._l > 0).any() and (U._l < 0).any() else float('nan')
    ok = g[2022] >= 0 and d >= .20 and min(g.values()) >= -.15
    print(f'   {nombre:11s} con signo por año {g} | on−off 2024-26 {d:+.2f} | on−off 2022 {d22:+.2f} | dice on {int((V._l > 0).sum())}/{len(V)} | {"CUMPLE" if ok else "no cumple"}')
res(sal, 'saldo solo'); res(np.ones(len(V)), 'siempre on')
for c in ('C1', 'C2', 'C3'):
    res(V[c].map({'sube': -1, 'baja': 1}).fillna(1).values, c + ' solo')
    for R in ('R1', 'R2', 'R3'): res(regla(c, R), f'{c} {R}')
V.to_pickle('/tmp/w/V6.pkl')
