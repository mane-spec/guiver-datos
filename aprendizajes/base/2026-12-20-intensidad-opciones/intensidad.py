"""Opciones frente a volatilidad realizada en la intensidad (PREREGISTRO.md). Uso: python3 -I intensidad.py <aprendizajes/base> <salida.json>"""
import sys, json, math, datetime as dt
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; rng = np.random.default_rng(20261224)
L = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
L['fuerte'] = L['clase'].isin(['on', 'off']).astype(float); L['abs'] = L['nota'].abs()
OP = B + '2026-12-18-datos-opciones-calendario/'
ser = lambda n: pd.read_csv(OP + n + '.csv', parse_dates=['fecha']).set_index('fecha')['valor'].astype(float).sort_index()
vix, v3, v9 = ser('vix'), ser('vix3m'), ser('vix9d')
Ov = pd.DataFrame({'vix_log': np.log(vix), 'vix_pctl': vix.rolling(252).apply(lambda w: (w <= w[-1]).mean(), raw=True), 'vix_term': vix / v3.reindex(vix.index), 'vix9': v9.reindex(vix.index) / vix})
Rv = pd.DataFrame({'r5': np.log(L['abs'].rolling(5).mean() + 1e-6), 'r20': np.log(L['abs'].rolling(20).mean() + 1e-6), 'f20': L['fuerte'].rolling(20).mean()})
def empleo(a, m):
    am, mm = (a, m - 1) if m > 1 else (a - 1, 12); d12 = dt.date(am, mm, 12); return d12 + dt.timedelta(days=(5 - d12.weekday()) % 7) + dt.timedelta(days=20)
emp = {pd.Timestamp(empleo(a, m)) for a in range(2006, 2028) for m in range(1, 13)}
idx = L.index; filas = []
for i, d in enumerate(idx):
    lun = d - pd.Timedelta(days=d.weekday()); vie = lun - pd.Timedelta(days=3)
    o = Ov[Ov.index <= vie]; r = Rv[Rv.index <= vie]
    if len(o) < 260 or len(r) < 25: continue
    h = int((idx[(idx >= lun) & (idx <= d)]).size)
    x = {'lunes': float(d.weekday() == 0), 'viernes': float(d.weekday() == 4), 'inicio_mes': float(i > 0 and idx[i - 1].month != d.month), 'fin_mes': float(i + 1 < len(idx) and idx[i + 1].month != d.month), 'empleo': float(d in emp)}
    x.update({f'h{k}': float(h == k) for k in range(1, 6)}); x.update(o.iloc[-1].to_dict()); x.update(r.iloc[-1].to_dict())
    filas.append(dict(x, fecha=d, semana=lun, h=h, y=L['fuerte'].iat[i]))
P = pd.DataFrame(filas).set_index('fecha'); P = P[P.index >= '2008-01-01']
CAL = ['lunes', 'viernes', 'inicio_mes', 'fin_mes', 'empleo', 'h1', 'h2', 'h3', 'h4', 'h5']; VR = ['r5', 'r20', 'f20']; VO = ['vix_log', 'vix_pctl', 'vix_term', 'vix9']
mods = {'R': CAL + VR, 'O': CAL + VO, 'RO': CAL + VR + VO, 'CAL': CAL}; out = []
for a in range(2016, 2027):
    tr = P[P.index.year < a]; te = P[P.index.year == a]; o = pd.DataFrame({'y': te['y'], 'semana': te['semana'], 'h': te['h'], 'F': tr['y'].mean()}, index=te.index)
    for nom, V in mods.items():
        med = tr[V].median(); Xa = tr[V].fillna(med); Xb = te[V].fillna(med); mu = Xa.mean(); sd = Xa.std() + 1e-9
        o[nom] = LogisticRegression(C=1.0, max_iter=3000).fit((Xa - mu) / sd, tr['y']).predict_proba((Xb - mu) / sd)[:, 1]
    out.append(o)
T = pd.concat(out); y = T['y'].values; sem = T['semana'].values; us = np.unique(sem); ix = [np.where(sem == u)[0] for u in us]
def cmp(a, b, m=None):   # mejora de a sobre b (positiva = a mejor), p una cola
    g = ((T[b] - T['y']) ** 2 - (T[a] - T['y']) ** 2).values
    if m is not None: g = np.where(m, g, np.nan)
    gs = np.array([np.nansum(g[i]) for i in ix]); nn = np.array([np.sum(~np.isnan(g[i])) for i in ix]); kk = rng.integers(0, len(us), (4000, len(us))); bb = gs[kk].sum(1) / np.maximum(nn[kk].sum(1), 1)
    return {'mejora': round(float(np.nanmean(g)), 5), 'p': round(float((bb <= 0).mean()), 4)}
res = {'dias': int(len(T)), 'fuertes_pct': round(float(100 * y.mean()), 1), 'brier': {c: round(float(((T[c] - y) ** 2).mean()), 5) for c in ('F', 'CAL', 'R', 'O', 'RO')}}
res['H_RO_vs_R'] = cmp('RO', 'R'); res['H_RO_vs_R']['aprueba'] = bool(res['H_RO_vs_R']['mejora'] > 0 and res['H_RO_vs_R']['p'] < 0.05)
res['secundarias'] = {'O_vs_R': cmp('O', 'R'), 'R_vs_F': cmp('R', 'F'), 'O_vs_F': cmp('O', 'F'), 'RO_vs_F': cmp('RO', 'F'), 'RO_vs_O': cmp('RO', 'O'),
                      'RO_vs_R_por_h': {int(h): cmp('RO', 'R', (T['h'] == h).values) for h in range(1, 6)}, 'RO_vs_F_por_h': {int(h): cmp('RO', 'F', (T['h'] == h).values) for h in range(1, 6)},
                      'RO_vs_R_2016_20': cmp('RO', 'R', (T.index.year <= 2020)), 'RO_vs_R_2021_26': cmp('RO', 'R', (T.index.year >= 2021))}
q = pd.qcut(T['RO'], 5); res['calibracion_RO'] = [[round(float(100 * T['RO'][q == k].mean()), 1), round(float(100 * T['y'][q == k].mean()), 1)] for k in q.cat.categories]
q = pd.qcut(T['R'], 5); res['calibracion_R'] = [[round(float(100 * T['R'][q == k].mean()), 1), round(float(100 * T['y'][q == k].mean()), 1)] for k in q.cat.categories]
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False, indent=1))
