"""Filtro con las capas que faltaban (PREREGISTRO_capas_que_faltaban.md) sobre filtro.py. Uso: python3 -I filtro2.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; FT = B + '2026-12-19-funding-tension/'; _s = sys.argv[2]
exec(open(FT + 'funding.py').read().split('# comprobación con el zip')[0].replace("AQ = os.path.dirname(os.path.abspath(__file__)) + '/'", "AQ = FT").replace("SAL = sys.argv[2]; ", ""))
rng = np.random.default_rng(20261225); idx = D.index
s = pd.read_csv(B + '2026-12-19-ronda6-tesoro-boj-gamma/datos/subastas.csv', parse_dates=['issue_date', 'maturity_date', 'auction_date'])
s['imp'] = pd.to_numeric(s['offering_amt'], errors='coerce').fillna(pd.to_numeric(s['total_accepted'], errors='coerce')) / 1e9
def neto(z): return z.groupby('issue_date')['imp'].sum().reindex(idx).fillna(0) - z.groupby('maturity_date')['imp'].sum().reindex(idx).fillna(0)
cup = s[s['security_type'] != 'Bill']; let = s[s['security_type'] == 'Bill']
V = pd.DataFrame(index=idx); capa = {}
def add(n, c, x): V[n] = x; capa[n] = c
pm = idx.to_period('M'); ult_m = np.r_[pm[:-1] != pm[1:], False]; pri_m = np.r_[False, pm[1:] != pm[:-1]]
netc = neto(cup); mec = (ult_m | pri_m | (netc.values >= 20)).astype(float)
# día D (conocido antes)
add('cupones_netos', 'Cash/settlements', netc.clip(-100, 150)); add('letras_netas', 'Cash/settlements', neto(let).clip(-150, 150))
add('fin_inicio_mes', 'Cash/settlements', (ult_m | pri_m).astype(float)); add('fin_trimestre', 'Cash/settlements', (ult_m & idx.month.isin([3, 6, 9, 12])).astype(float))
imp_d = pd.Series(0.0, index=idx)
for a in range(2021, 2027):
    for m in (3, 4, 6, 9, 12):
        j = idx.searchsorted(pd.Timestamp(a, m, 15))
        if j < len(idx) and idx[j].month == m: imp_d.iloc[j] = 1.0
add('fecha_impuestos', 'Cash/settlements', imp_d)
sub5 = cup.groupby('auction_date')['imp'].sum().reindex(idx).fillna(0).rolling(5).sum().shift(1); add('cupones_subastados_5d', 'Auctions/duration', sub5)
# tipos (D−2)
ef = ((tasa['EFFR'].reindex(idx) - D['iorb']) * 100)
for n, x in (('sofr_iorb', D['sp']), ('tgcr_iorb', D['tg']), ('cola_sofr_p99', D['p99s']), ('effr_iorb', ef)): add(n, 'Funding', x.shift(2))
# operaciones y mercados (D−1)
add('uso_srf', 'Funding', np.log1p(D['srf'].rolling(5).sum()).shift(1)); add('saldo_rrp', 'Funding', np.log1p(D['rrp']).shift(1))
add('tga_cambio_5d', 'Cash/settlements', (D['tga'] - D['tga'].shift(5)).shift(1))
r = pd.read_csv(FT + 'datos/ofr_repo.csv', parse_dates=['fecha']).pivot_table(index='fecha', columns='serie', values='valor')
add('bilateral_menos_triparty', 'Funding', ((r['REPO-DVP_AR_OO-P'] - r['REPO-TRI_AR_OO-P']) * 100).reindex(idx).shift(2))
sp_ = r['FICC-SPONSORED_REPO_VOL'].dropna(); add('repo_patrocinado_cambio_20d', 'Funding', np.log(sp_).diff(20).reindex(idx, method='ffill').shift(2))
fsi = pd.read_csv(FT + 'datos/ofr_fsi.csv', parse_dates=['Date']).set_index('Date'); add('credito_ofr_cambio_5d', 'Crédito', fsi['Credit'].diff(5).reindex(idx, method='ffill').shift(1))
baa = fred('2026-12-18-caso-a-caso/datos/BAA10Y.csv'); add('baa_10a_cambio_5d', 'Crédito', baa.diff(5).reindex(idx, method='ffill').shift(1))
d2 = fred('2026-12-18-base-historica/datos/DGS2.csv').reindex(idx, method='ffill'); add('fedwatch_2a_menos_effr_cambio_5d', 'FedWatch (sustituto)', (d2 - tasa['EFFR'].reindex(idx).ffill()).diff(5).shift(1))
vx = pd.read_csv(FT + 'datos/cboe_VXTLT.csv'); vx['DATE'] = pd.to_datetime(vx['DATE']); vx = vx.set_index('DATE')['VXTLT'].astype(float); add('vxtlt_vol_bonos', 'MOVE (sustituto)', np.log(vx).reindex(idx, method='ffill').shift(1))
OP = B + '2026-12-18-datos-opciones-calendario/'; ser = lambda n: pd.read_csv(OP + n + '.csv', parse_dates=['fecha']).set_index('fecha')['valor'].astype(float)
add('vix_sobre_vix3m', 'Opciones de bolsa', (ser('vix') / ser('vix3m')).dropna().reindex(idx, method='ffill').shift(1))
# semanales
def sem(x, dias): return pd.Series([x[x.index <= d - pd.Timedelta(days=dias)].iloc[-1] if (x.index <= d - pd.Timedelta(days=dias)).any() else np.nan for d in idx], index=idx)
wr = pd.read_csv(FT + 'datos/fred_WRESBAL.csv', parse_dates=['fecha']).set_index('fecha')['valor']; add('reservas_cambio_4s', 'Reservas y dealers', sem(np.log(wr).diff(4), 2))
pdj = pd.DataFrame(json.load(open(FT + 'datos/nyfed_pd.json'))['pd']['timeseries']); pdj['asofdate'] = pd.to_datetime(pdj['asofdate']); pdj['value'] = pd.to_numeric(pdj['value'], errors='coerce')
pp = pdj.pivot_table(index='asofdate', columns='keyid', values='value')
add('dealers_posicion_neta', 'Reservas y dealers', sem(pp['PDPOSGS-B'] / 1000, 9)); add('dealers_repo_cambio_4s', 'Reservas y dealers', sem(np.log(pp['PDSORA-UTSETTOT']).diff(4), 9))
ft = pp['PDFTD-USTET']; add('fails_entrega_vs_26s', 'Fails', sem(np.log(ft / ft.rolling(26).mean()), 9))
# capas que faltaban (PREREGISTRO_capas_que_faltaban.md)
AQ2 = B + '2026-12-20-filtro-variables-liquidez/datos/'
def fr(n):
    p = AQ2 + 'fred_' + n + '.csv'
    if not os.path.exists(p): return None
    return pd.read_csv(p, parse_dates=['fecha']).set_index('fecha')['valor'].astype(float)
NUEVAS = []; SIN = []
def addn(n, c, x): add(n, c, x); NUEVAS.append(n)
g10 = fr('DGS10')
if g10 is not None: addn('vol_realizada_10a', 'MOVE (sustituto)', np.log(g10.diff().rolling(20).std()).reindex(idx, method='ffill').shift(1))
else: SIN.append('DGS10')
addn('ofr_volatilidad', 'MOVE (sustituto)', fsi['Volatility'].reindex(idx, method='ffill').shift(1))
addn('ofr_funding_nivel', 'XEURBI (sustituto)', fsi['Funding'].reindex(idx, method='ffill').shift(1))
addn('ofr_funding_cambio_5d', 'XEURBI (sustituto)', fsi['Funding'].diff(5).reindex(idx, method='ffill').shift(1))
w = fr('WLCFLPCL')
if w is not None: addn('ventanilla_descuento', 'Banca (sustituto)', sem(np.log1p(w), 2))
else: SIN.append('WLCFLPCL')
for n, s_ in (('depositos_bancos_cambio_4s', 'DPSACBW027SBOG'), ('prestamos_tomados_bancos_cambio_4s', 'H8B3094NCBA')):
    w = fr(s_)
    if w is not None: addn(n, 'Banca (sustituto)', sem(np.log(w).diff(4), 10))
    else: SIN.append(s_)
nb = fr('NASDAQBANK'); sp5 = fr('SP500')
if nb is not None and sp5 is not None:
    j = pd.concat([nb, sp5], axis=1).dropna(); addn('bancos_frente_sp500_20d', 'Banca (sustituto)', (np.log(j.iloc[:, 0]).diff(20) - np.log(j.iloc[:, 1]).diff(20)).reindex(idx, method='ffill').shift(1))
else: SIN.append('NASDAQBANK')
# objetivo y controles
X = V.copy(); X['mec'] = mec
for R in ('R1', 'R2'):
    y = D[R].astype(float); X[R] = y; X[R + '_ult'] = y.shift(2); X[R + '_20'] = y.rolling(20).mean().shift(2)
X = X[(X.index >= '2021-10-01') & (X.index <= '2026-10-30')]; X['bl'] = np.arange(len(X)) // 20
CAL = {'cupones_netos', 'letras_netas', 'fin_inicio_mes', 'fin_trimestre', 'fecha_impuestos'}
def coef(Z, cols, R):
    if len(Z) < 50 or Z[R].nunique() < 2 or Z[R].sum() < 8: return float('nan')
    M = Z[cols]; M = (M - M.mean()) / (M.std() + 1e-9); return LogisticRegression(C=1e4, max_iter=3000).fit(M, Z[R]).coef_[0][-1]
def analiza(v, R):
    ctrl = [R + '_ult', R + '_20'] + ([] if v in CAL else ['mec']); Z = X.dropna(subset=[v] + ctrl); cols = ctrl + [v]; b = coef(Z, cols, R)
    bl = Z['bl'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]; bs = []
    for _ in range(400):
        W = Z.iloc[np.concatenate([ix[j] for j in rng.integers(0, len(ub), len(ub))])]
        if W[R].nunique() < 2: continue
        bs.append(coef(W, cols, R))
    bs = np.array(bs); p = 2 * min((bs <= 0).mean(), (bs >= 0).mean()); p = float(min(1, max(p, 1 / len(bs))))
    b1 = coef(Z[Z.index.year <= 2024], cols, R); b2 = coef(Z[Z.index.year >= 2025], cols, R); g = []
    for a in (2024, 2025, 2026):
        tr = Z[Z.index.year < a]; te = Z[Z.index.year == a]
        if tr[R].nunique() < 2 or not len(te): continue
        def pr(c):
            mu = tr[c].mean(); sd = tr[c].std() + 1e-9; return LogisticRegression(C=1.0, max_iter=3000).fit((tr[c] - mu) / sd, tr[R]).predict_proba((te[c] - mu) / sd)[:, 1]
        g.append(((pr(ctrl) - te[R]) ** 2 - (pr(cols) - te[R]) ** 2).values)
    g = np.concatenate(g) if g else np.array([np.nan])
    return {'capa': capa[v], 'n': int(len(Z)), 'coef': round(float(b), 3), 'p': round(p, 4), 'coef_2021_24': round(float(b1), 3), 'coef_2025_26': round(float(b2), 3), 'estable': bool(np.sign(b1) == np.sign(b2) == np.sign(b)), 'mejora_fuera_de_muestra': round(float(np.nanmean(g)), 5)}
res = {'nuevas': NUEVAS, 'sin_medir': SIN, 'dias': int(len(X)), 'tensos_R2': int(X['R2'].sum()), 'tensos_R1': int(X['R1'].sum())}
for R in ('R2', 'R1'):
    T = {v: analiza(v, R) for v in V.columns}; ps = sorted((e['p'], v) for v, e in T.items()); m = len(ps); corte = 0
    for k, (p, v) in enumerate(ps, 1):
        if p <= 0.10 * k / m: corte = k
    sig = {v for _, v in ps[:corte]}
    for v, e in T.items():
        e['aporte_propio'] = v in sig; e['fuera_de_muestra'] = bool(e['mejora_fuera_de_muestra'] > 0); n = int(e['aporte_propio']) + int(e['estable']) + int(e['fuera_de_muestra'])
        e['veredicto'] = 'se queda' if n == 3 else 'dudosa' if n == 2 else 'fuera'
    res[R] = T
json.dump(res, open(_s, 'w'), indent=1, ensure_ascii=False)
for R in ('R2', 'R1'):
    print('==', R, res['dias'], res['tensos_' + R])
    for v, e in sorted(res[R].items(), key=lambda x: x[1]['p']): print(f"{v:34s} {e['capa'][:18]:18s} n{e['n']:5d} b{e['coef']:+.2f} p{e['p']:.3f} {e['coef_2021_24']:+.2f}/{e['coef_2025_26']:+.2f} oos{e['mejora_fuera_de_muestra']:+.5f} {int(e['aporte_propio'])}{int(e['estable'])}{int(e['fuera_de_muestra'])} {e['veredicto']}")

# descriptivo: cuánto mejoran las probabilidades (Brier fuera de muestra 2024–26)
def brier(cols, R):
    Z = X.dropna(subset=cols); e = []
    for a in (2024, 2025, 2026):
        tr = Z[Z.index.year < a]; te = Z[Z.index.year == a]
        if tr[R].nunique() < 2 or not len(te): continue
        mu = tr[cols].mean(); sd = tr[cols].std() + 1e-9; p = LogisticRegression(C=1.0, max_iter=3000).fit((tr[cols] - mu) / sd, tr[R]).predict_proba((te[cols] - mu) / sd)[:, 1]
        e.append(pd.Series((p - te[R]) ** 2, index=te.index))
    return pd.concat(e)
for R in ('R2', 'R1'):
    per = [R + '_ult', R + '_20']; q = [v for v, e in res[R].items() if e['veredicto'] == 'se queda'] if R == 'R2' else [v for v, e in res['R2'].items() if e['veredicto'] == 'se queda']
    resto = [v for v in V.columns if v not in q and X[v].notna().sum() >= 1000]  # sin dealers_repo_cambio_4s: solo 504 días (desvío anotado)
    todo = X.dropna(subset=per + ['mec'] + q + resto).index
    E = {'persistencia': brier(per, R), 'persistencia_mas_regla_mecanica': brier(per + ['mec'], R), 'persistencia_mas_las_que_se_quedan': brier(per + q, R), 'mas_todas_las_demas': brier(per + q + resto, R)}
    com = todo
    for k in E: com = com.intersection(E[k].index)
    res['conjunto_' + R] = {'dias': int(len(com)), 'tensos': int(X.loc[com, R].sum()), 'frecuencia_brier': round(float(((X.loc[com, R].mean() - X.loc[com, R]) ** 2).mean()), 5), **{k: round(float(E[k].loc[com].mean()), 5) for k in E}}
    d = (E['persistencia_mas_regla_mecanica'].loc[com] - E['persistencia_mas_las_que_se_quedan'].loc[com]).values; blq = np.arange(len(d)) // 20; ub = np.unique(blq)
    bs = [np.concatenate([d[blq == u] for u in rng.choice(ub, len(ub))]).mean() for _ in range(2000)]; res['conjunto_' + R]['p_quedan_vs_mecanica'] = round(float((np.array(bs) <= 0).mean()), 4)
    print(R, res['conjunto_' + R])
json.dump(res, open(_s, 'w'), indent=1, ensure_ascii=False)
