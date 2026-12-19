"""Prueba de las fuentes nuevas (PREREGISTRO_fuentes_nuevas.md). Uso: python3 -I fuentes_nuevas.py <dias_v21.csv> <carpeta datos> <salida.json>"""
import sys, json, warnings, csv; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(20261219)
lab = pd.read_csv(sys.argv[1], parse_dates=['fecha']).set_index('fecha').sort_index(); D = sys.argv[2].rstrip('/') + '/'
# CFTC
c = pd.read_csv(D + 'cftc_tff.csv', low_memory=False); c['n'] = c['Market_and_Exchange_Names'].str.upper().str.strip()
def mercado(n):
    if 'MICRO' in n: return None
    if 'E-MINI S&P 500' in n: return 'sp'
    if 'NASDAQ' in n: return 'nq'
    if n.startswith('JAPANESE YEN'): return 'jpy'
    if n.startswith('AUSTRALIAN DOLLAR'): return 'aud'
    if n.startswith('VIX FUTURES'): return 'vix'
c['m'] = c['n'].map(mercado); c = c.dropna(subset=['m'])
c['fecha'] = pd.to_datetime(c['Report_Date_as_MM_DD_YYYY'].astype(str).str[:10], errors='coerce')
for k in ('Open_Interest_All', 'Lev_Money_Positions_Long_All', 'Lev_Money_Positions_Short_All', 'Asset_Mgr_Positions_Long_All', 'Asset_Mgr_Positions_Short_All'):
    c[k] = pd.to_numeric(c[k], errors='coerce')
c['lev'] = (c.Lev_Money_Positions_Long_All - c.Lev_Money_Positions_Short_All) / c.Open_Interest_All
c['am'] = (c.Asset_Mgr_Positions_Long_All - c.Asset_Mgr_Positions_Short_All) / c.Open_Interest_All
c = c.groupby(['m', 'fecha'])[['lev', 'am', 'Open_Interest_All']].apply(lambda g: g.loc[g.Open_Interest_All.idxmax()]).reset_index()
F = {}
for m in ('sp', 'nq', 'jpy', 'aud', 'vix'):
    s = c[c.m == m].set_index('fecha').sort_index()
    s.index = s.index + pd.Timedelta(days=3)          # publicado el viernes: usable desde el cierre del viernes
    lev = s['lev']; pct = lev.rolling(52, min_periods=40).apply(lambda x: (x <= x[-1]).mean(), raw=True)
    F[f'cftc_{m}_nivel'] = pct; F[f'cftc_{m}_cambio'] = lev.diff()
    if m == 'sp': F['cftc_sp_gestoras'] = s['am'].rolling(52, min_periods=40).apply(lambda x: (x <= x[-1]).mean(), raw=True)
# Cboe put/call
def pc(f, col):
    rows = []
    for r in csv.reader(open(D + f, encoding='latin-1')):
        try: rows.append((pd.to_datetime(r[0].strip(), format='%m/%d/%Y'), float(r[col])))
        except Exception: pass
    s = pd.Series(dict(rows)).sort_index(); m5 = s.rolling(5).mean()
    return m5.rolling(252, min_periods=200).apply(lambda x: (x <= x[-1]).mean(), raw=True)
F['pc_total'] = pc('cboe_totalpc.csv', 4); F['pc_acciones'] = pc('cboe_equitypc.csv', 4); F['pc_indices'] = pc('cboe_indexpc.csv', 4); F['pc_vix'] = pc('cboe_vixpc.csv', 1)
# tabla diaria: valor conocido al cierre de D-1 (víspera) o del viernes anterior (domingo)
dias = lab.index[(lab.index >= '2010-06-01') & (lab.index <= '2026-12-11')]
def asof(s, t):
    s = s.dropna(); i = s.index.searchsorted(t, side='right') - 1
    return s.iloc[i] if i >= 0 and (t - s.index[i]).days <= 10 else np.nan
def tabla(modo):
    rows = []
    for k, d in enumerate(dias):
        prev = lab.index[lab.index < d]
        if modo == 'domingo': prev = prev[prev < d - pd.Timedelta(days=d.weekday())]
        t = prev[-1]; r = {'fecha': d, 'nota': lab.at[d, 'nota'], 'clase': lab.at[d, 'clase']}
        for n, s in F.items(): r[n] = asof(s, t)
        rows.append(r)
    X = pd.DataFrame(rows).set_index('fecha'); X = X[X.nota != 0]
    X['y'] = (X.nota > 0).astype(int); X['w'] = X.clase.map({'on': 2, 'off': 2, 'lateral alcista': 1, 'lateral bajista': 1, 'plano': .5})
    X['anio'] = X.index.year; X['sem'] = X.index.to_period('W').astype(str); return X
def adelante(X, cols, C=1e4):
    df = X.dropna(subset=cols); out = []
    for Y in range(max(2012, df.anio.min() + 2), 2027):
        tr = df[(df.anio < Y) & (df.anio >= Y - 6)]; te = df[df.anio == Y]
        if len(te) == 0 or len(tr) < 300: continue
        mu, sd = tr[cols].mean(), tr[cols].std() + 1e-12
        m = LogisticRegression(C=C, max_iter=2000).fit((tr[cols] - mu) / sd, tr.y, sample_weight=tr.w)
        out.append(pd.DataFrame({'p': m.predict_proba((te[cols] - mu) / sd)[:, 1], 'y': te.y, 'w': te.w, 'semana': te['sem'], 'anio': Y,
                                 'const': np.average(tr.y, weights=tr.w)}, index=te.index))
    return pd.concat(out) if out else None
def evaluar(P):
    bm = (P.p - P.y) ** 2; bc = (P.const - P.y) ** 2; b5 = (.5 - P.y) ** 2
    rc, r5 = np.average(bc, weights=P.w), np.average(b5, weights=P.w); ref = bc if rc <= r5 else b5
    g = (ref - bm) * P.w; us = P['semana'].unique(); gs = np.array([g[P['semana'] == u].sum() for u in us]); ws = np.array([P.w[P['semana'] == u].sum() for u in us])
    b = np.array([gs[k].sum() / ws[k].sum() for k in (rng.integers(0, len(us), len(us)) for _ in range(2000))])
    mid = P.index[len(P) // 2]
    def mj(msk): return round(float(np.average(ref[msk], weights=P.w[msk]) - np.average(bm[msk], weights=P.w[msk])), 5)
    return {'dias': int(len(P)), 'años': f'{P.anio.min()}–{P.anio.max()}', 'mejora': round(float(gs.sum() / ws.sum()), 5), 'p': round(float((b <= 0).mean()), 4),
            'mitad1': mj(P.index < mid), 'mitad2': mj(P.index >= mid), 'acierto': round(float(np.average((P.p > .5) == (P.y == 1), weights=P.w)), 3),
            'acierto_const': round(float(np.average((P.const > .5) == (P.y == 1), weights=P.w)), 3)}
res = {}; U = 0.05 / 18
for modo in ('vispera', 'domingo'):
    X = tabla(modo); nombres = [n for n in F if modo == 'vispera' or n.startswith('cftc')]
    for n in nombres:
        e = evaluar(adelante(X, [n])); e['aprueba'] = bool(e['p'] < U and e['mitad1'] > 0 and e['mitad2'] > 0 and e['acierto'] > e['acierto_const'])
        res[f'{modo}|{n}'] = e; print(modo, n, e, flush=True)
    for grupo, cols in (('todas_cftc', [n for n in F if n.startswith('cftc')]), ('todas_putcall', [n for n in F if n.startswith('pc')])):
        if modo == 'domingo' and grupo == 'todas_putcall': continue
        e = evaluar(adelante(X, cols, C=0.1)); res[f'{modo}|{grupo}'] = e; print(modo, grupo, e, flush=True)
json.dump(res, open(sys.argv[3], 'w'), indent=1, ensure_ascii=False)
