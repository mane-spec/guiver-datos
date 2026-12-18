"""Sensibilidad de T4b a la cesta de riesgo y a la ventana previa (zip completo con VIX). Uso: python3 sensibilidad.py /tmp/vt2"""
import sys, csv, json
sys.argv = sys.argv[:2]
src = open('mechas.py').read().split('# eventos y sorpresas')[0].replace("INST = ['USDX', 'AUDJPY', 'NAS100', 'SP500', 'EURUSD', 'USDJPY', 'AUDUSD']",
      "INST = ['AUDJPY','NAS100','SP500','US2000','Nikkei225','GER40','VIX','NZDJPY','AUDUSD']")
exec(src)
ev = list(csv.DictReader(open('mechas_eventos.csv')))
sg = lambda x: (x > 0) - (x < 0)
CESTAS = {'original': ['AUDJPY','NAS100','SP500'], 'solo_forex': ['AUDJPY','NZDJPY','AUDUSD'],
          'solo_indices': ['NAS100','SP500','US2000','Nikkei225','GER40'], 'VIX_invertido': ['-VIX'],
          'amplia': ['AUDJPY','NZDJPY','AUDUSD','NAS100','SP500','US2000','Nikkei225','GER40','-VIX']}
res = {}
for nombre, cesta in CESTAS.items():
    k = n = 0
    for f in ev:
        h = 21 if f['tipo'] == 'fomc' else 15
        ms = []
        for c in cesta:
            s = -1 if c.startswith('-') else 1
            m = medir(c.lstrip('-'), f['fecha'], h)
            if m: ms.append((s, m))
        if not ms: continue
        asim = sum(s*(m['pre_arriba']-m['pre_abajo']) if s>0 else (m['pre_abajo']-m['pre_arriba']) for s,m in ms)/len(ms)
        reac = sum(s*m['reac'] for s,m in ms)/len(ms)
        n += 1; k += sg(asim) == sg(reac)
    res[nombre] = dict(n=n, aciertos=k, pct=round(100*k/n,1), p=round(binom_p(k,n),4))
json.dump(res, open('sensibilidad_resultados.json','w'), indent=1); print(res)
