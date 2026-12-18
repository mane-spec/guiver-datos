"""Preregistro 2. Uso: python3 semana_prevision.py /tmp/vt2"""
import sys, csv, json, datetime as dt
sys.argv = sys.argv[:2]
exec(open('mechas.py').read().split('# eventos y sorpresas')[0])
sg = lambda x: (x > 0) - (x < 0)
cons = {(r['fecha'], r['tipo']): r for r in csv.DictReader(open('consenso_2026.csv'))}
lib = [r for r in csv.DictReader(open(B)) if r['tipo'] in ('nfp', 'cpi', 'fomc')]
for r in lib:
    c = cons.get((r['fecha'], r['tipo']))
    if c and c['real']: r['real'], r['consenso'] = c['real'], c['consenso']
prev = {}; filas = []
for r in sorted(lib, key=lambda x: x['fecha']):
    t = r['tipo']
    esp = None
    if t != 'fomc' and r['consenso'] not in ('', None) and prev.get(t) not in (None, ''):
        d = float(r['consenso']) - float(prev[t]); u = 25 if t == 'nfp' else 0.05
        esp = 1 if d >= u else (-1 if d <= -u else 0)
    if r['real']: prev[t] = r['real']
    r['esp'] = esp; filas.append(r)

def lunes(d):
    x = dt.date.fromisoformat(d); m = x - dt.timedelta(days=x.weekday())
    if m == x: m = x - dt.timedelta(days=3)
    return m.isoformat()

def medir2(i, d, hpub, diario=False):
    a = atr(i, d)
    L = lunes(d)
    if diario:
        pre = ventana(i, L, 0, d, 0)
        hoy = [DATA[i][(d, h)] for h in range(24) if (d, h) in DATA[i]]
        if not pre or not hoy: return None
        po = pre[0][0]
        return dict(asim=(max(b[1] for b in pre) - po - (po - min(b[2] for b in pre))) / a, shock=(hoy[-1][3] - hoy[0][0]) / a, cont=0)
    pre = ventana(i, L, 0, d, hpub); pub = DATA[i].get((d, hpub))
    dia = [DATA[i][(d, h)] for h in range(24) if (d, h) in DATA[i]]
    if not pre or not pub: return None
    po = pre[0][0]
    return dict(asim=(max(b[1] for b in pre) - po - (po - min(b[2] for b in pre))) / a, shock=(pub[3] - pub[0]) / a,
                cont=(dia[-1][3] - pub[3]) / a, reac=(dia[-1][3] - pub[0]) / a)

res = {}; out = []
def prueba(n_, v):
    v = [x for x in v if x is not None]; n = len(v); k = sum(v)
    res[n_] = dict(n=n, aciertos=k, pct=round(100*k/n, 1) if n else None, p=round(binom_p(k, n), 4))

for periodo, a0, a1, diario in [('h1', '2024-10-21', '2026-12-10', False), ('diario', '2021-02-01', '2024-10-15', True)]:
    E = []
    for r in filas:
        if not (a0 <= r['fecha'] <= a1): continue
        h = 21 if r['tipo'] == 'fomc' else 15
        try:
            m = {i: medir2(i, r['fecha'], h, diario) for i in ['USDX', 'AUDJPY', 'NAS100', 'SP500']}
        except Exception as e:
            continue
        if None in m.values(): continue
        R = {k: sum(m[i][k] for i in ['AUDJPY', 'NAS100', 'SP500']) / 3 for k in m['USDX']}
        E.append(dict(fecha=r['fecha'], tipo=r['tipo'], esp=r['esp'], U=m['USDX'], R=R))
    if not diario: out = E
    for t in ['cpi', 'nfp', 'cpi+nfp', 'fomc']:
        F = [e for e in E if (e['tipo'] in t.split('+'))]
        prueba(f'{periodo}_P1_semanaUSD_anticipa_shockUSD_{t}', [sg(e['U']['asim']) == sg(e['U']['shock']) for e in F if e['U']['shock'] != 0])
        prueba(f'{periodo}_P2_semanaRiesgo_lado_{"reac" if not diario else "dia"}_{t}', [sg(e['R']['asim']) == sg(e['R']['reac' if not diario else 'shock']) for e in F])
        if not diario:
            prueba(f'{periodo}_P2b_semanaRiesgo_continuacion_{t}', [sg(e['R']['asim']) == sg(e['R']['cont']) for e in F])
        G = [e for e in F if e['esp'] in (1, -1)]
        prueba(f'{periodo}_P3_semanaUSD_hacia_prevision_{t}', [sg(e['U']['asim']) == e['esp'] for e in G])
        if not diario and G:
            hacia = sorted(e['U']['asim'] * e['esp'] for e in G); med = hacia[len(hacia)//2]
            lejos = [e for e in G if e['U']['asim'] * e['esp'] >= med and e['U']['asim'] * e['esp'] > 0]
            resto = [e for e in G if e not in lejos]
            prueba(f'{periodo}_P4_estirado_hacia_prevision_shock_en_contra_{t}', [sg(e['U']['shock']) == -e['esp'] for e in lejos])
            prueba(f'{periodo}_P4_resto_shock_en_contra_{t}', [sg(e['U']['shock']) == -e['esp'] for e in resto])
json.dump(res, open('semana_prevision_resultados.json', 'w'), indent=1)
with open('semana_prevision_eventos.csv', 'w') as fh:
    fh.write('fecha,tipo,esp,U_asim,U_shock,U_cont,R_asim,R_shock,R_cont,R_reac\n')
    for e in out: fh.write(f"{e['fecha']},{e['tipo']},{e['esp']},{e['U']['asim']:.3f},{e['U']['shock']:.3f},{e['U']['cont']:.3f},{e['R']['asim']:.3f},{e['R']['shock']:.3f},{e['R']['cont']:.3f},{e['R']['reac']:.3f}\n")
for k, v in res.items(): print(k, v)
