"""Uso: python3 capas.py <base> <semanas:...> <motor.py> <paquete> <move.csv> <R.json> <D.json del ensayo> <historial.json>"""
import sys, os, json, glob, re
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE, SEMS, MOT, PAQ, MOVE, RJ, EJ, HJ = sys.argv[1:9]
sys.argv = ['x', BASE, SEMS, MOT]
src = open(BASE + '/2026-12-22-comparacion-funding/comparar.py').read().split("def prev(i")[0].replace("AQUI = os.path", "_A = os.path"); exec(src)
res = {}
# A
norm = lambda s: (lambda s: None if not s or 'NO CONFIRMA' in s else 'estrés' if 'CONFIRMA' in s else 'calma' if 'CONTRADICE' in s else 'mixta' if 'MIXTA' in s else None)((s or '').upper())
D3 = [json.load(open(p)) for c in SEMS.split(':') for p in sorted(glob.glob(c + '/*/datos3.json'))]; D3 = [d for d in D3 if d.get('capas')] + [json.load(open(EJ))['d3']]
print('cortes', [(d['corte'], d['rev'][-1]) for d in D3]); T = {}
for a, b in zip(D3, D3[1:]):
    B = {c['capa']: norm(c['senal']) for c in b['capas']}
    for c in a['capas']:
        x, y = norm(c['senal']), B.get(c['capa'])
        if x and y: T.setdefault(c['capa'], []).append((x, y))
for k, v in T.items():
    o = {'n': len(v), 'acierto': sum(x == y != 'mixta' for x, y in v), 'a medias': sum('mixta' in (x, y) for x, y in v), 'fallo': sum(x != y and 'mixta' not in (x, y) for x, y in v), 'secuencia': ' '.join({'estrés': 'E', 'calma': 'C', 'mixta': 'M'}[x] for x, _ in v) + ' ' + {'estrés': 'E', 'calma': 'C', 'mixta': 'M'}[v[-1][1]]}
    res.setdefault('A', {})[k] = o; print('A', k, o)
# B
def ser(n):
    o = {}
    for f in sorted(glob.glob(PAQ + '/2026-*/series.csv')):
        for l in open(f):
            q = l.split(',')
            if q[0] == n and q[2]: o[q[1]] = float(q[2])
    return o
def larga(p):
    z = pd.read_csv(p); z.columns = ['f', 'v']; z['v'] = pd.to_numeric(z.v, errors='coerce'); return z.dropna().set_index('f').v.to_dict()
hist = lambda n: larga(BASE + f'/2026-12-18-base-historica/datos/{n}.csv')
hy = pd.Series({**hist('BAMLH0A0HYM2'), **ser('BAMLH0A0HYM2')}) * 100; dg = pd.Series({**hist('DGS2'), **ser('DGS2')}) * 100; mv = pd.Series(larga(MOVE))
for s_ in (hy, dg, mv): s_.index = pd.to_datetime(s_.index)
hy, dg, mv = (x.sort_index() for x in (hy, dg, mv)); hy = hy[hy.index.weekday < 5]
srf = {x['fecha']: x.get('srf_bn') for x in json.load(open(HJ))['funding_dias']}; srf.update({k: v for k, v in ser('SRF_aceptado').items() if k not in srf})
R = {r[0]: r[1] for r in json.load(open(RJ))}; r = []
for f, v in V.items():
    d = pd.Timestamp(f)
    if d not in S or v['p'] is None or f not in R or np.isnan(pb[S.get_loc(d)]): continue
    lun = d - pd.Timedelta(days=d.weekday()); ref = lambda s_: s_[s_.index < lun].iloc[-1]; hoy = lambda s_: s_[s_.index <= d].iloc[-1]
    e = dict(fun=int(Y[S.get_loc(d)] == 1 or (srf.get(f) or 0) >= 5), cre=int(hoy(hy) - ref(hy) >= 15), mov=int(hoy(mv) >= 110 or hoy(mv) / ref(mv) >= 1.1), exp=int(hoy(dg) - ref(dg) >= 10))
    e['conj'] = int(e['fun'] or e['cre'] + e['mov'] + e['exp'] >= 2); m = lambda k: R[f][k]['off'] - R[f][k]['on']
    r.append(dict(f=f, **e, n=e['fun'] + e['cre'] + e['mov'] + e['exp'], v69=m('v6.9.1'), v610=m('v6.10'), lin=v['p'], p065=int(v['inf']), dhy=round(hoy(hy) - ref(hy)), dmv=round(100 * (hoy(mv) / ref(mv) - 1), 1), d2=round(hoy(dg) - ref(dg))))
F = pd.DataFrame(r); F.to_json('/tmp/amplia_dias.json', orient='records'); print(F.to_string())
def auc(p, y):
    a, b = p[y == 1].values, p[y == 0].values; return None if not len(a) or not len(b) else round(float(((a[:, None] > b).sum() + .5 * (a[:, None] == b).sum()) / len(a) / len(b)), 2)
av = {'v69': F.v69 >= 8, 'v610': F.v610 >= 8, 'lin': F.lin >= 30, 'p065': F.p065 == 1}
for t in ('conj', 'fun', 'cre', 'mov', 'exp'):
    y = F[t]; o = {'dias': len(F), 'estres': int(y.sum())}
    for k, a in av.items(): o[k] = {'auc': auc(F[k], y), 'avisos': int(a.sum()), 'aciertos': int(y[a].sum()), 'sorpresas': int(y[~a].sum())}
    res.setdefault('B', {})[t] = o; print('B', t, o)
# capa propia: el domingo «confirma estrés» frente a si hubo algún día de estrés en esa capa la semana siguiente
nom = {'Funding': 'fun', 'Crédito': 'cre', 'MOVE': 'mov', 'FedWatch': 'exp'}; F['w'] = pd.to_datetime(F.f) - pd.to_timedelta(pd.to_datetime(F.f).dt.weekday, unit='D')
for c, k in nom.items():
    o = []
    for d in D3[:-1]:
        s_ = {x['capa']: norm(x['senal']) for x in d['capas']}[c]; q = F[F.w == pd.Timestamp(d['obj'][0])]; o.append((d['obj'][0], s_, int(q[k].sum()), len(q)))
    res.setdefault('B_capa', {})[c] = o; print('capa → días de estrés en la semana', c, o)
# C
wk = lambda s_: s_.resample('W-FRI').last().dropna(); c = {'crédito +15 pb': wk(hy).diff() >= 15, 'crédito −10 pb': wk(hy).diff() <= -10, 'MOVE +10 %': wk(mv).pct_change() >= .10, '2 años +10 pb': wk(dg)['2021':].diff() >= 10}
y = pd.Series(Y, S)['2024':]; c['funding, algún día tenso (2024–)'] = y.resample('W-FRI').max().dropna() == 1
for k, z in c.items():
    z = z.iloc[1:]; a = z.shift(1).iloc[1:].astype(bool); b = z.iloc[1:]; o = {'semanas': len(b), 'normal': round(100 * b.mean()), 'tras semana de estrés': [round(100 * b[a].mean()), int(b[a].sum()), int(a.sum())], 'tras semana sin estrés': round(100 * b[~a].mean())}
    res.setdefault('C', {})[k] = o; print('C', k, o)
# cruce: ¿anuncia el crédito o el MOVE tensión de funding la semana siguiente?
fu = c['funding, algún día tenso (2024–)']
for k in ('crédito +15 pb', 'MOVE +10 %', '2 años +10 pb'):
    a = c[k].shift(1).reindex(fu.index).dropna().astype(bool); b = fu.reindex(a.index); res['C'][k + ' → funding'] = [round(100 * b[a].mean()), int(b[a].sum()), int(a.sum()), round(100 * b[~a].mean())]; print('C', k, '→ funding', res['C'][k + ' → funding'])
json.dump(res, open(AQUI + '/resultados.json', 'w'), ensure_ascii=False, indent=1, default=str)
