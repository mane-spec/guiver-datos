"""Uso: python3 comparar.py <aprendizajes/base> <carpetas de semanas, separadas por :> <motor.py> <R.json> <evaluacion D.json>"""
import sys, os, json, glob, shutil, subprocess, tempfile, importlib.util
if os.path.isdir('/tmp/pylib'): sys.path.append('/tmp/pylib')
BASE, SEMS, MOT, RJ, EJ = sys.argv[1:6]; BASE = BASE.rstrip('/')
AQUI = os.path.dirname(os.path.abspath(__file__))
s = open(BASE + '/2026-12-22-linea-liquidez/linea.py').read().split("lun = idx")[0]; sys.argv = ['x', BASE, 'x']; exec(s)
E = pd.read_csv(BASE + '/2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha')
sp_ = importlib.util.spec_from_file_location('m', MOT); mo = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(mo)
S = full.index; Y = full['Y'].values; M = full['mec'].values; L0 = pd.Timestamp('2025-12-11')
P = {(0, 0): .11, (0, 1): .22, (1, 0): .47, (1, 1): .47}
lado = lambda c: 'off' if c in ('off', 'lateral bajista') else 'on' if c in ('on', 'lateral alcista') else 'plano'
H = pd.DataFrame([(d, bool(Y[i-3:i].any()), lado(E.clase[d])) for i, d in enumerate(S) if d >= L0 and d in E.index], columns=['d', 'v', 'l'])
def tasas(corte):
    h = H[H.d < corte]; n = h[~h.v]; t = h[h.v]; o = {}
    for k in ('on', 'off'):
        g = ((h.l == k).sum() + 10 / 3) / (len(h) + 10); a = ((n.l == k).sum() + 20 * g) / (len(n) + 20); o[k] = (a, ((t.l == k).sum() + 20 * a) / (len(t) + 20))
    return o
mez = lambda o, w: {k: 100 * (o[k][0] + w * (o[k][1] - o[k][0])) for k in o}
# transmisión tal como está programada, con el motor real sobre cada semana publicada
A = {}
for z in sorted(p for c in SEMS.split(':') for p in glob.glob(c + '/*/datos3.json')):
    if not json.load(open(z)).get('dias'): continue
    q = tempfile.mkdtemp(); shutil.copytree(os.path.dirname(z), q, dirs_exist_ok=True); m = q + '/m_.py'
    open(m, 'w').write(open(MOT).read().replace('FECHA_V610 = "2026-12-31"', 'FECHA_V610 = "2026-01-01"'))
    subprocess.run(['python3', m, 'prob', q + '/datos3.json'], check=True, capture_output=True)
    for x in json.load(open(q + '/datos3.json'))['resultado']['dias']: A[x['fecha']] = x.get('transmision')
R = json.load(open(RJ)); ev = {x['fecha']: x for x in json.load(open(EJ))['evaluacion']['dias']}; rows = []
for f, p, o, lr, g in R:
    if f in ev and lr is None:
        e = ev[f]; o = e['resultado'] if e['resultado'] != 'nc' else None; lr = mo.lado_real(o, e['cesta']) if o else None
        if f == '2026-12-18': lr = ('on', 0)
    if g['estado'] == 'cerrado' or f == '2026-11-26' or not A.get(f): continue
    d = pd.Timestamp(f); cor = d - pd.Timedelta(days=d.weekday()); T = tasas(cor); j = S.searchsorted(d)
    w = A[f]['en_ventana'] / 100; wc = float(Y[max(0, j-3):j].any())
    rows.append(dict(f=f, sem=str(cor.date()), viejo=p['v6.9.1'], nuevo=p['v6.10'], A=A[f], B=mez(T, w), C=mez(tasas(d - pd.Timedelta(days=1)), wc), w=w, wc=wc, o=o, s=lr[0] if lr else None, pe=lr[1] if lr else 0, fu=o in ('on', 'off'), sofr=j <= len(S) and S[min(j, len(S)) - 1] >= d - pd.offsets.BDay(1)))
K = ('viejo', 'nuevo', 'A', 'B', 'C'); mm = lambda p: p['on'] - p['off']; res = {}
def tot(z, n):
    q = [r for r in z if r['pe']]; o = {}
    for k in K:
        ok = lambda zz: f"{sum((mm(r[k]) > 0) == (r['s'] == 'on') for r in zz if mm(r[k]))}/{sum(1 for r in zz if mm(r[k]))}"
        sh = lambda s_: np.mean([100 * r[k]['off'] / (r[k]['on'] + r[k]['off']) for r in z if r['s'] == s_]).round(1)
        o[k] = {'brier': round(sum(r['pe'] * mo.brier_lado(r[k], r['s']) for r in q) / sum(r['pe'] for r in q), 4), 'aciertos': ok([r for r in z if r['s']]), 'fuertes': ok([r for r in z if r['fu']]), 'dice off': sum(mm(r[k]) < 0 for r in z), 'off medio en dias off/on': (float(sh('off')), float(sh('on')))}
    res[n] = o; print(n, len(z), len(q)); [print('  ', k, v) for k, v in o.items()]
tot([r for r in rows if r['f'] < '2026-12'], 'nov'); tot([r for r in rows if r['f'] >= '2026-12'], 'dic'); tot(rows, 'todo'); tot([r for r in rows if r['f'] >= '2026-12-14'], '14-18 dic')
# diferencia de Brier por semanas
rng = np.random.default_rng(1); sem = sorted({r['sem'] for r in rows}); q = [r for r in rows if r['pe']]
for a, b in (('viejo', 'B'), ('nuevo', 'B'), ('nuevo', 'C'), ('viejo', 'A'), ('nuevo', 'A')):
    x = np.array([[sum(r['pe'] * (mo.brier_lado(r[a], r['s']) - mo.brier_lado(r[b], r['s'])) for r in q if r['sem'] == c), sum(r['pe'] for r in q if r['sem'] == c)] for c in sem]); t = x[rng.integers(0, len(sem), (8000, len(sem)))].sum(1); u = t[:, 0] / t[:, 1]
    res[f'{a} - {b}'] = [round(float(v), 4) for v in (x[:, 0].sum() / x[:, 1].sum(), *np.percentile(u, [5, 95]))]; print(a, '-', b, res[f'{a} - {b}'])
av = [r for r in rows if r['A']['destaca']]; res['rojos'] = [(r['f'], r['s'], r['fu']) for r in av]; print('días en rojo', len(av), [(r['f'], r['s']) for r in av])
ven = [r for r in rows if r['wc']]; print('tras tensión real', [(r['f'], r['s']) for r in ven], '| fuera', pd.Series([r['s'] for r in rows if not r['wc']]).value_counts(dropna=False).to_dict())
# todo el régimen, sin mirar adelante
r = []
for i, d in enumerate(S):
    if d < L0 or d not in E.index or len(H[H.d < d]) < 60: continue
    cor = d - pd.Timedelta(days=d.weekday()); k = S.searchsorted(cor) - 2; v = 1
    for j in (i-1, i-2, i-3): v *= 1 - (Y[j] if j <= k else P[(int(M[j]), int(Y[k]))])
    b, c = mez(tasas(cor), 1 - v), mez(tasas(d - pd.Timedelta(days=1)), float(Y[i-3:i].any())); h = H[H.d < cor]; l = lado(E.clase[d])
    f0 = {z: 100 * (h.l == z).mean() for z in ('on', 'off')}
    r.append((d, *[x[z] for x in (b, c, f0) for z in ('on', 'off')], l))
F = pd.DataFrame(r, columns=['d', 'Bon', 'Boff', 'Con', 'Coff', 'Fon', 'Foff', 'l']); g = {'n': len(F)}
for z in ('on', 'off'): g[z] = {k: round(float(((F[k + z] / 100 - (F.l == z)) ** 2).mean()), 4) for k in 'BCF'}
Q = F[F.l != 'plano']; g['aciertos'] = {k: f"{int(((Q[k+'on'] > Q[k+'off']) == (Q.l == 'on')).sum())}/{len(Q)}" for k in 'BCF'} | {'siempre on': f"{int((Q.l == 'on').sum())}/{len(Q)}"}
Q = F[F.Coff > F.Con]; g['C dice off'] = {'n': len(Q), **{k: int((Q.l == k).sum()) for k in ('off', 'on', 'plano')}}; Q = F[F.Coff <= F.Con]; g['C dice on'] = {'n': len(Q), **{k: int((Q.l == k).sum()) for k in ('off', 'on', 'plano')}}
res['regimen'] = g; print(g); res['dias'] = rows; print('último SOFR', S[-1].date())
json.dump(res, open(AQUI + '/resultados.json', 'w'), ensure_ascii=False, indent=1, default=float)
for x in rows: print(x['f'], *[f"{x[k]['on']:.0f}/{x[k]['off']:.0f}" for k in K], 'w', x['w'], x['wc'], x['s'], 'F' if x['fu'] else '')
