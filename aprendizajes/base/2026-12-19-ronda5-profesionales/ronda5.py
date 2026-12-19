"""Ronda 5 (PREREGISTRO_ronda5.md): presión de rebalanceo 60/40. Uso: python3 -I ronda5.py <aprendizajes/base> <salida.json>"""
import sys, json
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; rng = np.random.default_rng(20261219)
def fred(p):
    s = pd.read_csv(B + p); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('f')['v'].sort_index()
CC = '2026-12-18-caso-a-caso/datos/'
nq = fred(CC + 'NASDAQCOM.csv'); y10 = fred(CC + 'DGS10.csv')
A = pd.concat({'nq': nq, 'y': y10}, axis=1).dropna()
re_ = A['nq'].pct_change(); rb = -8.5 * A['y'].diff() / 100 + A['y'].shift(1) / 100 / 252
R = pd.DataFrame({'e': re_, 'b': rb}).dropna()
# H1: señal de umbral
deltas = np.arange(0.001, 0.0251, 0.001); we = np.full(len(deltas), 0.6); sig = np.empty(len(R))
for i, (e, b) in enumerate(zip(R['e'].values, R['b'].values)):
    ne = we * (1 + e); nb = (1 - we) * (1 + b); we = ne / (ne + nb)
    sig[i] = (we - 0.6).mean()
    we = np.where(np.abs(we - 0.6) > deltas, 0.6, we)
S = pd.Series(sig, index=R.index); z = (S - S.expanding(500).mean().shift(1)) / S.expanding(500).std().shift(1)
# H2: ventaja de la bolsa sobre el bono en lo que va de mes (hasta el cierre del día)
mes = R.index.to_period('M'); mtd = ((1 + R['e']).groupby(mes).cumprod() - (1 + R['b']).groupby(mes).cumprod()) * 100
lab = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
lab = lab[lab.index <= '2026-12-11']; n = lab['nota']
D = pd.DataFrame({'nota': n, 'clase': lab['clase'], 'rv': lab['rv']})
D['z_prev'] = z.reindex(D.index, method='ffill').shift(1)          # señal al cierre de la víspera
D['mtd_prev'] = mtd.reindex(D.index, method='ffill').shift(1)
D['mes_prev'] = pd.Series(D.index.to_period('M'), index=D.index).shift(1)
D.loc[D['mes_prev'] != D.index.to_period('M'), 'mtd_prev'] = 0.0     # primer día del mes: sin ventaja acumulada
D['sw'] = n + n.shift(-1) + n.shift(-2); D['rv_sw'] = D['rv'] + D['rv'].shift(-1) + D['rv'].shift(-2)
D['peso'] = D['clase'].map({'on': 2, 'off': 2, 'lateral alcista': 1, 'lateral bajista': 1, 'plano': 0.5})
D['anio'] = D.index.year; D['b4'] = (np.arange(len(D)) // 20); D['bm'] = D.index.to_period('M').astype(str)
pm = D.index.to_period('M'); pos_fin = D.groupby(pm).cumcount(ascending=False)   # 0 = último día hábil del mes
D['fin4'] = pos_fin <= 3

def evaluar(Z, col, mov, signo, bloque, peso=None, alfa=0.025):
    Z = Z.dropna(subset=[col, mov]); Z = Z[Z[mov] != 0].copy(); Z['y'] = (Z[mov] > 0).astype(int); Z['w'] = 1.0 if peso is None else Z[peso]
    pred = []
    for Y in range(2012, 2027):
        tr = Z[Z['anio'] < Y]; te = Z[Z['anio'] == Y]
        if len(te) == 0 or len(tr) < 100: continue
        m = LogisticRegression(C=1e4).fit(tr[[col]], tr['y'], sample_weight=tr['w']); const = float(np.average(tr['y'], weights=tr['w'])); b = m.coef_[0][0]
        p = m.predict_proba(te[[col]])[:, 1] if b * signo > 0 else np.full(len(te), const)
        pred.append(pd.DataFrame({'p': p, 'const': const, 'y': te['y'], 'w': te['w'], 'bl': te[bloque], 'anio': Y, 'x': te[col]}, index=te.index))
    P = pd.concat(pred); w = P['w'].values; gan = ((P['const'] - P['y']) ** 2 - (P['p'] - P['y']) ** 2).values * w
    bl = P['bl'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
    gs = np.array([gan[i].sum() for i in ix]); ws = np.array([w[i].sum() for i in ix]); kk = rng.integers(0, len(ub), (2000, len(ub))); bb = gs[kk].sum(1) / ws[kk].sum(1)
    a = P['anio'].values; f = lambda k: round(float(gan[k].sum() / w[k].sum()), 5)
    q = pd.cut(P['x'], [-np.inf, -1, 1, np.inf], labels=['baja', 'media', 'alta']) if col == 'z_prev' else pd.cut(P['x'], [-np.inf, -3, 3, np.inf], labels=['baja', 'media', 'alta'])
    e = {'n': int(len(P)), 'brier_constante': round(float(np.average((P['const'] - P['y']) ** 2, weights=w)), 5), 'mejora_brier': f(np.ones(len(P), bool)), 'p': round(float((bb <= 0).mean()), 4),
         'mejora_2012_19': f(a <= 2019), 'mejora_2020_26': f(a >= 2020), 'mejora_2018_26': f(a >= 2018),
         'on_por_tramo': {k: [round(float(np.average(P['y'][q == k], weights=w[(q == k).values])), 3), int((q == k).sum())] for k in ('baja', 'media', 'alta') if (q == k).sum()}}
    e['aprueba'] = bool(e['p'] < alfa and e['mejora_2012_19'] > 0 and e['mejora_2020_26'] > 0); return e
res = {'H1_umbral': {'principal_cesta_t1_t3': evaluar(D, 'z_prev', 'sw', -1, 'b4'), 'secundario_cesta_t1': evaluar(D, 'z_prev', 'nota', -1, 'b4', 'peso'),
                     'secundario_bolsa_t1_t3': evaluar(D, 'z_prev', 'rv_sw', -1, 'b4'), 'secundario_bolsa_t1': evaluar(D, 'z_prev', 'rv', -1, 'b4')},
       'H2_fin_de_mes': {'principal_cesta_dia': evaluar(D[D['fin4']], 'mtd_prev', 'nota', -1, 'bm'), 'secundario_bolsa_dia': evaluar(D[D['fin4']], 'mtd_prev', 'rv', -1, 'bm'),
                         'control_resto_de_dias_cesta': evaluar(D[~D['fin4']], 'mtd_prev', 'nota', -1, 'bm')}}
print(json.dumps(res, ensure_ascii=False, indent=1)); json.dump(res, open(SAL, 'w'), ensure_ascii=False, indent=1)
