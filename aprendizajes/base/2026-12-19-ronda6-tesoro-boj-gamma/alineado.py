"""Medida diaria alineada (PREREGISTRO_alineado.md). Uso: python3 -I alineado.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; rng = np.random.default_rng(20261219)
lab = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index(); lab = lab[lab.index <= '2026-12-11']
gx = pd.read_csv(AQ + 'datos/squeezemetrics_dix.csv', parse_dates=['date']).set_index('date').sort_index()['gex']
vix = pd.read_csv(B + '2026-12-18-caso-a-caso/datos/VIXCLS.csv'); vix.columns = ['f', 'v']; vix['f'] = pd.to_datetime(vix['f']); vix = pd.to_numeric(vix.set_index('f')['v'], errors='coerce').dropna()
btc = pd.read_csv(B + '2026-12-19-ronda2-lado/datos/btc_diario.csv', parse_dates=['fecha']).set_index('fecha')['cierre']
T = lab[['nota', 'forex', 'rv', 'nq_pct']].copy()   # fila t = día de la señal
z60 = lambda s: (s - s.rolling(60).mean().shift(1)) / s.rolling(60).std().shift(1)
T['gamma'] = z60(gx.reindex(T.index).diff())
T['nasdaq'] = T['nq_pct'] / T['nq_pct'].rolling(20).std().shift(1)
T['vix'] = -z60(np.log(vix).reindex(T.index).diff())            # signo: baja el VIX → on
T['bitcoin'] = z60(np.log(btc).diff().reindex(T.index))
T['nota_t'] = z60(T['nota']) if False else T['nota'] / T['nota'].rolling(60).std().shift(1)
T['a_contaminada'] = T['nota'].shift(-1); T['b_bolsa'] = T['rv'].shift(-1); T['d_forex_t2'] = T['forex'].shift(-2)
T['c_alineada'] = 0.5 * T['rv'].shift(-1) + 0.5 * T['forex'].shift(-2)
T = T[T.index >= '2012-01-01']; T['anio'] = T.index.year; T['bl'] = np.arange(len(T)) // 20
OBJ = ('a_contaminada', 'b_bolsa', 'c_alineada', 'd_forex_t2')
def extremos(Z, s, o):
    Z = Z.dropna(subset=[s, o]); Z = Z[Z[o] != 0]; y = (Z[o] > 0).values.astype(float); x = Z[s].values; bl = Z['bl'].values
    ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]; out = []
    for _ in range(2000):
        i = np.concatenate([ix[j] for j in rng.integers(0, len(ub), len(ub))]); out.append(y[i][x[i] > 1].mean() - y[i][x[i] < -1].mean())
    return {'on_sube': round(float(y[x > 1].mean()), 3), 'n_sube': int((x > 1).sum()), 'on_baja': round(float(y[x < -1].mean()), 3), 'n_baja': int((x < -1).sum()),
            'on_resto': round(float(y[np.abs(x) <= 1].mean()), 3), 'p_dif': round(float((np.array(out) <= 0).mean()), 4)}
res = {s: {o: extremos(T, s, o) for o in OBJ} for s in ('gamma', 'nasdaq', 'vix', 'bitcoin', 'nota_t')}
# prueba que decide: gamma sobre la alineada, hacia delante
def adelante(s, o):
    Z = T.dropna(subset=[s, o]); Z = Z[Z[o] != 0].copy(); Z['y'] = (Z[o] > 0).astype(int); Z['x'] = Z[s].clip(-3, 3); pred = []
    for Y in range(2014, 2027):
        tr = Z[Z['anio'] < Y]; te = Z[Z['anio'] == Y]
        if len(te) == 0: continue
        m = LogisticRegression(C=1e4).fit(tr[['x']], tr['y']); c = tr['y'].mean(); b = m.coef_[0][0]
        pred.append(pd.DataFrame({'p': m.predict_proba(te[['x']])[:, 1] if b > 0 else np.full(len(te), c), 'c': c, 'y': te['y'], 'bl': te['bl'], 'anio': Y}, index=te.index))
    P = pd.concat(pred); gan = ((P['c'] - P['y']) ** 2 - (P['p'] - P['y']) ** 2).values; bl = P['bl'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
    gs = np.array([gan[i].sum() for i in ix]); nn = np.array([len(i) for i in ix]); kk = rng.integers(0, len(ub), (2000, len(ub))); bb = gs[kk].sum(1) / nn[kk].sum(1); a = P['anio'].values
    e = {'n': int(len(P)), 'mejora_brier': round(float(gan.mean()), 5), 'p': round(float((bb <= 0).mean()), 4), 'hasta_2019': round(float(gan[a <= 2019].mean()), 5), 'desde_2020': round(float(gan[a >= 2020].mean()), 5)}
    e['aprueba'] = bool(e['p'] < 0.0125 and e['hasta_2019'] > 0 and e['desde_2020'] > 0); return e
res['decide_gamma'] = {o: adelante('gamma', o) for o in OBJ}
for s, d in res.items():
    for o, e in d.items(): print(s, o, e)
json.dump(res, open(SAL, 'w'), ensure_ascii=False, indent=1)
