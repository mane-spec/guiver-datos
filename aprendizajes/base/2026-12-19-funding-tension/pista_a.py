"""Parte A del PREREGISTRO_ronda_transmision.md: comprobaciones de la pista de opciones. Uso: python3 -I pista_a.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; _s = sys.argv[2]
exec(open(AQ + 'transmision_opciones.py').read().split('def prueba')[0])
rng = np.random.default_rng(20261222); res = {}
tsr = ts.reindex(T.index, method='ffill').shift(1); T['ratio'] = np.exp(tsr)
for w in (125, 500): T[f'tr{w}'] = (1 - (ts > ts.rolling(w).median().shift(1)).astype(float).where(ts.rolling(w).median().shift(1).notna())).shift(1).reindex(T.index)
T['tr'] = 1 - T['s_ts']; T['ten'] = T['R2'].astype(float); T['y3'] = (T['rv3'] < 0).astype(float); T['rv12'] = T['rv'].shift(-1) + T['rv'].shift(-2); T['y12'] = (T['rv12'] < 0).astype(float)
T['prev5'] = T['rv'].rolling(5).sum().shift(1); T['lvix'] = np.log(vix.reindex(T.index, method='ffill')).shift(1)
T = T.dropna(subset=['rv12', 'prev5', 'lvix', 'tr']); bl = T['bl'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
def boot(f, n=1500):
    out = []
    for _ in range(n):
        i = np.concatenate([ix[j] for j in rng.integers(0, len(ub), len(ub))])
        try: out.append(f(T.iloc[i]))
        except Exception: pass
    return np.array(out, float)
def dd(Z, y='y3', s='tr'):
    t = Z['ten'] == 1; c = Z['calma']; a = Z[s] == 1; b = Z[s] == 0
    return (Z[y][t & a].mean() - Z[y][t & b].mean()) - (Z[y][c & a].mean() - Z[y][c & b].mean())
def dif(Z, y='y3', s='tr'):
    t = Z['ten'] == 1; return Z[y][t & (Z[s] == 1)].mean() - Z[y][t & (Z[s] == 0)].mean()
# A1 rebote
def inter(Z):
    X = np.column_stack([Z['ten'], Z['tr'], Z['ten'] * Z['tr'], (Z['prev5'] - T['prev5'].mean()) / T['prev5'].std(), (Z['lvix'] - T['lvix'].mean()) / T['lvix'].std()])
    return LogisticRegression(C=1e6, max_iter=2000).fit(X, Z['y3']).coef_[0][2]
b = boot(inter, 800); res['A1_rebote'] = {'interaccion': round(float(inter(T)), 3), 'p': round(float((b <= 0).mean()), 4)}; res['A1_rebote']['pasa'] = bool(res['A1_rebote']['interaccion'] > 0 and res['A1_rebote']['p'] < 0.10)
# A2 episodios
pos = np.where(T['ten'] == 1)[0]; prim = [p for k, p in enumerate(pos) if k == 0 or p - pos[k - 1] > 5]; E = T.iloc[prim]
def de(Z): return float(Z['y3'][Z['tr'] == 1].mean() - Z['y3'][Z['tr'] == 0].mean())
a2 = {'episodios': len(E), 'tranquilo': [int((E['tr'] == 1).sum()), round(float(E['y3'][E['tr'] == 1].mean()), 3)], 'nervioso': [int((E['tr'] == 0).sum()), round(float(E['y3'][E['tr'] == 0].mean()), 3)], 'dif': round(de(E), 3),
      'sin_abril_2025': round(de(E[~((E.index.year == 2025) & (E.index.month == 4))]), 3), 'sin_cada_anio': {int(a): round(de(E[E.index.year != a]), 3) for a in sorted(set(E.index.year))}}
a2['pasa'] = bool(a2['dif'] >= 0.09 and a2['sin_abril_2025'] > 0 and all(v > 0 for v in a2['sin_cada_anio'].values())); res['A2_episodios'] = a2
# también por día, quitando cada año
res['por_dia_sin_cada_anio'] = {int(a): round(float(dif(T[T.index.year != a])), 3) for a in sorted(set(T.index.year[T['ten'] == 1]))}
res['por_dia_por_anio'] = {int(a): [int(((T.index.year == a) & (T['ten'] == 1) & (T['tr'] == 1)).sum()), int(((T.index.year == a) & (T['ten'] == 1) & (T['tr'] == 0)).sum()), round(float(dif(T[T.index.year == a])), 3)] for a in sorted(set(T.index.year[T['ten'] == 1]))}
# A3 ventana limpia
b = boot(lambda Z: dd(Z, 'y12')); res['A3_D1_D2'] = {'tenso_tranquilo': round(float(T['y12'][(T['ten'] == 1) & (T['tr'] == 1)].mean()), 3), 'tenso_nervioso': round(float(T['y12'][(T['ten'] == 1) & (T['tr'] == 0)].mean()), 3), 'dif_de_dif': round(float(dd(T, 'y12')), 3), 'p': round(float((b <= 0).mean()), 4)}
res['A3_D1_D2']['pasa'] = bool(res['A3_D1_D2']['dif_de_dif'] > 0 and res['A3_D1_D2']['p'] < 0.10)
# informativas
t = T['ten'] == 1; inf = {}
inf['umbral_fijo'] = {'ratio<0.90': [int((t & (T['ratio'] < .9)).sum()), round(float(T['y3'][t & (T['ratio'] < .9)].mean()), 3)], '0.90-1.00': [int((t & (T['ratio'] >= .9) & (T['ratio'] <= 1)).sum()), round(float(T['y3'][t & (T['ratio'] >= .9) & (T['ratio'] <= 1)].mean()), 3)], '>1.00': [int((t & (T['ratio'] > 1)).sum()), round(float(T['y3'][t & (T['ratio'] > 1)].mean()), 3) if (t & (T['ratio'] > 1)).sum() else None]}
inf['mediana_125_500'] = {w: round(float(dd(T.dropna(subset=[f'tr{w}']), 'y3', f'tr{w}')), 3) for w in (125, 500)}
pm = T.index.to_period('M'); i_ = np.arange(len(T)); camb = np.r_[False, pm[1:] != pm[:-1]]; cerca = np.zeros(len(T), bool)
for p in np.where(camb)[0]: cerca[max(0, p - 3):p + 2] = True
inf['fin_de_mes'] = {'cerca': [int((t & cerca).sum()), round(float(dif(T[cerca])), 3)], 'resto': [int((t & ~cerca).sum()), round(float(dif(T[~cerca])), 3)]}
inf['rendimiento_medio_D_a_D2'] = {'tenso_tranquilo': round(float(T['rv3'][t & (T['tr'] == 1)].mean()), 3), 'tenso_nervioso': round(float(T['rv3'][t & (T['tr'] == 0)].mean()), 3), 'calma_tranquilo': round(float(T['rv3'][T['calma'] & (T['tr'] == 1)].mean()), 3), 'calma_nervioso': round(float(T['rv3'][T['calma'] & (T['tr'] == 0)].mean()), 3)}
# placebo de fechas: mismos recuentos por año y tramo del mes
real = dif(T); tram = pd.cut(T.index.day, [0, 5, 14, 24, 31]).codes; clave = T.index.year * 10 + tram; cnt = pd.Series(clave[t.values]).value_counts(); pl = []
for _ in range(1000):
    m = np.zeros(len(T), bool)
    for k, c in cnt.items():
        cand = np.where((clave == k) & ~t.values)[0]
        if len(cand) >= c: m[rng.choice(cand, c, replace=False)] = True
    Z = T[m]; pl.append(Z['y3'][Z['tr'] == 1].mean() - Z['y3'][Z['tr'] == 0].mean())
inf['placebo_fechas'] = {'dif_real': round(float(real), 3), 'media_placebo': round(float(np.nanmean(pl)), 3), 'p_placebo_mayor_o_igual': round(float((np.array(pl) >= real).mean()), 4)}
res['informativas'] = inf; res['pista_viva'] = bool(res['A1_rebote']['pasa'] and a2['pasa'] and res['A3_D1_D2']['pasa'])
json.dump(res, open(_s, 'w'), indent=1, ensure_ascii=False, default=str); print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
