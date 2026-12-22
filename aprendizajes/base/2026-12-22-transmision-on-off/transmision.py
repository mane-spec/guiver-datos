"""Uso: python3 transmision.py <aprendizajes/base>"""
import sys, os, json, io, contextlib
if os.path.isdir('/tmp/pylib'): sys.path.append('/tmp/pylib')
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-21-tension-regimen-nuevo/regimen.py').read().split("def fila(d)")[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
with contextlib.redirect_stdout(io.StringIO()): exec(src)
T = ((sp >= 0) & ((sp >= 5) | (sp.diff() >= 2))).where(sp.notna()); rows = []; ep = 0
for i, d in enumerate(idx):
    if i and T.iloc[i - 1] == 1 and not (i > 1 and (T.iloc[max(0, i - 4):i - 1] == 1).any()): ep += 1
    if i < 3 or d not in E.index: continue
    w = [j for j in (i - 1, i - 2, i - 3) if T.iloc[j] == 1]; c = E.clase[d]
    g = 'normal' if not w else 'absorbe' if repo.iloc[w[0]] >= 5 else 'tension'
    rows.append((d, g, ep if w else -i, 'on' if c in ('on', 'lateral alcista') else 'off' if c in ('off', 'lateral bajista') else 'plano', c))
F = pd.DataFrame(rows, columns=['f', 'g', 'ep', 'l', 'c']); res = {}; rng = np.random.default_rng(3)
for per, a, b in (('desde dic-2025', '2025-12-11', '2026-12-31'), ('2019 a dic-2025', '2019-01-01', '2025-12-10')):
    P = F[(F.f >= a) & (F.f <= b)]; N = P[P.g == 'normal']; n0 = {s: (N.l == s).mean() for s in ('on', 'off')}
    for g in ('normal', 'tension', 'absorbe'):
        G = P[P.g == g]; o = {'dias': len(G), 'episodios': int(G.ep.nunique()) if g != 'normal' else None}
        for s in ('on', 'off'):
            k = (G.l == s).sum(); o[s] = round(100 * k / max(len(G), 1)); o[s + '_encogida'] = round(100 * (k + 20 * n0[s]) / (len(G) + 20))
            if g != 'normal' and len(G):
                e = [((x.l == s).sum(), len(x)) for _, x in G.groupby('ep')]; e = np.array(e); q = e[rng.integers(0, len(e), (4000, len(e)))].sum(1); o[s + '_90%'] = np.percentile(100 * q[:, 0] / q[:, 1], [5, 95]).round().tolist()
        o['fuertes on/off'] = [round(100 * (G.c == s).mean()) for s in ('on', 'off')]; res[f'{per} | {g}'] = o; print(per, g, o)
json.dump(res, open(os.path.dirname(os.path.abspath(__file__)) + '/resultados.json', 'w'), ensure_ascii=False, indent=1, default=int)
