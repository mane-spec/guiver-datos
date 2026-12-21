"""Referencia por contexto: todos los días sin tensión con el mismo contexto. Uso: python3 -I referencia.py <aprendizajes/base> <casos_clasificados.csv>"""
import sys, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-20-rebote-forex-regimenes/rebote.py').read().split('# resultados D−1 → D+2')[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
s = fred('2026-12-18-base-historica/datos/SP500.csv').dropna()
spl = s.reindex(idx).ffill(); w = (spl.shift(-2) / spl.shift(1) - 1) * 100
ma = s.rolling(200).mean().reindex(idx).ffill(); baj = (spl < ma).shift(1)
d2 = fred('2026-12-18-base-historica/datos/DGS2.csv').dropna().diff(63).reindex(idx).ffill().shift(1)
vx = fred('2026-12-18-base-historica/datos/VIXCLS.csv').dropna().reindex(idx).ffill().shift(1)
R = pd.DataFrame({'w': w, 'tenso': tenso, 'bolsa': np.where(baj, 'bajista', 'alcista'), 'tipos': np.where(d2 > 0, '2Y subiendo', '2Y bajando'),
                  'vixg': np.where(vx >= 20, 'VIX≥20', 'VIX<20')}, index=idx)
R = R[(R.index >= '2018-04-03') & ~R.tenso & R.w.notna()]
for c in (['bolsa'], ['tipos'], ['vixg'], ['bolsa', 'tipos']):
    print(R.groupby(c)['w'].agg(n='size', sube=lambda x: round((x > 0).mean() * 100), media=lambda x: round(x.mean(), 2)).to_string(), '\n')
T = pd.read_csv(sys.argv[2])
real = T[T.dif_pb >= 0]
print('Tensión real (SOFR ≥ IORB):', len(real), 'casos, S&P sube', round((real.spx > 0).mean() * 100), '%')
for c in (['bolsa'], ['tipos'], ['tam'], ['era']):
    print(real.groupby(c).agg(n=('spx', 'size'), sube=('spx', lambda x: round((x > 0).mean() * 100)), media=('spx', lambda x: round(x.mean(), 2))).to_string(), '\n')
print(T[T.sube_pb >= 10][['fecha', 'dif_pb', 'sube_pb', 'causa', 'repo_fed_bn', 'spx', 'audjpy', 'usd']].to_string(index=False))
