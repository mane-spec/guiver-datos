"""Ronda 6 (PREREGISTRO_ronda6.md). Uso: python3 -I ronda6.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; rng = np.random.default_rng(20261219)
def fred(p):
    s = pd.read_csv(B + p); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('f')['v'].sort_index()
lab = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
lab = lab[(lab.index >= '2012-01-01') & (lab.index <= '2026-12-11')]; n = lab['nota']
def dif_boot(y, m, g, cola):
    """diferencia de medias (m frente a no m), bootstrap por grupos; p según la cola (-1: m menor; +1: m mayor; 0: dos colas)."""
    ug = np.unique(g); ix = [np.where(g == u)[0] for u in ug]; out = []
    for _ in range(2000):
        i = np.concatenate([ix[j] for j in rng.integers(0, len(ug), len(ug))])
        if m[i].sum() == 0 or (~m[i]).sum() == 0: continue
        out.append(y[i][m[i]].mean() - y[i][~m[i]].mean())
    out = np.array(out)
    if cola == -1: p = (out >= 0).mean()
    elif cola == 1: p = (out <= 0).mean()
    else: p = 2 * min((out >= 0).mean(), (out <= 0).mean())
    return round(float(p), 4)
def tabla(y, m, g, cola):
    return {'n_señal': int(m.sum()), 'on_señal': round(float(y[m].mean()), 3) if m.sum() else None, 'n_resto': int((~m).sum()), 'on_resto': round(float(y[~m].mean()), 3), 'p': dif_boot(y, m, g, cola)}
res = {}
b4 = lambda idx: (np.arange(len(idx)) // 20)

# ---- T. Tesoro
s = pd.read_csv(AQ + 'datos/subastas.csv', parse_dates=['issue_date', 'maturity_date']); s = s[s['security_type'].isin(['Note', 'Bond'])]
s['offering_amt'] = pd.to_numeric(s['offering_amt'], errors='coerce'); s['total_accepted'] = pd.to_numeric(s['total_accepted'], errors='coerce')
s['imp'] = s['offering_amt'].fillna(s['total_accepted']) / 1e9
emi = s.groupby('issue_date')['imp'].sum(); ven = s.groupby('maturity_date')['imp'].sum()
dias = pd.date_range('2008-01-01', '2026-10-30', freq='D'); neto_d = emi.reindex(dias).fillna(0) - ven.reindex(dias).fillna(0)
neto_w = neto_d.groupby(neto_d.index.to_period('W-FRI')).sum()          # los vencimientos en fin de semana se pagan el lunes: quedan en la semana siguiente si caen en sáb/dom
rrp = fred('2026-12-18-base-historica/datos/RRPONTSYD.csv')
ns = n.groupby(n.index.to_period('W-FRI')).sum(); ns = ns[ns != 0]
W = pd.DataFrame({'mov': ns}); W['neto'] = neto_w.reindex(W.index)
q80 = neto_w.rolling(156).quantile(0.8).shift(1); W['q5'] = (W['neto'] > q80.reindex(W.index))
W['rrp'] = [rrp[rrp.index < p.start_time].iloc[-1] if (rrp.index < p.start_time).any() else 0.0 for p in W.index]
W = W.dropna(subset=['neto']); W = W[q80.reindex(W.index).notna().values]; y = (W['mov'] > 0).values.astype(float); g = np.arange(len(W)) // 4
res['T_tesoro'] = {'semanas': int(len(W)), 'hasta': str(W.index.max()),
                   'principal_quintil_y_rrp_bajo': tabla(y, (W['q5'] & (W['rrp'] < 100)).values, g, -1),
                   'secundario_quintil': tabla(y, W['q5'].values, g, -1)}
D = pd.DataFrame({'nota': n}); D['neto'] = neto_d.reindex(D.index).fillna(0); D = D[(D.index <= '2026-10-30') & (D['nota'] != 0)]
res['T_tesoro']['secundario_dia_liquidacion_50mm'] = tabla((D['nota'] > 0).values.astype(float), (D['neto'] >= 50).values, b4(D.index), -1)

# ---- B. BoJ
boj = set(pd.to_datetime(pd.read_csv(AQ + 'boj_decisiones.csv')['fecha']))
L = lab.copy(); L['boj'] = L.index.isin(boj); L['boj_d1'] = L['boj'].shift(1).fillna(False)
res['B_boj'] = {'dias_boj_en_muestra': int(L['boj'].sum())}
for nom, col, m in (('principal_forex_dia', 'forex', 'boj'), ('secundario_cesta_dia', 'nota', 'boj'), ('secundario_forex_d1', 'forex', 'boj_d1'), ('secundario_cesta_d1', 'nota', 'boj_d1')):
    Z = L[L[col] != 0]; res['B_boj'][nom] = tabla((Z[col] > 0).values.astype(float), Z[m].values.astype(bool), b4(Z.index), 0)
Z = L[L['boj']]; res['B_boj']['media_forex_dia_boj'] = round(float(Z['forex'].mean()), 3); res['B_boj']['media_forex_resto'] = round(float(L.loc[~L['boj'], 'forex'].mean()), 3)

# ---- G. gamma
gx = pd.read_csv(AQ + 'datos/squeezemetrics_dix.csv', parse_dates=['date']).set_index('date').sort_index()
G = lab.join(gx[['gex', 'dix']], how='left'); G['gex'] = G['gex'].ffill(limit=1)
sd20 = G['nq_pct'].rolling(20).std().shift(1); G['grande'] = G['nq_pct'].abs() > sd20
G['fut2'] = n.shift(-1) + n.shift(-2); G['fut2_rv'] = G['rv'].shift(-1) + G['rv'].shift(-2)
res['G1_gamma_reversion'] = {'dias_gex_negativo': int((G['gex'] < 0).sum()), 'dias_total': int(G['gex'].notna().sum())}
for nom, col in (('principal_cesta', 'fut2'), ('secundario_bolsa', 'fut2_rv')):
    Z = G[G['grande'] & G['gex'].notna() & G[col].notna() & (G[col] != 0) & (G['nq_pct'] != 0)]
    rev = (np.sign(Z[col]) != np.sign(Z['nq_pct'])).values.astype(float); neg = (Z['gex'] < 0).values
    e = tabla(rev, neg, b4(Z.index), 1); e = {'n_gex_neg': e['n_señal'], 'revierte_gex_neg': e['on_señal'], 'n_control': e['n_resto'], 'revierte_control': e['on_resto'], 'p': e['p']}
    for lado, k in (('tras_caida', Z['nq_pct'] < 0), ('tras_subida', Z['nq_pct'] > 0)):
        zz = Z[k.values & neg]; e[f'on_{lado}_gex_neg'] = [round(float((zz[col] > 0).mean()), 3), int(len(zz))] if len(zz) else None
    res['G1_gamma_reversion'][nom] = e
# G2
G['dgex'] = G['gex'].diff(); G['zd'] = (G['dgex'] - G['dgex'].rolling(60).mean().shift(1)) / G['dgex'].rolling(60).std().shift(1)
G['zd_prev'] = G['zd'].shift(1); G['anio'] = G.index.year; G['bl'] = b4(G.index)
Z = G.dropna(subset=['zd_prev']); Z = Z[Z['nota'] != 0].copy(); Z['zc'] = Z['zd_prev'].clip(-3, 3); Z['y'] = (Z['nota'] > 0).astype(int); pred = []
for Y in range(2014, 2027):
    tr = Z[Z['anio'] < Y]; te = Z[Z['anio'] == Y]
    if len(te) == 0: continue
    m = LogisticRegression(C=1e4).fit(tr[['zc']], tr['y']); c = tr['y'].mean(); b = m.coef_[0][0]
    pred.append(pd.DataFrame({'p': m.predict_proba(te[['zc']])[:, 1] if b > 0 else np.full(len(te), c), 'c': c, 'y': te['y'], 'bl': te['bl'], 'anio': Y, 'x': te['zd_prev']}, index=te.index))
P = pd.concat(pred); gan = ((P['c'] - P['y']) ** 2 - (P['p'] - P['y']) ** 2).values; bl = P['bl'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
gs = np.array([gan[i].sum() for i in ix]); nn = np.array([len(i) for i in ix]); kk = rng.integers(0, len(ub), (2000, len(ub))); bb = gs[kk].sum(1) / nn[kk].sum(1); a = P['anio'].values
res['G2_cambio_gamma'] = {'n': int(len(P)), 'prueba_desde': 2014, 'mejora_brier': round(float(gan.mean()), 5), 'p': round(float((bb <= 0).mean()), 4), 'mejora_hasta_2019': round(float(gan[a <= 2019].mean()), 5), 'mejora_2020_26': round(float(gan[a >= 2020].mean()), 5),
                          'on_si_sube_1s': [round(float(P['y'][P['x'] > 1].mean()), 3), int((P['x'] > 1).sum())], 'on_si_baja_1s': [round(float(P['y'][P['x'] < -1].mean()), 3), int((P['x'] < -1).sum())], 'on_resto': round(float(P['y'][P['x'].abs() <= 1].mean()), 3)}
print(json.dumps(res, ensure_ascii=False, indent=1)); json.dump(res, open(SAL, 'w'), ensure_ascii=False, indent=1)
