"""Mechas y reacción intradía con H1 de VT Markets. Uso: python3 mechas.py /tmp/vt"""
import csv, sys, glob, json, math, datetime as dt
from collections import defaultdict
D = sys.argv[1]
B = '../2026-12-18-biblioteca/biblioteca.csv'
INST = ['USDX', 'AUDJPY', 'NAS100', 'SP500', 'EURUSD', 'USDJPY', 'AUDUSD']

def cargar(nombre):
    f = glob.glob(f'{D}/{nombre}*_H1_*.csv')[0]
    bars = {}
    for r in csv.reader(open(f), delimiter='\t'):
        if r[0].startswith('<'): continue
        d = r[0].replace('.', '-'); h = int(r[1][:2])
        bars[(d, h)] = tuple(map(float, r[2:6]))
    return bars

def dias(bars):
    return sorted({d for d, h in bars})

def binom_p(k, n):  # bilateral
    if n == 0: return 1.0
    p = sum(math.comb(n, i) for i in range(n + 1) if abs(i - n / 2) >= abs(k - n / 2)) / 2 ** n
    return min(1.0, p)

DATA = {i: cargar(i) for i in INST}
DIAS = {i: dias(DATA[i]) for i in INST}

def atr(i, d):
    ds = [x for x in DIAS[i] if x < d][-20:]
    rs = []
    for x in ds:
        hs = [DATA[i][(x, h)] for h in range(24) if (x, h) in DATA[i]]
        if hs: rs.append(max(b[1] for b in hs) - min(b[2] for b in hs))
    return sum(rs) / len(rs)

def ventana(i, d0, h0, d1, h1):
    """barras desde (d0,h0) inclusive hasta (d1,h1) exclusive"""
    out = []
    for (d, h), b in DATA[i].items():
        if (d, h) >= (d0, h0) and (d, h) < (d1, h1): out.append(((d, h), b))
    return [b for _, b in sorted(out)]

def medir(i, d, hpub):
    a = atr(i, d)
    pub = DATA[i].get((d, hpub))
    dia = [DATA[i][(d, h)] for h in range(24) if (d, h) in DATA[i]]
    if not pub or not dia: return None
    ds = [x for x in DIAS[i] if x < d]
    d0 = ds[-5]
    pre = ventana(i, d0, 0, d, hpub)
    po = pre[0][0]; pc = pub[0]
    post = [DATA[i][(d, h)] for h in range(hpub, 24) if (d, h) in DATA[i]]
    cierre = dia[-1][3]
    return dict(
        shock=(pub[3] - pub[0]) / a,
        reac=(cierre - pub[0]) / a,
        cont=(cierre - pub[3]) / a,
        pre_neto=(pc - po) / a,
        pre_arriba=(max(b[1] for b in pre) - po) / a,
        pre_abajo=(po - min(b[2] for b in pre)) / a,
        post_arriba=(max(b[1] for b in post) - pub[0]) / a,
        post_abajo=(pub[0] - min(b[2] for b in post)) / a,
    )

# eventos y sorpresas
ev = []
cons = {(r['fecha'], r['tipo']): r for r in csv.DictReader(open('consenso_2026.csv'))}
for r in csv.DictReader(open(B)):
    if not ('2024-10-16' <= r['fecha'] <= '2026-12-10'): continue
    s = r['sorpresa']
    c = cons.get((r['fecha'], r['tipo']))
    if c and c['real'] and c['consenso']:
        df = float(c['real']) - float(c['consenso'])
        if r['tipo'] == 'cpi' and abs(df) < 0.05 and c['real_sub'] and c['consenso_sub']:
            df = float(c['real_sub']) - float(c['consenso_sub'])
        u = 25 if r['tipo'] == 'nfp' else 0.05
        s = 'caliente' if df >= u else ('frio' if df <= -u else 'en_linea')
    ev.append(dict(fecha=r['fecha'], tipo=r['tipo'], sorpresa=s, si_c=r['si_caliente'], si_f=r['si_frio'], clase=r['clase']))

filas = []
for e in ev:
    h = 21 if e['tipo'] == 'fomc' else 15
    m = {i: medir(i, e['fecha'], h) for i in INST}
    if any(v is None for v in m.values()): continue
    riesgo = {k: (m['AUDJPY'][k] + m['NAS100'][k] + m['SP500'][k]) / 3 for k in m['USDX']}
    f = dict(e)
    for k, v in riesgo.items(): f['R_' + k] = round(v, 3)
    for k, v in m['USDX'].items(): f['U_' + k] = round(v, 3)
    for i in ['EURUSD', 'USDJPY', 'AUDUSD']: f[i + '_reac'] = round(m[i]['reac'], 3)
    filas.append(f)

with open('mechas_eventos.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)

sg = lambda x: (x > 0) - (x < 0)
res = {}
def prueba(nombre, pares):
    pares = [p for p in pares if p is not None]
    n = len(pares); k = sum(pares)
    res[nombre] = dict(n=n, aciertos=k, pct=round(100 * k / n, 1) if n else None, p=round(binom_p(k, n), 4))

for t in ['cpi', 'nfp', 'fomc', 'todos']:
    F = [f for f in filas if t == 'todos' or f['tipo'] == t]
    # T1 escenario
    def t1(f):
        lado = f['si_c'] if f['sorpresa'] == 'caliente' else (f['si_f'] if f['sorpresa'] == 'frio' else None)
        if lado not in ('on', 'off'): return None
        return (f['R_reac'] > 0) == (lado == 'on')
    prueba(f'T1_escenario_{t}', [t1(f) for f in F])
    # T2 semana anticipa shock USD
    prueba(f'T2a_neto_previo_anticipa_shockUSD_{t}', [sg(f['U_pre_neto']) == sg(f['U_shock']) for f in F if f['U_shock'] != 0])
    prueba(f'T2b_mechas_previas_anticipan_shockUSD_{t}', [sg(f['U_pre_arriba'] - f['U_pre_abajo']) == sg(f['U_shock']) for f in F if f['U_shock'] != 0])
    # T3 ya descontado: alineados con mov grande -> continuación en contra?
    med = sorted(abs(f['U_pre_neto']) for f in F)[len(F) // 2] if F else 0
    al = [f for f in F if abs(f['U_pre_neto']) >= med and sg(f['U_pre_neto']) == sg(f['U_shock'])]
    ot = [f for f in F if f not in al]
    prueba(f'T3_descontado_continua_{t}', [sg(f['U_cont']) == sg(f['U_shock']) for f in al])
    prueba(f'T3_resto_continua_{t}', [sg(f['U_cont']) == sg(f['U_shock']) for f in ot])
    # T4 mechas previas del riesgo anticipan lado del riesgo
    prueba(f'T4a_neto_previo_riesgo_anticipa_reac_{t}', [sg(f['R_pre_neto']) == sg(f['R_reac']) for f in F])
    prueba(f'T4b_mechas_previas_riesgo_anticipan_reac_{t}', [sg(f['R_pre_arriba'] - f['R_pre_abajo']) == sg(f['R_reac']) for f in F])
    # T5 descriptivo mechazo y vuelta
    mz = [f for f in F if max(f['R_post_arriba'], f['R_post_abajo']) >= 1 and abs(f['R_reac']) < 0.3]
    res[f'T5_mechazo_y_vuelta_{t}'] = dict(n=len(F), casos=len(mz), fechas=[f['fecha'] for f in mz])
    # extra: sorpresa caliente -> USD shock arriba
    prueba(f'X_caliente_sube_USD_{t}', [(f['U_shock'] > 0) == (f['sorpresa'] == 'caliente') for f in F if f['sorpresa'] in ('caliente', 'frio')])
    prueba(f'X_shock_riesgo_sigue_al_cierre_{t}', [sg(f['R_shock']) == sg(f['R_reac']) for f in F])
json.dump(res, open('mechas_resultados.json', 'w'), indent=1, ensure_ascii=False)
for k, v in res.items(): print(k, {a: b for a, b in v.items() if a != 'fechas'})
