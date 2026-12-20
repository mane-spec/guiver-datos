"""Capas de la Parte 3 como confirmación (PREREGISTRO.md). Uso: python3 -I capas.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; FT = B + '2026-12-19-funding-tension/'; _s = sys.argv[2]
exec(open(FT + 'funding.py').read().split('# comprobación con el zip')[0].replace("AQ = os.path.dirname(os.path.abspath(__file__)) + '/'", "AQ = FT").replace("SAL = sys.argv[2]; ", ""))
rng = np.random.default_rng(20261226); idx = D.index
s = pd.read_csv(B + '2026-12-19-ronda6-tesoro-boj-gamma/datos/subastas.csv', parse_dates=['issue_date', 'maturity_date'])
s['imp'] = pd.to_numeric(s['offering_amt'], errors='coerce').fillna(pd.to_numeric(s['total_accepted'], errors='coerce')) / 1e9; cup = s[s['security_type'] != 'Bill']
netc = cup.groupby('issue_date')['imp'].sum().reindex(idx).fillna(0) - cup.groupby('maturity_date')['imp'].sum().reindex(idx).fillna(0)
pm = idx.to_period('M'); D['mec'] = (np.r_[pm[:-1] != pm[1:], False] | np.r_[False, pm[1:] != pm[:-1]] | (netc.values >= 20)).astype(float)
# MOVE (sustituto VXTLT)
vx = pd.read_csv(FT + 'datos/cboe_VXTLT.csv'); vx['DATE'] = pd.to_datetime(vx['DATE']); vx = vx.set_index('DATE')['VXTLT'].astype(float).reindex(idx).ffill()
g10 = pd.read_csv(B + '2026-12-20-filtro-variables-liquidez/datos/fred_DGS10.csv', parse_dates=['fecha']).set_index('fecha')['valor'].reindex(idx).ffill()
sube = (vx / vx.shift(5) - 1 >= 0.10) | (vx >= vx.rolling(250).quantile(2 / 3)); refugio = g10 < g10.shift(5)
D['move_sube'] = sube; D['move_ok'] = sube & ~refugio; D['move_refugio'] = sube & refugio
# fails
pdj = pd.DataFrame(json.load(open(FT + 'datos/nyfed_pd.json'))['pd']['timeseries']); pdj['asofdate'] = pd.to_datetime(pdj['asofdate']); pdj['value'] = pd.to_numeric(pdj['value'], errors='coerce')
pp = pdj.pivot_table(index='asofdate', columns='keyid', values='value'); fd, fr_ = pp['PDFTD-USTET'], pp['PDFTR-USTET']
fw = ((fd.diff() > 0) & (fr_.diff() > 0) & ((fd + fr_) > (fd + fr_).rolling(8).mean())).astype(float)
D['fails'] = pd.Series([fw[fw.index <= d - pd.Timedelta(days=9)].iloc[-1] if (fw.index <= d - pd.Timedelta(days=9)).any() else np.nan for d in idx], index=idx) == 1
# crédito
hy = fred('2026-12-18-base-historica/datos/BAMLH0A0HYM2.csv').reindex(idx).ffill() * 100; ccc = fred('2026-12-18-base-historica/datos/BAMLH0A3HYC.csv').reindex(idx).ffill() * 100
D['credito'] = ((hy - hy.shift(5)) >= 15) | ((ccc - ccc.shift(5)) >= 40)
D['srfm'] = D['srf'] >= 1
D['fuerte'] = D['R3'].astype(bool)
def adelante(x, f): return pd.concat([x.shift(-k) for k in range(1, 6)], axis=1).apply(f, axis=1, raw=True).where(x.shift(-5).notna())
res = {}
for R in ('R1', 'R2'):
    y = D[R].astype(float); Z = D.copy(); Z['a'] = adelante(y, np.mean); Z['b'] = adelante(Z['fuerte'].astype(float), np.max); Z['c'] = adelante(Z['sp'], np.mean) - Z['sp']; Z['mec5'] = adelante(Z['mec'], np.sum)
    Z['n_capas'] = Z[['move_ok', 'fails', 'credito', 'srfm']].sum(axis=1); Z['conf'] = Z['n_capas'] >= 1
    Z['conf_sin_srf'] = Z[['move_ok', 'fails', 'credito']].sum(axis=1) >= 1
    Z['move_det'] = Z['move_ok'] & (Z['fails'] | Z['srfm']); Z['move_solo'] = Z['move_ok'] & ~(Z['fails'] | Z['srfm'])
    Z = Z[(Z.index >= '2024-01-01') & (Z.index <= '2026-10-30')].dropna(subset=['a']); Z['bl'] = np.arange(len(Z)) // 20
    P = Z[Z[R].astype(bool)]; ep = int((Z[R].astype(bool) & ~Z[R].astype(bool).shift(1, fill_value=False)).sum())
    def comp(M, g, k):
        a, b = M[M[g]], M[~M[g]]; d = a[k].mean() - b[k].mean() if len(a) and len(b) else float('nan'); ub = M['bl'].unique(); bs = []
        for _ in range(2000):
            W = pd.concat([M[M['bl'] == u] for u in rng.choice(ub, len(ub))]); x, z = W[W[g]], W[~W[g]]
            if len(x) > 2 and len(z) > 2: bs.append(x[k].mean() - z[k].mean())
        return {'n_si': int(len(a)), 'n_no': int(len(b)), 'si': round(float(a[k].mean()), 3) if len(a) else None, 'no': round(float(b[k].mean()), 3) if len(b) else None, 'dif': round(float(d), 3), 'p_una_cola': round(float((np.array(bs) <= 0).mean()), 4) if len(bs) > 200 else None}
    r = {'dias': int(len(Z)), 'dias_presion': int(len(P)), 'episodios': ep, 'frecuencia_capas_en_presion': {c: int(P[c].sum()) for c in ('move_sube', 'move_ok', 'move_refugio', 'fails', 'credito', 'srfm', 'conf')}}
    r['principal_a'] = comp(P, 'conf', 'a'); r['principal_b'] = comp(P, 'conf', 'b'); r['principal_c'] = comp(P, 'conf', 'c'); r['sin_srf_a'] = comp(P, 'conf_sin_srf', 'a')
    # control por regresión (OLS con bootstrap)
    def beta(M):
        Xm = np.c_[np.ones(len(M)), M['conf'].astype(float), M['sp'], M['mec5']]; return np.linalg.lstsq(Xm, M['a'].values, rcond=None)[0][1]
    ub = P['bl'].unique(); bs = [beta(pd.concat([P[P['bl'] == u] for u in rng.choice(ub, len(ub))])) for _ in range(2000)]
    r['principal_a_con_controles'] = {'coef': round(float(beta(P)), 3), 'p_una_cola': round(float((np.array(bs) <= 0).mean()), 4)}
    r['por_capa_a'] = {c: comp(P, c, 'a') for c in ('move_ok', 'move_refugio', 'move_sube', 'fails', 'credito', 'srfm')}
    r['move_lectura'] = {k: {'n': int(P[m].sum()), 'a': round(float(P.loc[m, 'a'].mean()), 3) if m.sum() else None, 'b': round(float(P.loc[m, 'b'].mean()), 3) if m.sum() else None, 'c': round(float(P.loc[m, 'c'].mean()), 2) if m.sum() else None}
                         for k, m in (('deterioro_confirmado', P['move_det']), ('subiendo_solo', P['move_solo']), ('subiendo_con_refugio', P['move_refugio']), ('no_subiendo', ~P['move_sube']))}
    r['por_numero_de_capas'] = {str(int(k)): {'n': int(len(g)), 'a': round(float(g['a'].mean()), 3), 'b': round(float(g['b'].mean()), 3)} for k, g in P.groupby('n_capas')}
    N = Z[~Z[R].astype(bool)]; N = N.assign(ap=(N['a'] > 0).astype(float)); r['sin_presion_aparece'] = {c: comp(N, c, 'ap') for c in ('conf_sin_srf', 'move_ok', 'fails', 'credito')}
    res[R] = r
json.dump(res, open(_s, 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
