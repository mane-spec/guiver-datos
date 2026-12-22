"""Uso: python3 comparar.py <aprendizajes/base> <carpetas de semanas, separadas por :> <motor.py>"""
import sys, os, json, glob, re, shutil, subprocess, tempfile
if os.path.isdir('/tmp/pylib'): sys.path.append('/tmp/pylib')
BASE, SEMS, MOT = sys.argv[1:4]; BASE = BASE.rstrip('/'); AQUI = os.path.dirname(os.path.abspath(__file__))
s = open(BASE + '/2026-12-22-linea-liquidez/linea.py').read().split("lun = idx")[0]; sys.argv = ['x', BASE, 'x']; exec(s)
S = full.index; Y = full['Y'].values.copy(); pb = full['sp'].values; M = full['mec'].values.astype(float).copy()
pm = S.to_period('M'); fin = np.r_[pm[:-1] != pm[1:], False]; ini = np.r_[False, pm[1:] != pm[:-1]]; INF = ((fin | (full['netc'].values >= 20)).astype(float) if 'netc' in full else None)
CAT = ('settle_neto_absorcion20', 'fin_mes', 'fin_trimestre', 'fecha_impuestos', 'impuestos')
V = {}
for z in sorted(p for c in SEMS.split(':') for p in glob.glob(c + '/*/datos3.json')):
    d3 = json.load(open(z))
    if not d3.get('dias'): continue
    q = tempfile.mkdtemp(); shutil.copytree(os.path.dirname(z), q, dirs_exist_ok=True)
    subprocess.run(['python3', MOT, 'prob', q + '/datos3.json'], check=True, capture_output=True); n = {x['fecha']: x['liquidez'] for x in json.load(open(q + '/datos3.json'))['resultado']['dias']}
    pf = d3.get('presion_funding') or {}; ven = set(re.findall(r'\d{4}-\d\d-\d\d', str(pf.get('ventana') or ''))) if pf.get('confirmada') else set()
    for x in d3['resultado']['dias']:
        f = x['fecha']; cat = [t['id'] for t in x.get('traza_direccion', []) if t['id'] in CAT and t.get('pts', 0) > 0]
        V[f] = {'inf': bool(cat) or f in ven, 'cat': cat, 'ven': f in ven, 'p': n[f]['p_off'], 'mot': n[f]['motivo']}
for f, v in V.items():
    d = pd.Timestamp(f)
    if d in S and v['p'] is not None: i = S.get_loc(d); M[i] = float(v['p'] == 47); INF[i] = float(bool(v['cat']))
def prev(i, diario):      # último día con SOFR conocido
    return i - 1 if diario else S.searchsorted(S[i] - pd.Timedelta(days=S[i].weekday())) - 2
def P(i, marca, usa_u, diario=False, N=250):
    k = prev(i, diario); js = np.arange(max(1, k - N + 1), k + 1); f = Y[js].mean(); c = marca[js] == marca[i]
    if usa_u: c &= np.array([Y[max(prev(j, diario), 0)] for j in js]) == Y[k]
    return (Y[js][c].sum() + 10 * f) / (c.sum() + 10), f, Y[k]
def filas(a, b, vivo):
    r = []
    for i, d in enumerate(S):
        if d < pd.Timestamp(a) or d > pd.Timestamp(b) or np.isnan(pb[i]): continue
        f = str(d.date()); v = V.get(f)
        if vivo and (v is None or v['p'] is None): continue
        A, F, u = P(i, M, True); Dd = P(i, M, True, True)[0]; q = INF.copy()
        if v is not None: q[i] = float(v['inf'])
        r.append(dict(f=f, y=Y[i], pb=pb[i], inf=q[i], pinf=P(i, q, False)[0], lin=(v['p'] / 100 if vivo else A), per=u, pper=P(i, np.zeros(len(S)), True)[0], dia=Dd, F=F, m=M[i], cat=v and ','.join(v['cat']) + (' ventana' if v['ven'] else '')))
    return pd.DataFrame(r)
def nota(T, y):
    o = {'dias': len(T), 'tensos': int(y.sum())}
    for n, av, p in (('informe', T.inf == 1, T.pinf), ('linea', T.lin >= .3, T.lin), ('persistencia', T.per == 1, T.pper), ('linea diaria', T.dia >= .3, T.dia), ('informe o persistencia', (T.inf == 1) | (T.per == 1), None), ('frecuencia', None, T.F)):
        o[n] = {} if av is None else {'avisos': int(av.sum()), 'aciertos': int(y[av].sum()), 'falsas': int((1 - y[av]).sum()), 'sorpresas': int(y[~av].sum())}
        if p is not None: o[n]['brier'] = round(float(((p - y) ** 2).mean()), 4)
    return o
res = {}; W = filas('2026-11-02', '2026-12-18', True); A = filas('2025-12-11', '2026-12-18', False)
for n, T in (('nov-dic', W), ('nov', W[W.f < '2026-12']), ('dic', W[W.f >= '2026-12']), ('año', A)):
    res[n] = nota(T, T.y); res[n + ' fuerte ≥10'] = {k: v for k, v in nota(T, (T.pb >= 10).astype(float)).items()}
    print('==', n); [print('  ', k, v) for k, v in res[n].items()]; print('   fuerte', {k: v if not isinstance(v, dict) else (v.get('aciertos'), v.get('sorpresas')) for k, v in res[n + ' fuerte ≥10'].items()})
rng = np.random.default_rng(1)
for n, T in (('nov-dic', W), ('año', A)):
    se = pd.to_datetime(T.f).dt.to_period('W'); u = se.unique()
    for a, b in (('pinf', 'lin'), ('F', 'lin'), ('F', 'pinf'), ('lin', 'dia'), ('pinf', 'dia'), ('F', 'dia')):
        g = (T[a] - T.y) ** 2 - (T[b] - T.y) ** 2; z = np.array([[g[se == w].sum(), (se == w).sum()] for w in u]); t = z[rng.integers(0, len(u), (6000, len(u)))].sum(1); t = t[:, 0] / t[:, 1]
        res[f'{n}: {a} - {b}'] = [round(float(x), 4) for x in (g.mean(), *np.percentile(t, [5, 95]), (t <= 0).mean())]; print(n, a, '-', b, res[f'{n}: {a} - {b}'])
json.dump(res, open(AQUI + '/resultados.json', 'w'), ensure_ascii=False, indent=1)
W.to_json('/tmp/fund_dias.json', orient='records', force_ascii=False); pd.set_option('display.width', 200); print(W.round(2).to_string())
