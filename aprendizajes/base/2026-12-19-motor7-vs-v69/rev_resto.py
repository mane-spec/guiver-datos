"""REV niveles 4 y 5 en las 6 semanas (31-oct a 6-dic): pistas paralelas y funding/transmisión. Uso: rev_resto.py <hist.csv> <series_a.csv> <series_b.csv> <carpeta motor7>"""
import csv, sys, json, datetime as dt
HIST, SA, SB, T = sys.argv[1:5]
sys.path.insert(0, T); import motor7 as m7
ser = {}
for p in (SA, SB):
    for r in csv.DictReader(open(p)):
        if r['valor'] in ('', None): continue
        try: ser.setdefault(r['serie'], {})[r['fecha']] = float(r['valor'])
        except ValueError: pass
H = list(csv.DictReader(open(HIST)))
P = {}
for corte in sorted({x['corte'] for x in H}):
    c0 = dt.date.fromisoformat(corte); v = c0 - dt.timedelta(days=(c0.weekday() - 4) % 7)
    for d in m7.prob(f'{T}/series.csv', v.isoformat(), {'dias': [{'fecha': x['dia_evaluado']} for x in H if x['corte'] == corte]})['dias']: P[d['fecha']] = d['prob']
def ret(s, f):
    d = ser.get(s, {}); fs = sorted(k for k in d if k < f)
    return (d[f] / d[fs[-1]] - 1) * 100 if f in d and fs else None
O = {'on': (1, 0, 0), 'neu': (0, 1, 0), 'off': (0, 0, 1)}
bri = lambda p, t: sum((p[i] - t[i]) ** 2 for i in range(3))
pistas = {'NASDAQ100': 0.7, 'AUDJPY_BCE': 0.3, 'SP500': None}
out = {'pistas': {}, 'funding': {}}
filas = []
for x in H:
    f = x['dia_evaluado']
    if f not in P or f > '2026-12-11': continue
    probs = {'v69': (int(x['on'])/100, int(x['neutral'])/100, int(x['off'])/100), 'm7': tuple(P[f][k]/100 for k in ('on', 'neu', 'off')),
             'base': tuple(int(z)/100 for z in x['base_usada'].split('/')), 'fija': (.3, .4, .3)}
    fila = dict(fecha=f, corte=x['corte'], cesta=x['resultado_real'], probs=probs)
    for s, u in pistas.items():
        r = ret(s, f); fila[s] = r
        if u and r is not None: fila[s + '_clase'] = 'on' if r >= u else 'off' if r <= -u else 'neu'
    so = ser['SOFR'].get(f); io = ser['IORB'].get(f)
    fs = sorted(k for k in ser['SOFR'] if k < f); so_prev = ser['SOFR'][fs[-1]] if fs else None
    if so is not None and io is not None:
        sp = round((so - io) * 100); fila['sofr_iorb_pb'] = sp
        fi = sorted(k for k in ser['IORB'] if k < f); io_prev = ser['IORB'][fs[-1]] if fs and fs[-1] in ser['IORB'] else (ser['IORB'][fi[-1]] if fi else None)
        sp_prev = round((so_prev - io_prev) * 100) if so_prev is not None and io_prev is not None else None
        fila['tenso'] = sp >= 5 or (sp_prev is not None and sp - sp_prev >= 2)   # sube ≥ 2 pb el diferencial SOFR − IORB
    # tensión prevista (aproximación mecánica): fin/inicio de mes (último o primer día hábil) o el TGA sube ≥ 20 bn ese día
    d = dt.date.fromisoformat(f); sig = d + dt.timedelta(days=1)
    while sig.weekday() >= 5: sig += dt.timedelta(days=1)
    ant = d - dt.timedelta(days=1)
    while ant.weekday() >= 5: ant -= dt.timedelta(days=1)
    fin_mes = sig.month != d.month or ant.month != d.month
    tga = ser.get('TGA_cierre', {}); ftg = sorted(k for k in tga if k < f)
    sube_tga = f in tga and ftg and tga[f] - tga[ftg[-1]] >= 20
    fila['prevista'] = bool(fin_mes or sube_tga); fila['fin_mes'] = fin_mes; fila['tga_sube20'] = bool(sube_tga)
    filas.append(fila)
for s in ('NASDAQ100', 'AUDJPY_BCE'):
    z = [f for f in filas if f.get(s + '_clase')]
    out['pistas'][s] = {'n': len(z), 'fuertes': sum(f[s + '_clase'] != 'neu' for f in z),
                        **{k: round(sum(bri(f['probs'][k], O[f[s + '_clase']]) for f in z) / len(z), 4) for k in ('v69', 'm7', 'base', 'fija')},
                        'dir_v69': [sum(1 for f in z if f[s+'_clase'] != 'neu' and (('on' if f['probs']['v69'][0] > f['probs']['v69'][2] else 'off') == f[s+'_clase'])), sum(f[s+'_clase'] != 'neu' for f in z)]}
z = [f for f in filas if 'tenso' in f]
ver = {'acierto': 0, 'fallo': 0, 'sorpresa': 0, 'calma': 0}
for f in z: ver[('acierto' if f['tenso'] else 'fallo') if f['prevista'] else ('sorpresa' if f['tenso'] else 'calma')] += 1
tensos = [f for f in z if f['tenso']]
out['funding'] = {'dias': len(z), 'veredictos': ver, 'tensos': len(tensos),
                  'transmision_off': sum(f['cesta'] == 'off' for f in tensos),
                  'cesta_en_tensos': {c: sum(f['cesta'] == c for f in tensos) for c in ('on', 'neu', 'off', 'nc')},
                  'off_sin_tension': [f['fecha'] for f in z if f['cesta'] == 'off' and not f['tenso']],
                  'm7_pfuerte_tensos_vs_resto': [round(sum(1 - f['probs']['m7'][1] for f in tensos) / max(1, len(tensos)), 3), round(sum(1 - f['probs']['m7'][1] for f in z if not f['tenso']) / max(1, len(z) - len(tensos)), 3)],
                  'v69_off_tensos_vs_resto': [round(sum(f['probs']['v69'][2] for f in tensos) / max(1, len(tensos)), 3), round(sum(f['probs']['v69'][2] for f in z if not f['tenso']) / max(1, len(z) - len(tensos)), 3)]}
with open('rev_resto_dias.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['fecha', 'cesta', 'nasdaq_pct', 'nasdaq_clase', 'audjpy_pct', 'audjpy_clase', 'sp500_pct', 'sofr_iorb_pb', 'tenso', 'prevista', 'v69_off', 'm7_neu'])
    for f in filas: w.writerow([f['fecha'], f['cesta'], *(round(f[k], 2) if isinstance(f.get(k), float) else f.get(k) for k in ('NASDAQ100',)), f.get('NASDAQ100_clase'), round(f['AUDJPY_BCE'], 2) if f.get('AUDJPY_BCE') is not None else '', f.get('AUDJPY_BCE_clase'), round(f['SP500'], 2) if f.get('SP500') is not None else '', f.get('sofr_iorb_pb'), f.get('tenso'), f['prevista'], round(f['probs']['v69'][2]*100), round(f['probs']['m7'][1]*100)])
json.dump(out, open('rev_resto.json', 'w'), indent=1); print(json.dumps(out, indent=1))
