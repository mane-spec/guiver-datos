"""Partes B y C del PREREGISTRO_ronda_transmision.md. Uso: python3 -I ronda_bc.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; _s = sys.argv[2]
exec(open(AQ + 'transmision_opciones.py').read().split('def prueba')[0])   # T (jul-2021 a dic-2026), ts, vix, lab, tasa, D
rng = np.random.default_rng(20261223); res = {}
def pb(Z, f, n=3000):
    bl = Z['bl'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]; out = []
    for _ in range(n):
        v = f(Z.iloc[np.concatenate([ix[j] for j in rng.integers(0, len(ub), len(ub))])])
        if v == v: out.append(v)
    return round(float((np.array(out) <= 0).mean()), 4)
def tabla(Z, s, y='y3', ctrl=True):
    t = Z['ten']; a = Z[s] == 1; b = Z[s] == 0; m = lambda k: round(float(Z[y][k].mean()), 3) if k.sum() else None
    e = {'n_tenso_si': int((t & a).sum()), 'n_tenso_no': int((t & b).sum()), 'tenso_si': m(t & a), 'tenso_no': m(t & b)}
    d = lambda W: W[y][W['ten'] & (W[s] == 1)].mean() - W[y][W['ten'] & (W[s] == 0)].mean()
    e['dif'] = round(float(d(Z)), 3); e['p_dif'] = pb(Z, d)
    if ctrl:
        c = Z['calma']; e['calma_si'] = m(c & a); e['calma_no'] = m(c & b)
        dd = lambda W: d(W) - (W[y][W['calma'] & (W[s] == 1)].mean() - W[y][W['calma'] & (W[s] == 0)].mean())
        e['dif_de_dif'] = round(float(dd(Z)), 3); e['p_dif_de_dif'] = pb(Z, dd)
    return e
# ---------- B: réplica abr-2018 a jul-2021
ioer = pd.read_csv(AQ + 'datos/fred_IOER.csv', parse_dates=['fecha']).set_index('fecha')['valor']
G = pd.DataFrame({'sofr': tasa['SOFR']}).dropna(); G = G[(G.index >= '2018-04-03') & (G.index <= '2021-07-28')]; G['io'] = ioer.reindex(G.index, method='ffill')
G['sp'] = ((G['sofr'] - G['io']) * 100).round(); G['ten'] = (G['sp'] >= 5) | (G['sp'].diff() >= 2); G['calma'] = ~G['ten']
G = G.join(lab[['rv']], how='inner'); G['bl'] = np.arange(len(G)) // 20; G['rv3'] = G['rv'] + G['rv'].shift(-1) + G['rv'].shift(-2); G['y3'] = (G['rv3'] < 0).astype(float)
G['y12'] = ((G['rv'].shift(-1) + G['rv'].shift(-2)) < 0).astype(float); G['tr'] = (1 - S['ts']).shift(1).reindex(G.index); G = G.dropna(subset=['rv3', 'tr']); G = G.iloc[:-2]
res['B_replica'] = {'dias': len(G), 'tensos': int(G['ten'].sum()), 'por_anio': {int(a): int(g.sum()) for a, g in G['ten'].groupby(G.index.year)}, 'todo': tabla(G, 'tr'),
                    'sin_mar_abr_2020': tabla(G[~((G.index >= '2020-03-01') & (G.index <= '2020-04-30'))], 'tr'), 'solo_D1_D2': tabla(G, 'tr', 'y12')}
b = res['B_replica']['todo']; res['B_replica']['se_replica'] = bool(b['dif'] > 0 and b['p_dif'] < 0.05 and b['dif_de_dif'] > 0)
# ---------- C: variables nuevas, jul-2021 a dic-2026
T['ten'] = T['R2'].astype(bool); T['y3'] = (T['rv3'] < 0).astype(float)
s = pd.read_csv(B + '2026-12-19-ronda6-tesoro-boj-gamma/datos/subastas.csv', parse_dates=['issue_date', 'maturity_date'])
s['imp'] = pd.to_numeric(s['offering_amt'], errors='coerce').fillna(pd.to_numeric(s['total_accepted'], errors='coerce')) / 1e9; cup = s[s['security_type'] != 'Bill']
netc = cup.groupby('issue_date')['imp'].sum().reindex(T.index).fillna(0) - cup.groupby('maturity_date')['imp'].sum().reindex(T.index).fillna(0)
pm = T.index.to_period('M'); T['mec'] = (np.r_[pm[:-1] != pm[1:], False] | np.r_[False, pm[1:] != pm[:-1]] | (netc.values >= 20)).astype(float); T['nocal'] = 1 - T['mec']
med = lambda x: (x > x.rolling(250).median().shift(1)).astype(float).where(x.rolling(250).median().shift(1).notna())
r = pd.read_csv(AQ + 'datos/ofr_repo.csv', parse_dates=['fecha']).pivot_table(index='fecha', columns='serie', values='valor'); gt = (r['REPO-GCF_AR_OO-P'] - r['REPO-TRI_AR_OO-P']).dropna()
T['gcf'] = med(gt).shift(2).reindex(T.index, method='ffill') if False else med(gt).reindex(T.index).shift(2)
fsi = pd.read_csv(AQ + 'datos/ofr_fsi.csv', parse_dates=['Date']).set_index('Date')['Funding'].dropna(); T['fsi'] = med(fsi).reindex(T.index).shift(1)
hy = pd.read_csv(AQ + 'datos/fred_BAMLH0A0HYM2.csv', parse_dates=['fecha']).set_index('fecha')['valor'].reindex(T.index); T['hy5'] = ((hy.shift(-4) - hy.shift(1)) > 0).astype(float).where((hy.shift(-4) - hy.shift(1)).notna())
C1 = T[T.index <= '2026-10-30']
res['C1_fuera_de_calendario'] = {'bolsa': tabla(C1, 'nocal', ctrl=False), 'hy_5_sesiones': tabla(C1.dropna(subset=['hy5']), 'nocal', 'hy5', ctrl=False)}
dt = (r['REPO-DVP_AR_OO-P'] - r['REPO-TRI_AR_OO-P']).dropna(); T['dvp'] = med(dt).reindex(T.index).shift(2)
res['C2_sustituto_dvp_menos_triparty_exploratorio'] = {'nota': 'GCF solo tiene 280 valores en el OFR; se usa DVP − triparty, no preregistrado', 'bolsa': tabla(T.dropna(subset=['dvp']), 'dvp'), 'hy_5_sesiones': tabla(T.dropna(subset=['dvp', 'hy5']), 'dvp', 'hy5')}
res['C2_gcf_menos_triparty'] = {'bolsa': tabla(T.dropna(subset=['gcf']), 'gcf'), 'hy_5_sesiones': tabla(T.dropna(subset=['gcf', 'hy5']), 'gcf', 'hy5')}
res['C3_ofr_fsi_funding'] = {'bolsa': tabla(T.dropna(subset=['fsi']), 'fsi'), 'hy_5_sesiones': tabla(T.dropna(subset=['fsi', 'hy5']), 'fsi', 'hy5')}
for k in ('C1_fuera_de_calendario', 'C2_gcf_menos_triparty', 'C3_ofr_fsi_funding'):
    e = res[k]['bolsa']; res[k]['aprueba'] = bool(e['dif'] > 0 and (e.get('p_dif_de_dif', e['p_dif']) < 0.025) and e['p_dif'] < 0.025)
# ---------- descriptivo: actuaciones de la Fed
ev = {'2025-10-29': 'anuncia fin del QT', '2025-12-01': 'fin del QT', '2025-12-10': 'compras de reservas y SRF sin límite', '2026-04-14': 'compras a 25.000 M', '2026-05-14': 'compras a 10.000 M', '2026-08-14': 'compras a 0', '2025-06-26': 'SRF de mañana', '2025-03-19': 'QT a 5.000 M', '2024-05-01': 'QT más lento'}
F2 = pd.DataFrame({'sp': ((tasa['SOFR'] - iorb.reindex(tasa.index, method='ffill')) * 100).round()}).join(lab[['rv']], how='inner'); des = {}
for d, q in ev.items():
    d = pd.Timestamp(d); i = F2.index.searchsorted(d)
    if i + 3 >= len(F2) or i < 3: continue
    des[str(d.date())] = {'que': q, 'sofr_iorb_3_antes': float(F2['sp'].iloc[i - 3:i].mean().round(1)), 'sofr_iorb_3_despues': float(F2['sp'].iloc[i + 1:i + 4].mean().round(1)), 'bolsa_D_a_D2': round(float(F2['rv'].iloc[i:i + 3].sum()), 2)}
res['fed_actua'] = des
json.dump(res, open(_s, 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
