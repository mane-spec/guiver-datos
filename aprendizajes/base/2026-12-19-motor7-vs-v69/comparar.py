"""Motor 7 v2.1+VIX9D frente a v6.9 publicado (cortes 31-oct, 7-nov, 14-nov). Uso: python3 comparar.py <carpeta con motor7.py, motor7_coef.json y calendario_eventos.json de la rama integracion-motor7-v21>"""
import csv, json, sys, os
T = sys.argv[1]; D = '../2026-12-18-datos-opciones-calendario/datos/'
with open(os.path.join(T, 'series.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(["serie", "fecha", "valor", "unidad", "fuente", "estado", "retraso_dias", "nota"])
    for f, s in (('cboe_VIX.csv', 'VIXCLS'), ('cboe_VIX3M.csv', 'VXVCLS'), ('cboe_VIX9D.csv', 'VIX9D')):
        for r in csv.DictReader(open(D + f)):
            m, d, a = r['DATE'].split('/'); fe = f"{a}-{int(m):02d}-{int(d):02d}"
            if fe >= '2025-06-01': w.writerow([s, fe, r['CLOSE'], '', 'Cboe', '', 0, ''])
c = json.load(open(os.path.join(T, 'calendario_eventos.json')))
for k, v in (('nfp', '2026-11-06'), ('cpi', '2026-11-10'), ('fomc', '2026-10-28')):
    if v not in c[k]: c[k].append(v)
json.dump(c, open(os.path.join(T, 'calendario_eventos.json'), 'w'))
sys.path.insert(0, T); import motor7 as m7
lab = {r['fecha']: r['clase'] for r in csv.DictReader(open('../2026-12-18-etiqueta-v2/dias_v21.csv'))}
hist = json.load(open(os.path.join(T, 'historial.json')))
pub = {s['corte']: [(p['fecha'], p['on'], p['neu'], p['off']) for p in s['prob_emitidas']] for s in hist['semanas']}
def obj(cl):
    if cl == 'on': return (1, 0, 0)
    if cl == 'off': return (0, 0, 1)
    return {'lateral alcista': (.25, .75, 0), 'lateral bajista': (0, .75, .25)}.get(cl, (0, 1, 0))
rps = lambda p, t: ((p[0]-t[0])**2 + (p[0]+p[1]-t[0]-t[1])**2) / 2
bri = lambda p, t: sum((p[i]-t[i])**2 for i in range(3))
tot = {'v69': [0, 0, 0], 'm7': [0, 0, 0], 'base_frec': [0, 0, 0]}; n = 0
for corte, dias in pub.items():
    r = m7.prob(os.path.join(T, 'series.csv'), corte, {'dias': [{'fecha': d[0]} for d in dias]})
    P = {x['fecha']: x for x in r['dias']}
    for f, on, neu, off in dias:
        cl = lab.get(f)
        if not cl: continue
        t = obj(cl); fuerte = cl in ('on', 'off')
        a = (on/100, neu/100, off/100); b = tuple(P[f]['prob'][k]/100 for k in ('on', 'neu', 'off'))
        fq = 0.1495; cc = (fq*0.58, 1-fq, fq*0.42)
        for k, p in (('v69', a), ('m7', b), ('base_frec', cc)):
            tot[k][0] += rps(p, t); tot[k][1] += bri(p, t); tot[k][2] += ((p[0]+p[2]) - fuerte)**2
        n += 1
res = {k: dict(rps=round(v[0]/n, 4), brier_lat=round(v[1]/n, 4), brier_fuerte=round(v[2]/n, 4)) for k, v in tot.items()}
res['n_dias'] = n
json.dump(res, open('resultados.json', 'w'), indent=1); print(res)
