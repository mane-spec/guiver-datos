"""Regla fija para combinar capas: análogos que coinciden en >= K de las 7 capas, mismo dato y misma sorpresa;
el % se encoge hacia la base del dato con peso 10 (p = (alcistas + 10*base)/(n + 10)).
Uso: python3 combinar.py tipo descontado que_manda liquidez geopolitica macro_global riesgo_de_fondo usd_tendencia"""
import sys, csv
exec(open('capas.py').read().split('CAPAS =')[0])
CAPAS = ['descontado', 'que_manda', 'liquidez', 'geopolitica', 'macro_global', 'riesgo_de_fondo', 'usd_tendencia']
tipo = sys.argv[1]; actual = dict(zip(CAPAS, sys.argv[2:]))
alc = lambda c: c in ('on', 'lateral alcista'); lado = lambda c: c not in ('plano', '')
for sor in ['caliente', 'frio']:
    base = [r for r in R if r['tipo'] == tipo and r['sorpresa'] == sor and lado(r['clase'])]
    pb = sum(alc(r['clase']) for r in base) / len(base)
    for K in (5, 4):
        G = [r for r in base if sum(r[c] == actual[c] for c in CAPAS) >= K]
        a = sum(alc(r['clase']) for r in G); n = len(G)
        p = (a + 10 * pb) / (n + 10)
        usd = [float(r['fx_USD']) for r in G if r['fx_USD']]
        print(f"{tipo} {sor:8s} K>={K}: análogos n={n:2d}, alcistas {a:2d} -> encogido {100*p:.0f} % (base {100*pb:.0f} %), USD medio {sum(usd)/len(usd) if usd else float('nan'):+.2f}; fechas {[r['fecha'] for r in G][:8]}")
