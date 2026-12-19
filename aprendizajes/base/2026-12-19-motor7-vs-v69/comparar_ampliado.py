"""Motor 7 v2.1+VIX9D frente a v6.9 publicado, cortes 31-oct a 6-dic (historial de Mario, 19-dic-2026)."""
import csv, json, sys, os, datetime as dt
T = sys.argv[1]; HIST = sys.argv[2]; LAB = sys.argv[3]; D = sys.argv[4]
with open(os.path.join(T, 'series.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(["serie", "fecha", "valor", "unidad", "fuente", "estado", "retraso_dias", "nota"])
    for f, s in (('cboe_VIX.csv', 'VIXCLS'), ('cboe_VIX3M.csv', 'VXVCLS'), ('cboe_VIX9D.csv', 'VIX9D')):
        for r in csv.DictReader(open(os.path.join(D, f))):
            m, d, a = r['DATE'].split('/'); fe = f"{a}-{int(m):02d}-{int(d):02d}"
            if fe >= '2025-06-01': w.writerow([s, fe, r['CLOSE'], '', 'Cboe', '', 0, ''])
c = json.load(open(os.path.join(T, 'calendario_eventos.json')))
for k, v in (('nfp', '2026-11-06'), ('cpi', '2026-11-10'), ('fomc', '2026-10-28')):
    if v not in c[k]: c[k].append(v)
json.dump(c, open(os.path.join(T, 'calendario_eventos.json'), 'w'))
sys.path.insert(0, T); import motor7 as m7
lab = {r['fecha']: r['clase'] for r in csv.DictReader(open(LAB))}
pub = {}
for r in csv.DictReader(open(HIST)):
    pub.setdefault(r['corte'], []).append((r['dia_evaluado'], int(r['on']), int(r['neutral']), int(r['off']), r['nota']))
def obj(cl):
    if cl == 'on': return (1, 0, 0)
    if cl == 'off': return (0, 0, 1)
    return {'lateral alcista': (.25, .75, 0), 'lateral bajista': (0, .75, .25)}.get(cl, (0, 1, 0))
rps = lambda p, t: ((p[0]-t[0])**2 + (p[0]+p[1]-t[0]-t[1])**2) / 2
bri = lambda p, t: sum((p[i]-t[i])**2 for i in range(3))
fq = 0.1495; base = (fq*0.58, 1-fq, fq*0.42)
filas = []
for corte, dias in pub.items():
    c0 = dt.date.fromisoformat(corte); viernes = c0 - dt.timedelta(days=(c0.weekday() - 4) % 7)
    r = m7.prob(os.path.join(T, 'series.csv'), viernes.isoformat(), {'dias': [{'fecha': d[0]} for d in dias]})
    P = {x['fecha']: x for x in r['dias']}
    for f, on, neu, off, nota in dias:
        cl = lab.get(f)
        if not cl or f not in P: continue
        t = obj(cl); fuerte = cl in ('on', 'off')
        a = (on/100, neu/100, off/100); b = tuple(P[f]['prob'][k]/100 for k in ('on', 'neu', 'off'))
        fila = dict(corte=corte, fecha=f, clase=cl, v69=a, m7=b)
        for k, p in (('v69', a), ('m7', b), ('base', base)):
            fila[k+'_rps'] = rps(p, t); fila[k+'_bl'] = bri(p, t); fila[k+'_bf'] = ((p[0]+p[2]) - fuerte)**2
        filas.append(fila)
def resumen(fs):
    n = len(fs); return {k: {m: round(sum(f[f'{k}_{m}'] for f in fs)/n, 4) for m in ('rps', 'bl', 'bf')} for k in ('v69', 'm7', 'base')} | {'n': n, 'fuertes': sum(f['clase'] in ('on','off') for f in fs)}
res = {'todo': resumen(filas), 'antes_14nov': resumen([f for f in filas if f['corte'] <= '2026-11-14']), 'nuevas': resumen([f for f in filas if f['corte'] > '2026-11-14'])}
# cuántos días gana cada uno en RPS
res['dias_gana_m7_rps'] = sum(f['m7_rps'] < f['v69_rps'] for f in filas)
semanas = {}
for f in filas: semanas.setdefault(f['corte'], []).append(f)
res['por_semana'] = {k: {'v69': round(sum(x['v69_rps'] for x in v)/len(v), 3), 'm7': round(sum(x['m7_rps'] for x in v)/len(v), 3), 'n': len(v), 'fuertes': sum(x['clase'] in ('on','off') for x in v)} for k, v in semanas.items()}
json.dump(res, open('resultados_ampliado.json', 'w'), indent=1)
with open('dias_ampliado.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['corte', 'fecha', 'clase', 'v69_on', 'v69_neu', 'v69_off', 'm7_on', 'm7_neu', 'm7_off', 'rps_v69', 'rps_m7'])
    for f in filas: w.writerow([f['corte'], f['fecha'], f['clase'], *[round(x*100) for x in f['v69']], *[round(x*100) for x in f['m7']], round(f['v69_rps'], 4), round(f['m7_rps'], 4)])
print(json.dumps(res, indent=1))
