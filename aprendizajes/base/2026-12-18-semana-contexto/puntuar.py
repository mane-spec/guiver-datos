"""Puntúa la lectura caso por caso de la semana del dato."""
import json, csv, glob, math
M = json.load(open('mapa_ids.json'))
R = {}
for f in glob.glob('respuestas/resp_*.json'): R.update(json.load(open(f)))
EV = {(r['fecha'], r['tipo']): r for r in csv.DictReader(open('../2026-12-18-mechas-h1/mechas_eventos.csv'))}
def binp(k, n): return min(1, sum(math.comb(n, i) for i in range(n+1) if abs(i-n/2) >= abs(k-n/2)) / 2**n) if n else 1
def sorpresa(m):
    if not m['real'] or not m['consenso']: return None
    d = float(m['real']) - float(m['consenso']); u = 25 if m['tipo'] == 'nfp' else 0.05
    if m['tipo'] == 'cpi' and abs(d) < u and m.get('real_sub') and m.get('consenso_sub'): d = float(m['real_sub']) - float(m['consenso_sub'])
    return 'caliente' if d >= u else ('frio' if d <= -u else 'en_linea')
filas = []
for i, m in M.items():
    r = R.get(i); e = EV.get((m['fecha'], m['tipo']))
    if not r or not e: continue
    filas.append(dict(id=i, fecha=m['fecha'], tipo=m['tipo'], limpio=m['fecha'] >= '2026-07-01', sorp=sorpresa(m),
        R=float(e['R_reac']), U=float(e['U_shock']) + float(e['U_cont']), **{k: r.get(k) for k in ['descontado','p_caliente','lado_si_caliente','lado_si_frio','p_on_tras_dato','p_usd_sube_tras_dato','confianza','reconozco_fecha']}))
res = {}
for nombre, F in [('todos', filas), ('limpio_jul_dic_2026', [f for f in filas if f['limpio']]), ('contaminado', [f for f in filas if not f['limpio']]),
                  ('cpi', [f for f in filas if f['tipo']=='cpi']), ('nfp', [f for f in filas if f['tipo']=='nfp'])]:
    o = {}
    G = [f for f in F if f['p_on_tras_dato'] not in (None, 0.5)]
    k = sum((f['p_on_tras_dato'] > 0.5) == (f['R'] > 0) for f in G)
    o['lado_riesgo_antes_del_dato'] = dict(n=len(G), aciertos=k, pct=round(100*k/len(G),1) if G else None, p=round(binp(k,len(G)),3))
    o['brier_riesgo'] = round(sum((f['p_on_tras_dato'] - (f['R']>0))**2 for f in F)/len(F), 3) if F else None
    G = [f for f in F if f['p_usd_sube_tras_dato'] not in (None, 0.5)]
    k = sum((f['p_usd_sube_tras_dato'] > 0.5) == (f['U'] > 0) for f in G)
    o['usd_antes_del_dato'] = dict(n=len(G), aciertos=k, pct=round(100*k/len(G),1) if G else None, p=round(binp(k,len(G)),3))
    G = [f for f in F if f['sorp'] in ('caliente','frio') and f['p_caliente'] not in (None, 0.5)]
    k = sum((f['p_caliente'] > 0.5) == (f['sorp']=='caliente') for f in G)
    o['acierta_sorpresa'] = dict(n=len(G), aciertos=k, pct=round(100*k/len(G),1) if G else None)
    G = [f for f in F if f['sorp'] in ('caliente','frio')]
    G = [(f, f['lado_si_caliente'] if f['sorp']=='caliente' else f['lado_si_frio']) for f in G]
    G = [(f, l) for f, l in G if l in ('on','off')]
    k = sum((l=='on') == (f['R']>0) for f, l in G)
    o['escenario_con_sorpresa_conocida'] = dict(n=len(G), aciertos=k, pct=round(100*k/len(G),1) if G else None, p=round(binp(k,len(G)),3))
    G = [f for f in F if f['descontado'] in ('caliente','frio') and f['sorp']]
    k = sum(f['descontado'] == f['sorp'] for f in G)
    o['descontado_coincide_con_dato'] = dict(n=len(G), aciertos=k)
    o['reconoce_fecha'] = sum(1 for f in F if str(f['reconozco_fecha']).lower() not in ('no','none',''))
    res[nombre] = o
json.dump(res, open('resultados.json','w'), indent=1, ensure_ascii=False)
with open('casos.csv','w',newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(sorted(filas, key=lambda x: x['fecha']))
print(json.dumps(res, indent=1, ensure_ascii=False))
