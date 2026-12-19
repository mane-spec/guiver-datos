"""P5 de la tanda final: réplica del 2Y bajando en 1986–2011 con una cesta de sustitución (Nasdaq + AUDJPY).
Uso: python3 -I replica_2y.py <carpeta_datos_estudio> <salida.json>"""
import sys, os, json
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
D = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; AQUI = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261219)
def fred(p):
    s = pd.read_csv(p); s.columns = ['fecha', 'v']; s['fecha'] = pd.to_datetime(s['fecha']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('fecha')['v'].sort_index()
L = {k: fred(f'{AQUI}/datos/{k}.csv') for k in ('DGS2', 'NASDAQCOM', 'DEXJPUS', 'DEXUSAL')}
A = pd.concat(L, axis=1).dropna()
r_nq = np.log(A.NASDAQCOM).diff(); r_aj = np.log(A.DEXUSAL * A.DEXJPUS).diff()
z = lambda r: r / r.rolling(60).std().shift(1)
proxy = ((z(r_nq) + z(r_aj)) / 2).dropna()
# comprobación con la v2.1
lab = pd.read_csv(D + '2026-12-18-etiqueta-v2__dias_v21.csv', parse_dates=['fecha']).set_index('fecha')['nota']
sw = lambda s: s.groupby(s.index.to_period('W-FRI')).sum()
c = pd.concat([sw(proxy), sw(lab)], axis=1, keys=['p', 'v']).dropna(); c = c[(c.index.start_time >= '2007-01-01') & (c['v'] != 0)]
res = {'acuerdo_signo_semanal_proxy_v21_2007_2026': round(float((np.sign(c.p) == np.sign(c.v)).mean()), 3), 'semanas_comprobacion': int(len(c))}
ps = sw(proxy); viernes = pd.Series(proxy.index, index=proxy.index).groupby(proxy.index.to_period('W-FRI')).max()
g2 = A.DGS2; nqv = A.NASDAQCOM
filas = []
for s, t in viernes.items():
    h = g2[g2.index <= t]; q = nqv[nqv.index <= t]
    if len(h) < 65: continue
    filas.append({'semana': s, 'fecha': t, 'd2y': h.iloc[-1] - h.iloc[-64], 'nq_3m': np.log(q.iloc[-1] / q.iloc[-64])})
W = pd.DataFrame(filas).set_index('semana'); W['anio'] = W['fecha'].dt.year
W = W[(W['fecha'] >= '1986-01-01') & (W['fecha'] <= '2011-12-31')]
W['bloque'] = (np.arange(len(W)) // 4).astype(str)
for H in (2, 3):
    fut = ps[::-1].rolling(H).sum()[::-1].shift(-1)
    Z = W.copy(); Z['mov'] = fut.reindex(Z.index); Z = Z.dropna(subset=['mov']); Z = Z[Z['mov'] != 0]; Z['y'] = (Z['mov'] > 0).astype(int)
    baja = Z['d2y'] < -0.25
    bl = Z['bloque'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
    yb, ya = Z['y'].values, baja.values
    def dif(k):
        i = np.concatenate([ix[j] for j in k]); return yb[i][ya[i]].mean() - yb[i][~ya[i]].mean()
    bb = np.array([dif(rng.integers(0, len(ub), len(ub))) for _ in range(2000)])
    e = {'n_semanas': int(len(Z)), 'semanas_2y_baja_25pb': int(baja.sum()), 'pct_on_2y_baja': round(float(Z['y'][baja].mean()), 3),
         'pct_on_resto': round(float(Z['y'][~baja].mean()), 3), 'diferencia': round(float(Z['y'][baja].mean() - Z['y'][~baja].mean()), 3),
         'p_unilateral': round(float((bb <= 0).mean()), 4), 'alfa': 0.0125 / 2}
    # por causa: con la bolsa cayendo o subiendo en esos 3 meses
    for nombre, m in (('baja_con_bolsa_cayendo', baja & (Z['nq_3m'] < 0)), ('baja_con_bolsa_subiendo', baja & (Z['nq_3m'] >= 0))):
        e[nombre] = {'n': int(m.sum()), 'pct_on': round(float(Z['y'][m].mean()), 3) if m.any() else None}
    for dec, m in (('1986_1998', Z['anio'] <= 1998), ('1999_2011', Z['anio'] > 1998)):
        b2 = baja & m; e[f'pct_on_baja_{dec}'] = round(float(Z['y'][b2].mean()), 3); e[f'pct_on_resto_{dec}'] = round(float(Z['y'][m & ~baja].mean()), 3)
    # logística hacia delante (Brier y regla de tamaño)
    pred = []
    for Y in range(1990, 2012):
        tr = Z[Z['anio'] < Y]; te = Z[Z['anio'] == Y]
        mu, sd = tr['d2y'].mean(), tr['d2y'].std()
        m_ = LogisticRegression(C=1e4).fit(((tr[['d2y']] - mu) / sd), tr['y'])
        pred.append(pd.DataFrame({'p': m_.predict_proba((te[['d2y']] - mu) / sd)[:, 1], 'const': tr['y'].mean(), 'y': te['y'], 'mov': te['mov'], 'anio': Y}, index=te.index))
    P = pd.concat(pred); ref = np.minimum(((P['const'] - P['y']) ** 2).mean(), ((0.5 - P['y']) ** 2).mean())
    refv = (P['const'] - P['y']) ** 2 if ((P['const'] - P['y']) ** 2).mean() <= ((0.5 - P['y']) ** 2).mean() else (0.5 - P['y']) ** 2
    gan = refv - (P['p'] - P['y']) ** 2; pos = np.clip((P['p'] - P['const']) / 0.1, -1, 1); ret = pos * P['mov']
    m1 = P['anio'] <= 2000
    e['logistica'] = {'mejora_brier': round(float(gan.mean()), 5), 'mejora_1990_2000': round(float(gan[m1].mean()), 5), 'mejora_2001_2011': round(float(gan[~m1].mean()), 5),
                      'esperanza_tamaño_1990_2000': round(float(ret[m1].mean()), 4), 'esperanza_tamaño_2001_2011': round(float(ret[~m1].mean()), 4)}
    e['aprueba'] = bool(e['p_unilateral'] < e['alfa'] and e['diferencia'] > 0 and min(e['logistica']['mejora_1990_2000'], e['logistica']['mejora_2001_2011'],
                        e['logistica']['esperanza_tamaño_1990_2000'], e['logistica']['esperanza_tamaño_2001_2011']) > 0)
    res[f'P5_H{H}'] = e
print(json.dumps(res, indent=1, ensure_ascii=False)); json.dump(res, open(SAL, 'w'), indent=1, ensure_ascii=False)
