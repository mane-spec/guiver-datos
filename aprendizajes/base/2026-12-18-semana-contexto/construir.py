"""Fichas caso por caso: contexto en tiempo real (fase 2) + consenso + recorrido diario de la semana con velas H1 hasta la vela del dato.
Sin el resultado. Uso: python3 construir.py /tmp/vt2   -> /tmp/lectura/fichas/E*.txt y mapa_ids.json aquí"""
import sys, os, csv, json, random, datetime as dt
VT = sys.argv[1]
sys.path.insert(0, '../2026-12-18-caso-a-caso'); import fase3_dossier as FD
os.chdir('../2026-12-18-mechas-h1'); sys.argv = ['x', VT]
exec(open('mechas.py').read().split('# eventos y sorpresas')[0].replace(
    "INST = ['USDX', 'AUDJPY', 'NAS100', 'SP500', 'EURUSD', 'USDJPY', 'AUDUSD']", "INST = ['USDX','EURUSD','USDJPY','AUDJPY','NAS100','VIX']"))
os.chdir('../2026-12-18-semana-contexto')
cons = {(r['fecha'], r['tipo']): r for r in csv.DictReader(open('../2026-12-18-mechas-h1/consenso_2026.csv'))}
lib = {(r['fecha'], r['tipo']): r for r in csv.DictReader(open('../2026-12-18-biblioteca/biblioteca.csv'))}
FR = {(r['fecha'], r['tipo']): r for r in FD.F}
NOM = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes']
def cifras(f, t):
    c = cons.get((f, t)); l = lib.get((f, t))
    if c and c['real']: return c['real'], c['consenso'], c.get('real_sub'), c.get('consenso_sub')
    return (l['real'], l['consenso'], None, None) if l else (None, None, None, None)
def linea(i, d, hasta):
    hs = [DATA[i][(d, h)] for h in range(hasta) if (d, h) in DATA[i]]
    if not hs: return None
    a = atr(i, d); o = hs[0][0]; c = hs[-1][3]
    pct = 100 * (c / o - 1) if i != 'VIX' else c - o
    u = ' %' if i != 'VIX' else ' pts'
    return f"{i}: {pct:+.2f}{u} ({(c-o)/a:+.2f} ATR; máx {(max(b[1] for b in hs)-o)/a:+.2f}, mín {(min(b[2] for b in hs)-o)/a:+.2f} ATR)"
eventos = sorted(k for k in lib if k[1] in ('cpi', 'nfp') and '2024-10-21' <= k[0] <= '2026-12-10')
os.makedirs('/tmp/lectura/fichas', exist_ok=True)
rnd = random.Random(1812); ids = rnd.sample(range(10000, 99999), len(eventos)); mapa = {}
prev = {}
for f, t in sorted(k for k in lib if k[1] in ('cpi', 'nfp')):
    real, cn, rs, cs = cifras(f, t)
    if (f, t) in eventos:
        i = ids[eventos.index((f, t))]
        x = dt.date.fromisoformat(f); lun = x - dt.timedelta(days=x.weekday())
        L = []
        r = FR.get((f, t))
        L.append(FD.texto(r) if r else f"EVENTO DE HOY: {'IPC' if t=='cpi' else 'empleo (NFP)'} de EE. UU. (sin ficha de contexto en tiempo real)")
        L.append("\nPREVISIÓN (consenso conocido desde el fin de semana)")
        if t == 'cpi':
            L.append(f"- IPC general m/m: consenso {cn} %, dato anterior {prev.get(t,'?')} %" + (f"; subyacente m/m consenso {cs} %" if cs else ""))
        else:
            L.append(f"- Nóminas: consenso {cn} mil, dato anterior {prev.get(t,'?')} mil")
        L.append("\nLO QUE HIZO EL MERCADO ESA SEMANA, DÍA A DÍA (día de 23:00 a 23:00 de Madrid; ATR = rango medio diario de 20 días)")
        dias = [(lun + dt.timedelta(days=k)).isoformat() for k in range(x.weekday())]
        if not dias:
            v = [d for d in DIAS['USDX'] if d < f][-1]; dias = [v]; L.append("(el dato es en lunes: se muestra el viernes anterior)")
        for d in dias:
            L.append(f"{NOM[dt.date.fromisoformat(d).weekday()]}:")
            for ins in INST:
                s = linea(ins, d, 24)
                if s: L.append("  " + s)
        L.append(f"día del dato, hasta las 14:00 de Madrid:")
        for ins in INST:
            s = linea(ins, f, 15)
            if s: L.append("  " + s)
        open(f'/tmp/lectura/fichas/E{i}.txt', 'w').write("\n".join(L))
        mapa[f'E{i}'] = dict(fecha=f, tipo=t, real=real, consenso=cn, real_sub=rs, consenso_sub=cs)
    if real: prev[t] = real
json.dump(mapa, open('mapa_ids.json', 'w'), indent=0)
print(len(mapa), 'fichas')
