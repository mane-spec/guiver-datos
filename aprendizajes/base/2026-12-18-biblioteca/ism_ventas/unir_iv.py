"""Une la biblioteca ISM/ventas con la clase del día v2.1 y analiza escenarios y capas."""
import json, glob, csv, math, datetime as dt
C = {}
for f in sorted(glob.glob('iv_*.json')): C.update(json.load(open(f)))
dias = {r['fecha']: r['clase'] for r in csv.DictReader(open('../../2026-12-18-etiqueta-v2/dias_v21.csv'))}
U = {'ism': 0.5, 'ventas': 0.2}
filas = []; malas = []
for k, v in C.items():
    f, t = k.split('|')
    d = dt.date.fromisoformat(f)
    if d.weekday() > 4 or (t == 'ism' and d.day > 5): malas.append(k)
    s = None
    try:
        df = float(v['real']) - float(v['consenso']); s = 'caliente' if df >= U[t] else ('frio' if df <= -U[t] else 'en_linea')
    except (TypeError, ValueError): pass
    filas.append(dict(fecha=f, tipo=t, sorpresa=s, clase=dias.get(f, ''), **{c: v.get(c) for c in ['real','consenso','fecha_segura','confianza_consenso','descontado','que_manda','geopolitica','macro_global','liquidez','riesgo_de_fondo','importancia','si_caliente','si_frio','nota']}))
filas.sort(key=lambda x: (x['fecha'], x['tipo']))
with open('biblioteca_iv.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
alc = lambda c: c in ('on', 'lateral alcista'); lado = lambda c: c in ('on', 'lateral alcista', 'off', 'lateral bajista')
def binp(k, n): return min(1, sum(math.comb(n, i) for i in range(n+1) if abs(i-n/2) >= abs(k-n/2)) / 2**n) if n else 1
res = {'fechas_dudosas': malas, 'n_total': len(filas)}
for t in ['ism', 'ventas']:
    for a0, a1 in [('2006', '2019'), ('2019', '2027')]:
        F = [x for x in filas if x['tipo'] == t and a0 <= x['fecha'] < a1 and lado(x['clase'])]
        o = {'n_con_lado': len(F), 'alcista_base': round(100*sum(alc(x['clase']) for x in F)/len(F)) if F else None}
        for s in ['caliente', 'frio', 'en_linea']:
            G = [x for x in F if x['sorpresa'] == s]
            o[f'alcista_si_{s}'] = (len(G), round(100*sum(alc(x['clase']) for x in G)/len(G)) if G else None)
        G = [(x, x['si_caliente'] if x['sorpresa'] == 'caliente' else x['si_frio']) for x in F if x['sorpresa'] in ('caliente', 'frio')]
        G = [(x, l) for x, l in G if l in ('on', 'off')]
        k = sum((l == 'on') == alc(x['clase']) for x, l in G)
        o['escenario_con_sorpresa'] = dict(n=len(G), aciertos=k, pct=round(100*k/len(G)) if G else None, p=round(binp(k, len(G)), 3))
        res[f'{t}_{a0}_{a1}'] = o
json.dump(res, open('resultados_iv.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
