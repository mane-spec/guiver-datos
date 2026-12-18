"""Comprobación fuera de muestra con velas diarias 2021-01 a 2024-10-15: asimetría de mechas de la semana previa
(5 días, hasta la apertura del día del evento) frente al lado del riesgo del día (apertura->cierre).
Ojo: no separa antes/después del dato. Uso: python3 diario_2021.py /tmp/vt"""
import sys, csv, json, math
sys.argv = sys.argv[:2]
exec(open('mechas.py').read().split('# eventos y sorpresas')[0])
def diaria(i, d):
    hs = [DATA[i][(d, h)] for h in range(24) if (d, h) in DATA[i]]
    return (hs[0][0], max(b[1] for b in hs), min(b[2] for b in hs), hs[-1][3]) if hs else None
def med(i, d):
    ds = [x for x in DIAS[i] if x < d]
    if len(ds) < 25 or d not in DIAS[i]: return None
    rng = [diaria(i, x) for x in ds[-20:]]; a = sum(r[1]-r[2] for r in rng)/20
    pre = [diaria(i, x) for x in ds[-5:]]; po = pre[0][0]
    hoy = diaria(i, d)
    return dict(asim=(max(r[1] for r in pre)-po - (po-min(r[2] for r in pre)))/a, neto=(hoy[0]-po)/a, reac=(hoy[3]-hoy[0])/a)
sg = lambda x: (x > 0) - (x < 0)
res = {}
for modo in ['evento', 'sin_evento']:
    evs = {(r['fecha']): r['tipo'] for r in csv.DictReader(open(B)) if '2024-10-16' <= r['fecha'] <= '2026-12-10'}
    fechas = sorted(evs) if modo == 'evento' else [d for d in DIAS['SP500'] if '2024-10-16' <= d <= '2026-12-10' and d not in evs]
    por = {}
    for d in fechas:
        m = [med(i, d) for i in ['AUDJPY', 'NAS100', 'SP500']]
        if None in m: continue
        R = {k: sum(x[k] for x in m)/3 for k in m[0]}
        t = evs.get(d, 'nada')
        por.setdefault(t, []).append(sg(R['asim']) == sg(R['reac']))
        por.setdefault('todos', []).append(sg(R['asim']) == sg(R['reac']))
    for t, v in por.items():
        n, k = len(v), sum(v)
        res[f'{modo}_{t}'] = dict(n=n, aciertos=k, pct=round(100*k/n, 1), p=round(binom_p(k, n), 4))
json.dump(res, open('diario_reciente_resultados.json', 'w'), indent=1); print(json.dumps(res, indent=0))
