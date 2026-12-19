"""Cómo cambia cada capa de contexto el lado del día según la sorpresa (biblioteca 2006-2026, mirando atrás)."""
import csv, json, bisect
R = [r for r in csv.DictReader(open('biblioteca.csv')) if r['clase']]
# capa USD: tendencia del dólar amplio en 3 meses antes del evento
S = {}
for r in csv.DictReader(open('../2026-12-18-caso-a-caso/datos/DTWEXBGS.csv')):
    k = list(r); v = r[k[1]]
    if v not in ('', '.'): S[r[k[0]]] = float(v)
F = sorted(S)
def usd3m(d):
    i = bisect.bisect_left(F, d) - 1
    j = bisect.bisect_left(F, F[i][:4] + F[i][4:]) - 63
    if i < 63: return ''
    c = S[F[i]] / S[F[i-63]] - 1
    return 'USD_al_alza' if c > 0.02 else ('USD_a_la_baja' if c < -0.02 else 'USD_lateral')
for r in R: r['usd_tendencia'] = usd3m(r['fecha'])
CAPAS = ['descontado', 'que_manda', 'liquidez', 'geopolitica', 'macro_global', 'riesgo_de_fondo', 'usd_tendencia']
alc = lambda c: c in ('on', 'lateral alcista'); baj = lambda c: c in ('off', 'lateral bajista')
out = {}
for tipo in ['cpi', 'nfp', 'fomc']:
    for sor in (['caliente', 'frio'] if tipo != 'fomc' else ['caliente', 'frio', 'en_linea']):
        base = [r for r in R if r['tipo'] == tipo and r['sorpresa'] == sor]
        for capa in CAPAS:
            for val in sorted({r[capa] for r in base if r[capa]}):
                G = [r for r in base if r[capa] == val and (alc(r['clase']) or baj(r['clase']))]
                if len(G) < 6: continue
                a = sum(alc(r['clase']) for r in G)
                usd = [float(r['fx_USD']) for r in base if r[capa] == val and r['fx_USD']]
                out.setdefault(f'{tipo}|{sor}', []).append(dict(capa=capa, valor=val, n=len(G), pct_alcista=round(100*a/len(G)),
                    usd_medio=round(sum(usd)/len(usd), 2) if usd else None))
json.dump(out, open('capas_resultados.json', 'w'), indent=1, ensure_ascii=False)
for k, v in out.items():
    print('\n==', k)
    for x in v: print(f"  {x['capa']:16s} {x['valor']:22s} n={x['n']:3d} alcista {x['pct_alcista']:3d} %  USD {x['usd_medio']}")
