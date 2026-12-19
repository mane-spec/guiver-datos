"""Previsión de la tensión de funding y transmisión (PREREGISTRO_funding.md). Uso: python3 -I funding.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; rng = np.random.default_rng(20261219)
def fred(p):
    s = pd.read_csv(B + p); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('f')['v'].sort_index()
t = pd.read_csv(AQ + 'datos/nyfed_tipos.csv', parse_dates=['fecha'])
piv = lambda col: t.pivot_table(index='fecha', columns='tipo', values=col, aggfunc='first')
tasa = piv('tasa'); p99 = piv('p99')
iorb = fred('2026-12-18-base-historica/datos/IORB.csv')
D = pd.DataFrame({'sofr': tasa['SOFR'], 'tgcr': tasa['TGCR'], 'p99': p99['SOFR']}).dropna(subset=['sofr'])
D['iorb'] = iorb.reindex(D.index, method='ffill'); D = D[D.index >= '2021-07-29'].dropna(subset=['iorb'])
D['sp'] = ((D['sofr'] - D['iorb']) * 100).round(); D['tg'] = ((D['tgcr'] - D['iorb']) * 100).round(); D['p99s'] = ((D['p99'] - D['iorb']) * 100).round()
o = pd.read_csv(AQ + 'datos/nyfed_operaciones.csv', parse_dates=['fecha'])
srf = o[o['tipo'] == 'Repo'].groupby('fecha')['aceptado'].sum() / 1e9; rrp = o[(o['tipo'] == 'Reverse Repo') & (o['plazo'] == 'Overnight')].groupby('fecha')['aceptado'].sum() / 1e9
D['srf'] = srf.reindex(D.index).fillna(0); D['rrp'] = rrp.reindex(D.index).ffill()
c = pd.read_csv(AQ + 'datos/dts_caja.csv', parse_dates=['record_date'])
a = c[c['account_type'] == 'Treasury General Account (TGA) Closing Balance'].set_index('record_date')['open_today_bal']
b = c[c['account_type'].isin(['Treasury General Account (TGA)', 'Federal Reserve Account'])].set_index('record_date')['close_today_bal']
tga = pd.to_numeric(pd.concat([b, a]), errors='coerce').dropna().sort_index() / 1000; tga = tga[~tga.index.duplicated(keep='last')]
D['tga'] = tga.reindex(D.index, method='ffill')
D['R1'] = np.where(D['tg'].notna(), (D['sp'] >= 0) & (D['tg'] >= 0), D['srf'] >= 1)
D['R2'] = (D['sp'] >= 5) | (D['sp'].diff() >= 2)
D['R3'] = (D['sp'] >= 10) | (D['srf'] >= 1)
res = {}
# comprobación con el zip de Mario
m = pd.read_csv(AQ + 'datos_mario/1_repo_diario.csv', parse_dates=['fecha']).set_index('fecha'); m = m[m['tenso_regla_informe'].isin([True, False, 'True', 'False'])]
mm = m['tenso_regla_informe'].astype(str) == 'True'; mio = D['R1'].reindex(mm.index)
res['comprobacion_zip'] = {'sesiones': int(len(mm)), 'tensas_zip': int(mm.sum()), 'tensas_calculadas': int(mio.sum()), 'coinciden': int((mio == mm).sum()),
                           'distintas': [str(x.date()) for x in mm.index[(mio != mm).values]]}
# caja del Tesoro y calendario
s = pd.read_csv(B + '2026-12-19-ronda6-tesoro-boj-gamma/datos/subastas.csv', parse_dates=['issue_date', 'maturity_date'])
s['imp'] = pd.to_numeric(s['offering_amt'], errors='coerce').fillna(pd.to_numeric(s['total_accepted'], errors='coerce')) / 1e9; cup = s[s['security_type'] != 'Bill']
D['netc'] = cup.groupby('issue_date')['imp'].sum().reindex(D.index).fillna(0) - cup.groupby('maturity_date')['imp'].sum().reindex(D.index).fillna(0)
idx = D.index; pm = idx.to_period('M'); D['ultimo'] = np.r_[pm[:-1] != pm[1:], False].astype(float); D['primero'] = np.r_[False, pm[1:] != pm[:-1]].astype(float)
D['fin_trim'] = (D['ultimo'].astype(bool) & idx.month.isin([3, 6, 9, 12])).astype(float); D['fin_anio'] = (D['ultimo'].astype(bool) & (idx.month == 12)).astype(float)
D['dia15'] = [float(x.day in (15, 16, 17)) for x in idx]
D['mec'] = ((D['ultimo'] + D['primero'] > 0) | (D['netc'] >= 20)).astype(float)
# estado conocido: domingo (tipos hasta el jueves anterior; RRP/SRF/TGA hasta el viernes) y víspera (tipos de D-2; RRP/SRF de D-1)
pos = {d: i for i, d in enumerate(idx)}
def estado(i_t, i_o, pref, r):   # i_t: última sesión con tipos publicados; i_o: última con operaciones
    if i_t < 20 or i_o < 5: return
    w = D.iloc[i_t - 19:i_t + 1]
    r[pref + 'sp'] = D['sp'].iat[i_t]; r[pref + 'tg'] = D['tg'].iat[i_t] if D['tg'].iat[i_t] == D['tg'].iat[i_t] else D['sp'].iat[i_t]; r[pref + 'p99'] = D['p99s'].iat[i_t]
    for R in ('R1', 'R2', 'R3'):
        r[pref + R + '_5'] = w[R].iloc[-5:].mean(); r[pref + R + '_20'] = w[R].mean(); r[pref + R + '_ult'] = float(D[R].iat[i_t])
    r[pref + 'rrp'] = np.log1p(D['rrp'].iat[i_o]); r[pref + 'srf'] = np.log1p(D['srf'].iloc[i_o - 4:i_o + 1].sum()); r[pref + 'dtga'] = (D['tga'].iat[i_o] - D['tga'].iat[i_o - 5]) / 100
filas = []
for d in idx:
    i = pos[d]; lunes = d - pd.Timedelta(days=d.weekday()); prev = idx[idx < lunes]
    if len(prev) < 25: continue
    iv = pos[prev[-1]]                       # última sesión de la semana anterior (viernes)
    r = {'fecha': d}; estado(iv - 1, iv, 'dom_', r); estado(i - 2, i - 1, 'vis_', r); filas.append(r)
X = pd.DataFrame(filas).set_index('fecha'); D = D.join(X, how='inner'); D = D[D.index <= '2026-10-30']; D['anio'] = D.index.year; D['bl'] = np.arange(len(D)) // 20
CAL = ['ultimo', 'primero', 'fin_trim', 'fin_anio', 'dia15']; D['netc_s'] = D['netc'].clip(-100, 150) / 50; D['netc20'] = (D['netc'] >= 20).astype(float)
def vars_(pref, R): return CAL + ['netc_s', 'netc20'] + [pref + k for k in ('sp', 'tg', 'p99', R + '_5', R + '_20', R + '_ult', 'rrp', 'srf', 'dtga')]
def correr(R, pref):
    V = vars_(pref, R); Z = D.dropna(subset=V).copy(); Z['y'] = Z[R].astype(int); out = []
    for Y in (2023, 2024, 2025, 2026):
        tr = Z[Z['anio'] < Y]; te = Z[Z['anio'] == Y]
        mu = tr[V].mean(); sd = tr[V].std() + 1e-9
        f = tr['y'].mean()
        if tr['y'].nunique() < 2:  # sin días tensos en el entrenamiento: el modelo da la frecuencia (desviación anotada en el LEEME)
            pmod = np.full(len(te), f)
        else:
            pmod = LogisticRegression(C=0.3, max_iter=2000).fit((tr[V] - mu) / sd, tr['y']).predict_proba((te[V] - mu) / sd)[:, 1]
        pm_ = {k: (tr.loc[tr['mec'] == k, 'y'].mean() if (tr['mec'] == k).any() else f) for k in (0.0, 1.0)}
        pp_ = {k: (tr.loc[tr[pref + R + '_ult'] == k, 'y'].mean() if (tr[pref + R + '_ult'] == k).any() else f) for k in (0.0, 1.0)}
        out.append(pd.DataFrame({'p': pmod, 'F': f, 'M': te['mec'].map(pm_), 'P': te[pref + R + '_ult'].map(pp_), 'y': te['y'], 'bl': te['bl'], 'anio': Y}, index=te.index))
    P = pd.concat(out); y = P['y'].values; br = {k: float(((P[k] - y) ** 2).mean()) for k in ('p', 'F', 'M', 'P')}
    mejor = min(('F', 'M', 'P'), key=lambda k: br[k]); gan = ((P[mejor] - y) ** 2 - (P['p'] - y) ** 2).values
    bl = P['bl'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]; gs = np.array([gan[i].sum() for i in ix]); nn = np.array([len(i) for i in ix])
    kk = rng.integers(0, len(ub), (2000, len(ub))); bb = gs[kk].sum(1) / nn[kk].sum(1); an = P['anio'].values; av = P['p'] >= 0.30; avm = P['M'] > P['F']
    cal = pd.cut(P['p'], [0, .1, .2, .4, .6, 1.0], include_lowest=True)
    e = {'n': int(len(P)), 'tensos': int(y.sum()), 'frecuencia': round(float(y.mean()), 3), 'brier': {k: round(v, 4) for k, v in br.items()}, 'mejor_referencia': mejor,
         'mejora_brier': round(float(gan.mean()), 4), 'mejora_pct': round(float(100 * gan.mean() / br[mejor]), 1), 'p': round(float((bb <= 0).mean()), 4),
         'mejora_2023_24': round(float(gan[an <= 2024].mean()), 4), 'mejora_2025_26': round(float(gan[an >= 2025].mean()), 4),
         'aviso_30': {'avisos': int(av.sum()), 'precision': round(float(y[av].mean()), 3) if av.sum() else None, 'cobertura': round(float(y[av].sum() / max(y.sum(), 1)), 3)},
         'regla_mecanica': {'avisos': int(avm.sum()), 'precision': round(float(y[avm].mean()), 3) if avm.sum() else None, 'cobertura': round(float(y[avm].sum() / max(y.sum(), 1)), 3)},
         'calibracion': {str(k): [round(float(P['p'][cal == k].mean()), 2), round(float(P['y'][cal == k].mean()), 2), int((cal == k).sum())] for k in cal.cat.categories if (cal == k).sum()},
         'por_anio': {int(Y): {'tensos': int(P['y'][an == Y].sum()), 'brier_modelo': round(float(((P['p'] - P['y']) ** 2)[an == Y].mean()), 4), 'brier_ref': round(float(((P[mejor] - P['y']) ** 2)[an == Y].mean()), 4)} for Y in (2023, 2024, 2025, 2026)}}
    e['aprueba'] = bool(e['p'] < 0.05 and e['mejora_2023_24'] > 0 and e['mejora_2025_26'] > 0)
    V2 = V; mdl = LogisticRegression(C=0.3, max_iter=2000).fit((Z[V2] - Z[V2].mean()) / (Z[V2].std() + 1e-9), Z['y'])
    e['pesos_muestra_entera'] = {v: round(float(cf), 2) for v, cf in sorted(zip(V2, mdl.coef_[0]), key=lambda x: -abs(x[1]))}
    return e, P
res['frecuencia_por_anio'] = {R: {int(a_): round(float(g.mean()), 3) for a_, g in D[R].groupby(D.index.year)} for R in ('R1', 'R2', 'R3')}
res['prevision'] = {}; PS = {}
for R in ('R1', 'R2', 'R3'):
    for pref, nom in (('dom_', 'domingo'), ('vis_', 'vispera')):
        e, P = correr(R, pref); res['prevision'][f'{R}_{nom}'] = e; PS[(R, nom)] = P
        print(R, nom, 'n', e['n'], 'tensos', e['tensos'], 'brier', e['brier'], 'mejora', e['mejora_brier'], f"({e['mejora_pct']} %)", 'p', e['p'], e['mejora_2023_24'], e['mejora_2025_26'], 'aviso30', e['aviso_30'], 'mec', e['regla_mecanica'], 'APRUEBA' if e['aprueba'] else '')
# ---- transmisión
lab = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
baa = fred('2026-12-18-caso-a-caso/datos/BAA10Y.csv'); vix = fred('2026-12-18-caso-a-caso/datos/VIXCLS.csv')
t2 = pd.read_csv(AQ + 'datos/nyfed_tipos.csv', parse_dates=['fecha'])  # recalcular reglas hasta dic-2026 (la previsión se corta en oct por las subastas)
F = pd.DataFrame({'sofr': tasa['SOFR'], 'tgcr': tasa['TGCR']}).dropna(subset=['sofr']); F['iorb'] = iorb.reindex(F.index, method='ffill'); F = F[F.index >= '2021-07-29'].dropna(subset=['iorb'])
F['sp'] = ((F['sofr'] - F['iorb']) * 100).round(); F['tg'] = ((F['tgcr'] - F['iorb']) * 100).round(); F['srf'] = srf.reindex(F.index).fillna(0)
F['R1'] = np.where(F['tg'].notna(), (F['sp'] >= 0) & (F['tg'] >= 0), F['srf'] >= 1); F['R2'] = (F['sp'] >= 5) | (F['sp'].diff() >= 2); F['R3'] = (F['sp'] >= 10) | (F['srf'] >= 1)
T = F.join(lab[['nota', 'rv', 'forex']], how='inner'); T['bl'] = np.arange(len(T)) // 20
T['rv3'] = T['rv'] + T['rv'].shift(-1) + T['rv'].shift(-2); T['rv_d12'] = T['rv'].shift(-1) + T['rv'].shift(-2); T['fx_d12'] = T['forex'].shift(-1) + T['forex'].shift(-2); T['fx_al'] = T['forex'].shift(-1)
T['nota3'] = T['nota'] + T['nota'].shift(-1) + T['nota'].shift(-2)
T['dbaa'] = (baa.reindex(T.index).diff() * 100); T['dbaa3'] = (baa.reindex(T.index).shift(-2) - baa.reindex(T.index).shift(1)) * 100
T['dvix'] = np.log(vix.reindex(T.index)).diff() * 100; T['dvix3'] = (np.log(vix.reindex(T.index).shift(-2)) - np.log(vix.reindex(T.index).shift(1))) * 100
T['calma'] = ~(T['R1'] | T['R2'] | T['R3']); T['ini'] = T['R1'] & ~T['R1'].shift(1, fill_value=False).astype(bool)
def dif(y, m, c, bl, cola=1):
    ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]; out = []
    for _ in range(2000):
        i = np.concatenate([ix[j] for j in rng.integers(0, len(ub), len(ub))])
        if m[i].sum() == 0 or c[i].sum() == 0: continue
        out.append(y[i][m[i]].mean() - y[i][c[i]].mean())
    return round(float((np.array(out) <= 0).mean()), 4)
Z = T.dropna(subset=['rv3']); off3 = (Z['rv3'] < 0).values.astype(float)
res['transmision'] = {'dias': int(len(Z)), 'desde': str(Z.index.min().date()), 'hasta': str(Z.index.max().date())}
res['transmision']['TR1_fuerte_vs_calma'] = {'n_fuerte': int(Z['R3'].sum()), 'off_fuerte': round(float(off3[Z['R3'].values].mean()), 3), 'n_calma': int(Z['calma'].sum()), 'off_calma': round(float(off3[Z['calma'].values].mean()), 3),
                                             'p': dif(off3, Z['R3'].values, Z['calma'].values, Z['bl'].values)}
tab = {}
for nom, mk in (('calma', Z['calma']), ('tenso_R1', Z['R1']), ('tenso_R2', Z['R2']), ('fuerte_R3', Z['R3']), ('primer_dia_episodio_R1', Z['ini']), ('R1_dias_siguientes', Z['R1'] & ~Z['ini'])):
    g = Z[mk.values]
    tab[nom] = {'n': int(len(g)), 'bolsa_off_D': round(float((g['rv'] < 0).mean()), 3), 'bolsa_off_D_a_D2': round(float((g['rv3'] < 0).mean()), 3), 'bolsa_off_D1_D2': round(float((g['rv_d12'] < 0).mean()), 3),
                'forex_off_tramo_siguiente': round(float((g['fx_al'] < 0).mean()), 3), 'cesta_off_D_a_D2': round(float((g['nota3'] < 0).mean()), 3),
                'bolsa_media_D_a_D2': round(float(g['rv3'].mean()), 3), 'credito_pb_D_a_D2': round(float(g['dbaa3'].mean()), 2), 'vix_pct_D_a_D2': round(float(g['dvix3'].mean()), 2),
                'cesta_dia_fuerte_off': round(float((lab['clase'].reindex(g.index) == 'off').mean()), 3), 'cesta_dia_fuerte_on': round(float((lab['clase'].reindex(g.index) == 'on').mean()), 3)}
res['transmision']['tabla'] = tab
# TR2: tensión no prevista frente a prevista (R1, previsión del domingo, 2023–oct 2026)
P = PS[('R1', 'domingo')].join(T[['rv3']], how='inner').dropna(subset=['rv3']); P = P[P['y'] == 1]; o3 = (P['rv3'] < 0).values.astype(float); sor = (P['p'] < 0.2).values; pre = (P['p'] >= 0.4).values
res['transmision']['TR2_sorpresa_vs_prevista'] = {'n_sorpresa': int(sor.sum()), 'off_sorpresa': round(float(o3[sor].mean()), 3) if sor.sum() else None, 'n_prevista': int(pre.sum()), 'off_prevista': round(float(o3[pre].mean()), 3) if pre.sum() else None,
                                                  'p': dif(o3, sor, pre, P['bl'].values) if sor.sum() and pre.sum() else None}
# fails semanales
fa = pd.read_csv(AQ + 'datos/ofr_fails.csv', parse_dates=['fecha']); ft = fa[fa['serie'] == 'NYPD-PD_AFtD_T-A'].set_index('fecha')['valor'] / 1e9
W = pd.DataFrame({'fails': ft}); W = W[W.index >= '2021-08-01']; sem = F['R1'].groupby(F.index.to_period('W-WED')).sum()
W['tensos'] = [sem.get(d.to_period('W-WED'), np.nan) for d in W.index]; W['d'] = W['fails'].diff(); W['sig'] = W['fails'].shift(-1) - W['fails']; W = W.dropna()
res['transmision']['fails_semanales'] = {k: {'semanas': int(len(g)), 'fails_medios_bn': round(float(g['fails'].mean()), 1), 'cambio_semana_bn': round(float(g['d'].mean()), 1), 'cambio_semana_siguiente_bn': round(float(g['sig'].mean()), 1)}
                                         for k, g in (('sin_dias_tensos', W[W['tensos'] == 0]), ('1_2_dias_tensos', W[(W['tensos'] >= 1) & (W['tensos'] <= 2)]), ('3_o_mas', W[W['tensos'] >= 3]))}
print(json.dumps(res['comprobacion_zip'], ensure_ascii=False)); print(json.dumps(res['frecuencia_por_anio'])); print(json.dumps(res['transmision'], ensure_ascii=False, indent=1))
json.dump(res, open(SAL, 'w'), ensure_ascii=False, indent=1)
