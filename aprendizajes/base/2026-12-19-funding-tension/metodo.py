"""Método de tensión con opciones (PREREGISTRO_metodo.md). Uso: python3 -I metodo.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import numpy as np, pandas as pd
from scipy.optimize import minimize
AQ = os.path.dirname(os.path.abspath(__file__)) + '/'
src = open(AQ + 'funding.py').read().split('def correr')[0]
_sal = sys.argv[2]; exec(src)          # construye D (hasta oct-2026) con R1/R2/R3, mec y estados dom_/vis_
SAL = _sal; rng = np.random.default_rng(20261220)
OP = B + '2026-12-18-datos-opciones-calendario/'
def ser(n): return pd.read_csv(OP + n + '.csv', parse_dates=['fecha']).set_index('fecha')['valor'].astype(float).sort_index()
vix, v3, v9, vv, sk = ser('vix'), ser('vix3m'), ser('vix9d'), ser('vvix'), ser('skew')
O = pd.DataFrame({'ts': np.log(vix / v3), 'dv5': np.log(vix).diff(5), 'v9': np.log(v9 / vix), 'vvix': np.log(vv), 'skew': sk / 100}).dropna(subset=['ts', 'dv5'])
O['ts_pl'] = O['ts'].shift(250); O['dv5_pl'] = O['dv5'].shift(250)
idx = D.index; n = len(D); mec = D['mec'].values
kt = {'dom': np.full(n, -1), 'vis': np.full(n, -1)}; ko = {'dom': np.full(n, -1), 'vis': np.full(n, -1)}
for i, d in enumerate(idx):
    lunes = d - pd.Timedelta(days=d.weekday()); iv = np.searchsorted(idx, lunes) - 1
    kt['dom'][i] = iv - 1; ko['dom'][i] = iv; kt['vis'][i] = i - 2; ko['vis'][i] = i - 1
def sig(z): return 1 / (1 + np.exp(-z))
def ajusta(off, X, y, C=0.3):
    k = X.shape[1]
    def f(w):
        z = off + w[0] + X @ w[1:]; return np.sum(np.logaddexp(0, z) - y * z) + (w[1:] @ w[1:]) / (2 * C)
    return minimize(f, np.zeros(k + 1), method='BFGS').x
def pboot(g, bl, dos=False):
    ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]; gs = np.array([g[i].sum() for i in ix]); nn = np.array([len(i) for i in ix])
    kk = rng.integers(0, len(ub), (4000, len(ub))); bb = gs[kk].sum(1) / nn[kk].sum(1); p = float((bb <= 0).mean())
    return round(min(1.0, 2 * min(p, 1 - p)) if dos else p, 4)
def correr(R, inf, xs=('ts', 'dv5')):
    y = D[R].astype(float).values; ult = D[('dom_' if inf == 'dom' else 'vis_') + R + '_ult'].values; K = kt[inf]
    pA = np.full(n, np.nan); F = pA.copy(); F250 = pA.copy(); M = pA.copy(); P = pA.copy()
    for i in range(n):
        k = K[i]
        if k < 60: continue
        a = max(0, k - 249); yw, mw, uw = y[a:k + 1], mec[a:k + 1], ult[a:k + 1]; f = yw.mean(); c = (mw == mec[i]) & (uw == ult[i])
        pA[i] = (yw[c].sum() + 10 * f) / (c.sum() + 10); F250[i] = f
        ye, me, ue = y[:k + 1], mec[:k + 1], ult[:k + 1]; F[i] = ye.mean()
        M[i] = ye[me == mec[i]].mean() if (me == mec[i]).any() else F[i]; P[i] = ye[ue == ult[i]].mean() if (ue == ult[i]).any() else F[i]
    X = np.column_stack([O[x].reindex(idx[np.clip(ko[inf], 0, None)], method='ffill').values for x in xs])
    off = np.log(np.clip(pA, .005, .995) / (1 - np.clip(pA, .005, .995)))
    pB = pA.copy(); pB0 = pA.copy(); act = np.zeros(n, bool); coefs = None; ok = ~np.isnan(pA) & ~np.isnan(X).any(1)
    te = np.where((idx.year >= 2023) & ok)[0]; mes = idx.to_period('M')
    for m in pd.unique(mes[te]):
        dm = te[mes[te] == m]; tr = np.where(ok & (np.arange(n) <= K[dm[0]]))[0]
        if y[tr].sum() < 30: continue
        mu = X[tr].mean(0); sd = X[tr].std(0) + 1e-9; Z = (X - mu) / sd
        w0 = ajusta(off[tr], np.zeros((len(tr), 0)), y[tr]); w = ajusta(off[tr], Z[tr], y[tr])
        pB0[dm] = sig(off[dm] + w0[0]); pB[dm] = sig(off[dm] + w[0] + Z[dm] @ w[1:]); act[dm] = True; coefs = w[1:]
    T = pd.DataFrame({'y': y, 'A': pA, 'B': pB, 'B0': pB0, 'F': F, 'F250': F250, 'M': M, 'P': P, 'act': act, 'ult': ult, 'mec': mec, 'anio': idx.year}, index=idx).iloc[te]
    T['bl'] = np.arange(len(T)) // 20; e = {'n': len(T), 'tensos': int(T['y'].sum())}
    br = lambda c, Tm=T: float(((Tm[c] - Tm['y']) ** 2).mean())
    e['brier'] = {c: round(br(c), 4) for c in ('A', 'F', 'F250', 'M', 'P')}
    refs = ('F', 'F250', 'M', 'P'); mejor = min(refs, key=br); e['mejor_ref'] = mejor
    e['p_A_vs'] = {c: pboot(((T[c] - T['y']) ** 2 - (T['A'] - T['y']) ** 2).values, T['bl'].values) for c in refs}
    gA = (T[mejor] - T['y']) ** 2 - (T['A'] - T['y']) ** 2
    e['mejora_A_por_anio'] = {int(a): round(float(gA[T['anio'] == a].mean()), 4) for a in (2023, 2024, 2025, 2026)}
    e['H1'] = bool(max(e['p_A_vs'].values()) < 0.025 and e['mejora_A_por_anio'][2025] > 0 and e['mejora_A_por_anio'][2026] > 0)
    Ta = T[T['act']]; gB = ((Ta['B0'] - Ta['y']) ** 2 - (Ta['B'] - Ta['y']) ** 2)
    e['opciones'] = {'dias_activos': len(Ta), 'tensos': int(Ta['y'].sum()), 'desde': str(Ta.index.min().date()) if len(Ta) else None,
                     'brier': {c: round(br(c, Ta), 4) for c in ('A', 'B0', 'B')} if len(Ta) else None, 'mejora_B_vs_B0': round(float(gB.mean()), 4) if len(Ta) else None,
                     'p_dos_colas': pboot(gB.values, Ta['bl'].values, True) if len(Ta) else None,
                     'por_anio': {int(a): round(float(gB[Ta['anio'] == a].mean()), 4) for a in (2025, 2026) if (Ta['anio'] == a).any()},
                     'pesos_ultimo_ajuste': dict(zip(xs, [round(float(c), 2) for c in coefs])) if coefs is not None else None}
    o = e['opciones']; e['H2'] = bool(len(Ta) and o['p_dos_colas'] < 0.025 and o['mejora_B_vs_B0'] > 0 and all(v > 0 for v in o['por_anio'].values()))
    En = T[T['ult'] == 0]; e['entrada'] = {'n': len(En), 'tensos': int(En['y'].sum()), 'brier': {c: round(br(c, En), 4) for c in ('A', 'B', 'F250', 'M')}}
    def av(mk): return {'avisos': int(mk.sum()), 'precision': round(float(T['y'][mk].mean()), 3) if mk.sum() else None, 'cobertura': round(float(T['y'][mk].sum() / max(T['y'].sum(), 1)), 3)}
    e['avisos'] = {'A_30': av(T['A'] >= .3), 'B_30': av(T['B'] >= .3), 'regla_mecanica': av(T['mec'] == 1), 'ultimo_tenso': av(T['ult'] == 1)}
    cal = pd.cut(T['A'], [0, .05, .15, .3, .5, 1.0], include_lowest=True)
    e['calibracion_A'] = {str(k): [round(float(T['A'][cal == k].mean()), 2), round(float(T['y'][cal == k].mean()), 2), int((cal == k).sum())] for k in cal.cat.categories if (cal == k).sum()}
    return e
res = {}
for R in ('R1', 'R2', 'R3'):
    for inf in ('dom', 'vis'):
        e = correr(R, inf); res[f'{R}_{inf}'] = e
        print(R, inf, e['brier'], 'pA', e['p_A_vs'], e['mejora_A_por_anio'], 'H1', e['H1'], '| op', e['opciones']['brier'], e['opciones']['mejora_B_vs_B0'], 'p', e['opciones']['p_dos_colas'], e['opciones']['por_anio'], e['opciones']['pesos_ultimo_ajuste'], 'H2', e['H2'])
        print('   entrada', e['entrada'], 'avisos', e['avisos'])
res['exploratorio_opciones_R1_dom'] = {}
for nom, xs in (('vix9d_vix', ('v9',)), ('vvix', ('vvix',)), ('skew', ('skew',)), ('placebo_250', ('ts_pl', 'dv5_pl'))):
    o = correr('R1', 'dom', xs)['opciones']; res['exploratorio_opciones_R1_dom'][nom] = o; print(nom, o['mejora_B_vs_B0'], o['p_dos_colas'], o['por_anio'], o['pesos_ultimo_ajuste'])
json.dump(res, open(SAL, 'w'), indent=1, ensure_ascii=False)
