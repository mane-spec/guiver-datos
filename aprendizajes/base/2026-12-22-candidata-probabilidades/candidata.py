"""Uso: python3 candidata.py <aprendizajes/base> <carpeta REPORTES POR PARTES> <guiver-archivo> <motor.py>"""
import sys, os, json, glob, copy, csv, importlib.util
import numpy as np, pandas as pd
sys.path.append('/tmp/pylib') if os.path.isdir('/tmp/pylib') else None
BASE, REP, ARC, MOT = [x.rstrip('/') for x in sys.argv[1:5]]
sp_ = importlib.util.spec_from_file_location('motor', MOT); mo = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(mo)
s = open(BASE + '/2026-12-22-linea-liquidez/linea.py').read().split("lun = idx")[0]
argv = sys.argv; sys.argv = ['x', BASE, 'x']; exec(s); sys.argv = argv
E = pd.read_csv(BASE + '/2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha')
op = pd.read_csv(BASE + '/2026-12-19-funding-tension/datos/nyfed_operaciones.csv', parse_dates=['fecha'])
srf = op[op.tipo == 'Repo'].groupby('fecha')['aceptado'].sum() / 1e9
ses = full.index
lg = lambda p: np.log(p / (1 - p)); inv = lambda z: 1 / (1 + np.exp(-z))
def estado(d, marcado, ult_tenso, ult_f, srf_ult):
    """Con lo sabido el domingo: '' | contagio | absorbe."""
    ant = [x for x in ses[(ses < d)][-3:]]
    c = any(marcado.get(x, 0) for x in ant if x >= d - pd.Timedelta(days=d.weekday())) or (ult_tenso and ult_f in ant)
    return '' if not c else 'absorbe' if srf_ult >= 5 else 'contagio'
# 3. medida del contagio (11-dic-2025 a 23-oct-2026)
filas = []; mk = full['mec'].to_dict(); Y = full['Y']
def fila(d):
    lu = d - pd.Timedelta(days=d.weekday()); k = ses.searchsorted(lu) - 2; dom = srf[(srf.index < lu) & (srf.index >= lu - pd.Timedelta(days=7))]
    return estado(d, mk, bool(Y.iloc[k]), ses[k], dom.iloc[-1] if len(dom) else 0)
for a, b, n in (('2025-12-11', '2026-10-23', 'ajuste'), ('2023-01-01', '2025-12-10', 'antes')):
    for d in ses[(ses >= a) & (ses <= b)]:
        if d in E.index: filas.append((n, d, fila(d), mk[d], E.nota[d] < 0, E.clase[d]))
F = pd.DataFrame(filas, columns=['per', 'f', 'est', 'marc', 'off', 'clase'])
tab = {}
for (p, e), g in F.groupby(['per', 'est']): tab[f'{p}|{e or "resto"}'] = dict(n=len(g), off=round(g.off.mean(), 3), off_fuerte=round((g.clase == 'off').mean(), 3), on_fuerte=round((g.clase == 'on').mean(), 3))
for p, g in F[F.marc == 1].groupby('per'): tab[f'{p}|día marcado'] = dict(n=len(g), off=round(g.off.mean(), 3), off_fuerte=round((g.clase == 'off').mean(), 3), on_fuerte=round((g.clase == 'on').mean(), 3))
print('MEDIDA'); [print('  ', k, v) for k, v in tab.items()]
A = F[F.per == 'ajuste']; r0 = A[A.est == ''].off.mean(); SH = {'': 0.0}
for e in ('contagio', 'absorbe'):
    g = A[A.est == e]; SH[e] = float(lg((g.off.sum() + 20 * r0) / (len(g) + 20)) - lg(r0))
print('DESPLAZAMIENTO a off (log-odds)', {k: round(v, 3) for k, v in SH.items()})
# 1 y 2. candidata sobre las semanas publicadas
LIQ = {k for k, v in mo.FONDO.items() if v[0] == 'funding'}; LD = {'settle_neto_absorcion20', 'fin_mes', 'fin_trimestre', 'tax_date'}
i_ = lambda x: x['id'] if isinstance(x, dict) else x
real = {}
for r in csv.DictReader(open(BASE + '/2026-12-19-motor7-vs-v69/paquete_v69/1_dias_probabilidades_y_resultado.csv')): real[r['dia']] = r
def lado(r):
    o, t, nt = r['resultado'], r['tramo'], r['nota_cesta']
    if o == 'nc': o, t, nt = r['provisional_resultado'], r['provisional_tramo'], r['provisional_nota']
    return o, mo.lado_real(o, {'tramo': t or None, 'nota': float(nt) if nt else None})
out = []
for p in sorted(glob.glob(ARC + '/*/datos3.json')) + sorted(glob.glob(REP + '/semanas/*/datos3.json')):
    d3 = json.load(open(p))
    if not d3.get('dias') or 'fondo' not in d3: continue
    x3 = copy.deepcopy(d3); x3['fondo'] = [f for f in d3['fondo'] if i_(f) not in LIQ]; x3['modo_tension'] = {**(d3.get('modo_tension') or {}), 'por_funding': False}
    for d in x3['dias']: d['direccion'] = [e for e in d.get('direccion', []) if i_(e) not in LD]
    v = {x['fecha']: x['prob'] for x in mo.calcular(copy.deepcopy(d3))['dias']}; c = {x['fecha']: x['prob'] for x in mo.calcular(x3)['dias']}
    for f in v:
        r = real.get(f)
        if not r: continue
        em = {k: float(r[q]) for k, q in (('on', 'on'), ('neu', 'neutral'), ('off', 'off'))}
        def arma(q, enc, sh):
            m = q['on'] + q['off']; z = enc * (lg(q['off'] / m) - lg(.46)) + lg(.46) + sh; o = m * inv(z); return {'on': m - o, 'neu': 100 - m, 'off': o}
        e = fila(pd.Timestamp(f)); P = {'v691': em, 'recal': arma(em, .5, 0), 'C0': arma(c[f], .5, 0), 'C1': arma(c[f], .5, SH[e]), 'moneda': {'on': 50, 'neu': 0, 'off': 50}, 'on54': {'on': 54, 'neu': 0, 'off': 46}}
        o, lr = lado(r); out.append((f, e, o, lr, P))
print('\nDIAS'); 
for f, e, o, lr, P in out: print(f, f'{e:9s}', o or '-', (lr or ('-',))[0], *[k + ' ' + '/'.join(f'{P[k][q]:.0f}' for q in ('on', 'neu', 'off')) for k in ('v691', 'C0', 'C1')])
L = [x for x in out if x[3]]; res = {}
rng = np.random.default_rng(5)
def bl(k): return np.array([mo.brier_lado(x[4][k], x[3][0]) for x in L]), np.array([x[3][1] for x in L])
for k in ('v691', 'recal', 'C0', 'C1', 'moneda', 'on54'):
    b, w = bl(k); b0, _ = bl('v691'); fu = [x for x in out if x[2] in ('on', 'neu', 'off')]
    ac = [(x[4][k]['on'] > x[4][k]['off']) == (x[3][0] == 'on') for x in L if round(x[4][k]['on']) != round(x[4][k]['off'])]
    sem = pd.Series([pd.Timestamp(x[0]).isocalendar()[1] for x in L]); u = sem.unique(); bs = []
    for _ in range(3000):
        ii = np.concatenate([np.where(sem == z)[0] for z in rng.choice(u, len(u))]); bs.append(((b0 - b)[ii] * w[ii]).sum() / w[ii].sum())
    res[k] = {'brier_lado': round(float((b * w).sum() / w.sum()), 4), 'aciertos': f'{sum(ac)}/{len(ac)}', 'mejora_vs_v691_90%': [round(float(q), 3) for q in np.percentile(bs, [5, 95])],
              'brier_3clases': None if k in ('moneda', 'on54') else round(float(np.mean([mo.brier(x[4][k], x[2]) for x in fu])), 4),
              'off_medio_dado_lado': round(float(np.mean([x[4][k]['off'] / (x[4][k]['on'] + x[4][k]['off']) for x in L])), 2)}
print('\nRESULTADO', 'n lado', len(L), 'off real', round(np.mean([x[3][0] == 'off' for x in L]), 2)); [print('  ', k, v) for k, v in res.items()]
json.dump({'medida': tab, 'desplazamiento': SH, 'resultado': res}, open(os.path.dirname(os.path.abspath(__file__)) + '/resultados.json', 'w'), ensure_ascii=False, indent=1)
# añadido después de ver el resultado: intervalo por semanas de la mejora de C1 en 3 clases
fu = [x for x in out if x[2] in ('on', 'neu', 'off')]; g = np.array([mo.brier(x[4]['v691'], x[2]) - mo.brier(x[4]['C1'], x[2]) for x in fu]); sem = np.array([pd.Timestamp(x[0]).isocalendar()[1] for x in fu]); u = np.unique(sem)
bs = [g[np.concatenate([np.where(sem == z)[0] for z in rng.choice(u, len(u))])].mean() for _ in range(3000)]
print('mejora 3 clases C1', len(fu), 'días', round(g.mean(), 3), np.percentile(bs, [5, 95]).round(3), 'por semana', {int(z): round(float(g[sem == z].mean()), 3) for z in u})
print('días con ≥8 puntos:', {k: sum(abs(x[4][k]['on'] - x[4][k]['off']) >= 7.5 for x in out) for k in ('v691', 'C1')}, 'de', len(out))
