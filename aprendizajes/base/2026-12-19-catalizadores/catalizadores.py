"""Días de catalizador (fin de mes, IPC, empleo, FOMC) frente al resto, 2007–2026, etiqueta v2.1. Uso: catalizadores.py <dias_v21.csv> <biblioteca.csv>"""
import csv, sys, math, datetime as dt
from collections import defaultdict
D = [r for r in csv.DictReader(open(sys.argv[1])) if r['clase'] and '2007-01-01' <= r['fecha'] <= '2026-12-11']
B = list(csv.DictReader(open(sys.argv[2])))
ev = defaultdict(set); evr = {}
for r in B: ev[r['fecha']].add(r['tipo']); evr[(r['fecha'], r['tipo'])] = r
f = [r['fecha'] for r in D]
fin = {f[i] for i in range(len(f) - 1) if f[i][:7] != f[i + 1][:7]}           # último día hábil del mes
ini = {f[i] for i in range(1, len(f)) if f[i][:7] != f[i - 1][:7]}            # primer día hábil
def grupo(d):
    g = []
    for t in ('cpi', 'nfp', 'fomc'):
        if t in ev[d]: g.append(t)
    if d in fin: g.append('fin_mes')
    if d in ini: g.append('inicio_mes')
    return g
LADO = {'on': 'on', 'lateral alcista': 'on', 'off': 'off', 'lateral bajista': 'off'}
def resumen(rs):
    n = len(rs); fu = [r for r in rs if r['clase'] in ('on', 'off')]
    on = sum(r['clase'] == 'on' for r in rs); off = sum(r['clase'] == 'off' for r in rs)
    lado = [LADO[r['clase']] for r in rs if r['clase'] in LADO]
    nota = sum(float(r['nota']) for r in rs) / n
    return dict(n=n, fuertes=round(100 * len(fu) / n, 1), on=round(100 * on / n, 1), off=round(100 * off / n, 1),
                off_entre_fuertes=round(100 * off / len(fu), 1) if fu else None,
                bajista_entre_con_lado=round(100 * sum(x == 'off' for x in lado) / len(lado), 1), nota_media=round(nota, 3))
def p2(a, n, b, m):
    p = (a + b) / (n + m); se = math.sqrt(p * (1 - p) * (1 / n + 1 / m)); z = (a / n - b / m) / se
    return round(math.erfc(abs(z) / math.sqrt(2)), 4)
resto = [r for r in D if not grupo(r['fecha'])]
out = {'resto': resumen(resto)}
for g in ('cpi', 'nfp', 'fomc', 'fin_mes', 'inicio_mes', 'cualquier_catalizador'):
    rs = [r for r in D if (grupo(r['fecha']) if g == 'cualquier_catalizador' else g in grupo(r['fecha']))]
    s = resumen(rs)
    a = sum(r['clase'] in ('on', 'off') for r in rs); b = sum(r['clase'] in ('on', 'off') for r in resto)
    s['p_fuertes_vs_resto'] = p2(a, len(rs), b, len(resto))
    la = [LADO[r['clase']] for r in rs if r['clase'] in LADO]; lb = [LADO[r['clase']] for r in resto if r['clase'] in LADO]
    s['p_bajista_vs_resto'] = p2(sum(x == 'off' for x in la), len(la), sum(x == 'off' for x in lb), len(lb))
    out[g] = s
# lado con la sorpresa conocida (IPC y empleo): caliente / frío / en línea
cls = {r['fecha']: r['clase'] for r in D}
for t in ('cpi', 'nfp'):
    for sp in ('caliente', 'frio', 'en_linea'):
        rs = [{'clase': cls[r['fecha']], 'nota': next(x['nota'] for x in D if x['fecha'] == r['fecha'])} for r in B if r['tipo'] == t and r['sorpresa'] == sp and r['fecha'] in cls]
        if rs: out[f'{t}_{sp}'] = resumen(rs)
import json; print(json.dumps(out, indent=1)); json.dump(out, open('catalizadores.json', 'w'), indent=1)
