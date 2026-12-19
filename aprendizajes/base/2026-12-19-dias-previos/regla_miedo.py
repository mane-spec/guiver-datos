import csv, math, bisect
exec(open('dias_previos.py').read().split('def zp')[0])
V3 = {}
for r in csv.DictReader(open('../2026-12-18-datos-opciones-calendario/vix3m.csv')):
    k = list(r)
    try: V3[r[k[0]]] = float(r[k[1]])
    except: pass
vix = {r['fecha']: float(r['vix_previo']) for r in D if r['vix_previo']}
F = sorted(vix)
def regla(nombre, f):
    v = vix.get(f)
    if v is None: return None
    if nombre == 'A': return v >= 20
    if nombre == 'B':
        i = F.index(f)
        if i < 250: return None
        h = sorted(vix[x] for x in F[i-250:i]); return v >= h[int(0.7*len(h))]
    if nombre == 'C':
        prev = [x for x in V3 if x < f]
        if not prev: return None
        p = max(prev) if False else None
        return None
# C: usar VIX3M de la víspera
V3F = sorted(V3)
def c_rule(f):
    i = bisect.bisect_left(V3F, f) - 1
    if i < 0 or f not in vix: return None
    return vix[f] / V3[V3F[i]] >= 0.95
def zp(a, n, b, m):
    p = (a+b)/(n+m); se = math.sqrt(p*(1-p)*(1/n+1/m)); z = (a/n-b/m)/se
    return math.erfc(abs(z)/math.sqrt(2))
res = {}
for nombre in 'ABC':
    f_r = (lambda f: c_rule(f)) if nombre == 'C' else (lambda f, n=nombre: regla(n, f))
    for a0, a1 in [('2007','2027'), ('2007','2017'), ('2017','2027')]:
        P = [r for r in D if a0 <= r['fecha'] < a1 and r['fecha'] in previo and f_r(r['fecha'])]
        N = [r for r in D if a0 <= r['fecha'] < a1 and r['fecha'] not in previo and r['fecha'] not in ev and f_r(r['fecha'])]
        pb = sum(bajo(r['clase']) for r in P); nb = sum(bajo(r['clase']) for r in N)
        pa = sum(alto(r['clase']) for r in P)
        print(f"regla {nombre} {a0}-{a1}: previos n={len(P):4d} bajistas {100*pb/len(P):4.1f} % alcistas {100*pa/len(P):4.1f} % | normales n={len(N):4d} bajistas {100*nb/len(N):4.1f} % | dif {100*(pb/len(P)-nb/len(N)):+.1f} p={zp(pb,len(P),nb,len(N)):.3f}")
    P = [r for r in D if r['fecha'] in previo and f_r(r['fecha']) is False]
    pb = sum(bajo(r['clase']) for r in P); print(f"regla {nombre} INACTIVA, días previos: n={len(P)} bajistas {100*pb/len(P):.1f} %")
