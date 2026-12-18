"""Control: misma medida T4 en días sin evento (vela de las 15:00 del servidor). Uso: python3 placebo.py /tmp/vt"""
import sys, csv, json
sys.argv = sys.argv[:2]
exec(open('mechas.py').read().split('# eventos y sorpresas')[0])
evs = {r['fecha'] for r in csv.DictReader(open('mechas_eventos.csv'))}
sg = lambda x: (x > 0) - (x < 0)
out = []
for d in DIAS['USDX']:
    if d < '2024-11-01' or d > '2026-12-10' or d in evs: continue
    try:
        m = {i: medir(i, d, 15) for i in ['AUDJPY', 'NAS100', 'SP500']}
    except Exception:
        continue
    if any(v is None for v in m.values()): continue
    R = {k: sum(m[i][k] for i in m) / 3 for k in m['SP500']}
    out.append(R)
n = len(out)
a = sum(sg(r['pre_arriba'] - r['pre_abajo']) == sg(r['reac']) for r in out)
b = sum(sg(r['pre_neto']) == sg(r['reac']) for r in out)
pos = sum(r['reac'] > 0 for r in out)
ev = list(csv.DictReader(open('mechas_eventos.csv')))
pos_ev = sum(float(f['R_reac']) > 0 for f in ev)
pre_pos_ev = sum(float(f['R_pre_arriba']) > float(f['R_pre_abajo']) for f in ev)
res = dict(dias_sin_evento=n, T4b_placebo_pct=round(100*a/n,1), T4a_placebo_pct=round(100*b/n,1),
           reac_positiva_sin_evento_pct=round(100*pos/n,1), reac_positiva_eventos_pct=round(100*pos_ev/len(ev),1),
           mechas_previas_arriba_eventos_pct=round(100*pre_pos_ev/len(ev),1))
json.dump(res, open('placebo_resultados.json','w'), indent=1); print(res)
