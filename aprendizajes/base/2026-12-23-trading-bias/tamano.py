"""Tamaño por estado (no es prueba nueva: describe lo ya medido). Tras bias_bt.py. Uso: tamano.py <h1dir>"""
import sys, glob, numpy as np, pandas as pd, json
H1 = sys.argv[1]; W = pd.read_pickle('/tmp/w/Wbias.pkl'); an = W.index.start_time.year; out = {}
def h1(p):
    d = pd.read_csv(glob.glob(f'{H1}/{p}[-.]*')[0], sep='\t'); d.columns = [c.strip('<>') for c in d.columns]; t = pd.to_datetime(d.DATE + ' ' + d.TIME, format='%Y.%m.%d %H:%M:%S'); k = (t.dt.dayofweek < 5).values; d, t = d[k], t[k]; w = t.dt.to_period('W').values
    g = d.groupby(w); return pd.DataFrame({'peor': (np.log(g.LOW.min() / g.OPEN.first()) * 100), 'mejor': (np.log(g.HIGH.max() / g.OPEN.first()) * 100)})
for p, nom in (('NAS100', 'Nasdaq 100'), ('US2000', 'Russell 2000'), ('AUDJPY', 'AUD/JPY'), ('NZDJPY', 'NZD/JPY')):
    X = h1(p).reindex(W.index); out[nom] = {}
    for e, m in (('viento a favor', W.lado > 0), ('sin viento', W.lado < 0), ('cualquier semana', W.lado != 9)):
        r = W[p][m]; out[nom][e] = dict(semanas=int(m.sum()), al_alza=int((r > 0).sum()), media_pct=round(float(r.mean()), 2), mediana_pct=round(float(r.median()), 2), mov_tipico_pct=round(float(r.abs().median()), 2), cae_2pct_o_mas=int((r <= (-2 if p in ('NAS100', 'US2000') else -1)).sum()), peor_momento_mediano_pct=round(float(X.peor[m].median()), 2), mejor_momento_mediano_pct=round(float(X.mejor[m].median()), 2))
    print(nom); [print('   ', k, v) for k, v in out[nom].items()]
for p, sg, nom in (('USDX', 1, 'Dólar (índice)'), ('EURUSD', -1, 'EUR/USD')):
    out[nom] = {}
    for e, m in (('2 años sube', W.t20 > 0), ('2 años baja', W.t20 < 0), ('entre medias', W.t20 == 0)):
        r = W[p][m]; out[nom][e] = dict(semanas=int(m.sum()), al_alza=int((r > 0).sum()), media_pct=round(float(r.mean()), 2), mov_tipico_pct=round(float(r.abs().median()), 2))
    print(nom); [print('   ', k, v) for k, v in out[nom].items()]
# control de régimen: dentro de cada año, a favor − sin viento en los cuatro juntos
x = W[['NAS100', 'US2000', 'AUDJPY', 'NZDJPY']].mean(axis=1); print('por año, a favor / sin viento (cuatro juntos):', {a: f'{x[(an == a) & (W.lado > 0)].mean():+.2f} ({int(((an == a) & (W.lado > 0)).sum())}) / {x[(an == a) & (W.lado < 0)].mean():+.2f} ({int(((an == a) & (W.lado < 0)).sum())})' for a in sorted(set(an))})
json.dump(out, open('tamano.json', 'w'), ensure_ascii=False, indent=1)
