"""Preregistro 3: día a día de la semana del dato. Uso: python3 dia_a_dia.py /tmp/vt2"""
import sys, csv, json, datetime as dt
sys.argv = sys.argv[:2]
exec(open('semana_prevision.py').read().split('def lunes(d):')[0])
NOM = ['lun', 'mar', 'mie', 'jue', 'vie']
def asim_dia(i, d, hasta=24):
    hs = [DATA[i][(d, h)] for h in range(hasta) if (d, h) in DATA[i]]
    if not hs: return None
    o = hs[0][0]; return (max(b[1] for b in hs) - o) - (o - min(b[2] for b in hs))
def dia_entero(i, d):
    hs = [DATA[i][(d, h)] for h in range(24) if (d, h) in DATA[i]]
    return (hs[-1][3] - hs[0][0]) if hs else None
res = {}; cel = {}
for periodo, a0, a1, diario in [('h1', '2024-10-21', '2026-12-10', False), ('diario', '2021-02-01', '2024-10-15', True)]:
    for r in filas:
        if r['tipo'] not in ('cpi', 'nfp') or not (a0 <= r['fecha'] <= a1): continue
        d = r['fecha']; x = dt.date.fromisoformat(d)
        lun = x - dt.timedelta(days=x.weekday())
        previos = [(lun + dt.timedelta(days=k)).isoformat() for k in range(x.weekday())]
        try:
            a = {i: atr(i, d) for i in ['USDX', 'AUDJPY', 'NAS100', 'SP500']}
        except Exception:
            continue
        if diario:
            ush = dia_entero('USDX', d); rre = [dia_entero(i, d) for i in ['AUDJPY', 'NAS100', 'SP500']]
            if ush is None or None in rre: continue
            ush /= a['USDX']; rre = sum(v / a[i] for v, i in zip(rre, ['AUDJPY', 'NAS100', 'SP500'])) / 3
        else:
            pub = DATA['USDX'].get((d, 15)); 
            if not pub: continue
            ush = pub[3] - pub[0]
            rr = []
            for i in ['AUDJPY', 'NAS100', 'SP500']:
                p = DATA[i].get((d, 15)); hs = [DATA[i][(d, h)] for h in range(24) if (d, h) in DATA[i]]
                rr.append((hs[-1][3] - p[0]) / a[i])
            rre = sum(rr) / 3
        dias = [(f'D-{len(previos)-j}', NOM[dt.date.fromisoformat(p).weekday()], p, 24) for j, p in enumerate(previos)]
        if not diario: dias.append(('manana_dato', 'manana_dato', d, 15))
        for etq, nom, p, hasta in dias:
            au = asim_dia('USDX', p, hasta)
            ar = [asim_dia(i, p, hasta) for i in ['AUDJPY', 'NAS100', 'SP500']]
            if au is None or None in ar: continue
            ar = sum(v / a[i] for v, i in zip(ar, ['AUDJPY', 'NAS100', 'SP500'])) / 3
            for clave in sorted({etq, nom}):
                for t in [r['tipo'], 'ambos']:
                    c = cel.setdefault((periodo, clave, t), [[], []])
                    if ush != 0: c[0].append(sg(au) == sg(ush))
                    c[1].append(sg(ar) == sg(rre))
for (periodo, clave, t), (u, rk) in sorted(cel.items()):
    res[f'{periodo}|{clave}|{t}'] = dict(
        usd=dict(n=len(u), pct=round(100*sum(u)/len(u), 1), p=round(binom_p(sum(u), len(u)), 4)) if u else None,
        riesgo=dict(n=len(rk), pct=round(100*sum(rk)/len(rk), 1), p=round(binom_p(sum(rk), len(rk)), 4)) if rk else None)
json.dump(res, open('dia_a_dia_resultados.json', 'w'), indent=1)
for k, v in res.items():
    if v['usd'] and v['usd']['n'] >= 8: print(f"{k:28s} USD {v['usd']['pct']:5.1f}% n={v['usd']['n']:3d} p={v['usd']['p']:.3f} | riesgo {v['riesgo']['pct']:5.1f}% p={v['riesgo']['p']:.3f}")
