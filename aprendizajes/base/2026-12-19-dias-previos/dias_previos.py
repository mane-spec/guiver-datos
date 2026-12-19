import csv, math
D = [r for r in csv.DictReader(open('../2026-12-18-etiqueta-v2/dias_v21.csv')) if r['clase']]
fechas = [r['fecha'] for r in D]; idx = {f: i for i, f in enumerate(fechas)}
B = list(csv.DictReader(open('../2026-12-18-biblioteca/biblioteca.csv')))
ev = {r['fecha']: r for r in B}
datos = {r['fecha']: r for r in B if r['tipo'] in ('cpi', 'nfp')}
previo = {}
for f, r in datos.items():
    j = [i for i, x in enumerate(fechas) if x < f]
    if not j: continue
    j = j[-1]
    for k in range(3):
        if j - k < 0: break
        g = fechas[j - k]
        if g in ev: continue
        previo.setdefault(g, r)
bajo = lambda c: c in ('off', 'lateral bajista'); alto = lambda c: c in ('on', 'lateral alcista')
def zp(a, n, b, m):
    p1, p2 = a/n, b/m; p = (a+b)/(n+m); se = math.sqrt(p*(1-p)*(1/n+1/m))
    z = (p1-p2)/se; return z, math.erfc(abs(z)/math.sqrt(2))
def informe(nombre, filtro_prev, a0='2007', a1='2027'):
    P = [r for r in D if r['fecha'] in previo and filtro_prev(previo[r['fecha']]) and a0 <= r['fecha'] < a1]
    N = [r for r in D if r['fecha'] not in previo and r['fecha'] not in ev and a0 <= r['fecha'] < a1]
    pb = sum(bajo(r['clase']) for r in P); nb = sum(bajo(r['clase']) for r in N)
    pa = sum(alto(r['clase']) for r in P); na = sum(alto(r['clase']) for r in N)
    z, p = zp(pb, len(P), nb, len(N))
    print(f"{nombre:48s} previos n={len(P):4d} bajistas {100*pb/len(P):4.1f} % alcistas {100*pa/len(P):4.1f} % | normales n={len(N):4d} bajistas {100*nb/len(N):4.1f} % alcistas {100*na/len(N):4.1f} % | p={p:.3f}")
todos = lambda r: True
infl = lambda r: r['que_manda'] == 'inflacion' and r['descontado'] == 'subidas'
for a0, a1 in [('2007', '2027'), ('2007', '2017'), ('2017', '2027')]:
    print(f'--- {a0}-{a1}')
    informe('todos los previos (IPC+empleo)', todos, a0, a1)
    informe('previos IPC', lambda r: r['tipo'] == 'cpi', a0, a1)
    informe('previos empleo', lambda r: r['tipo'] == 'nfp', a0, a1)
    informe('previos con inflación al mando y subidas', infl, a0, a1)
    informe('previos con inflación al mando (cualquiera)', lambda r: r['que_manda'] == 'inflacion', a0, a1)
    informe('previos con miedo de fondo', lambda r: r['riesgo_de_fondo'] == 'miedo', a0, a1)
# control: días normales cercanos (±10 sesiones) a datos con miedo de fondo, que no son previos
cerca = set()
for f, r in datos.items():
    if r['riesgo_de_fondo'] != 'miedo' or f not in idx: continue
    i = idx[f]
    for k in range(-10, 11):
        if 0 <= i + k < len(fechas): cerca.add(fechas[i + k])
C = [r for r in D if r['fecha'] in cerca and r['fecha'] not in previo and r['fecha'] not in ev]
cb = sum(bajo(r['clase']) for r in C)
print(f"CONTROL miedo: días normales del mismo periodo n={len(C)} bajistas {100*cb/len(C):.1f} %")
