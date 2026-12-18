"""Control del preregistro 2: el mismo P1 (asimetría del USDX desde el lunes frente a la vela de las 15:00) en días sin evento. Uso: python3 placebo_semana.py /tmp/vt2"""
import sys, csv, json, datetime as dt
sys.argv = sys.argv[:2]
exec(open('semana_prevision.py').read().split('res = {}; out = []')[0])
evs = {r['fecha'] for r in csv.DictReader(open(B))}
res = {}
for periodo, a0, a1, diario in [('h1', '2024-10-21', '2026-12-10', False), ('diario', '2021-02-01', '2024-10-15', True)]:
    por = {}
    for d in DIAS['USDX']:
        if not (a0 <= d <= a1) or d in evs: continue
        wd = dt.date.fromisoformat(d).weekday()
        if wd > 4: continue
        m = medir2('USDX', d, 15, diario)
        if not m or m['shock'] == 0: continue
        clave = 'viernes' if wd == 4 else 'otros'
        por.setdefault(clave, []).append(sg(m['asim']) == sg(m['shock']))
    for k, v in por.items():
        res[f'{periodo}_{k}'] = dict(n=len(v), aciertos=sum(v), pct=round(100*sum(v)/len(v), 1), p=round(binom_p(sum(v), len(v)), 4))
json.dump(res, open('placebo_semana_resultados.json', 'w'), indent=1); print(res)
