"""Tensión por contexto desde que se conoce (PREREGISTRO.md). Uso: python3 -I operable.py <aprendizajes/base> <carpeta salida>"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'; O = sys.argv[2].rstrip('/') + '/'
src = open(B + '2026-12-20-rebote-forex-regimenes/rebote.py').read().split('# resultados D−1 → D+2')[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
rng = np.random.default_rng(35)
def lv(p): return fred('2026-12-18-base-historica/datos/' + p + '.csv')
spx_r = lv('SP500'); spx = spx_r.reindex(idx).ffill()
ma = spx_r.rolling(200).mean().reindex(idx).ffill()
aj = (lv('DEXUSAL') * lv('DEXJPUS')).dropna().reindex(idx).ffill()
vix = lv('VIXCLS').reindex(idx).ffill()
op = pd.read_csv(B + '2026-12-19-funding-tension/datos/nyfed_operaciones.csv', parse_dates=['fecha'])
repo = op[op['tipo'] == 'Repo'].groupby('fecha')['aceptado'].sum().reindex(idx).fillna(0) / 1e9
p90 = sp.shift(1).rolling(250, min_periods=250).quantile(0.9)
trel = (sp >= 0) & (sp >= p90)
d1 = trel & ~trel.shift(1, fill_value=False)
fut = lambda x, a, b: (x.shift(-b) / x.shift(-a) - 1) * 100
m_spx = fut(spx, 1, 3); m_aj = fut(aj, 1, 3)
sigue = pd.concat([trel.shift(-k) for k in (1, 2, 3)], axis=1).fillna(False).any(axis=1)
mx = pd.concat([sp.shift(-k) for k in (1, 2, 3)], axis=1).max(axis=1)
rp = pd.concat([repo.shift(-k) for k in (1, 2, 3)], axis=1).max(axis=1)
empeora = (mx >= sp + 2) | (rp >= 1)
ctx = pd.DataFrame({'bolsa': np.where(spx.shift(1) < ma.shift(1), 'bajista', 'alcista'), 'cal': np.where(cal, 'calendario', 'sin calendario'),
                    'vix': np.where(vix.shift(1) >= 20, 'VIX≥20', 'VIX<20'), 'mitad': np.where(idx < pd.Timestamp('2022-01-01'), '2019-21', '2022-26')}, index=idx)
salto = (sp.diff() >= 10)
casos, ult_d = [], None
for d in idx[d1.values]:
    if d < pd.Timestamp('2019-04-01') or d in fx: continue
    i = idx.get_loc(d)
    if ult_d is not None and i - ult_d < 5: continue
    ult_d = i
    if pd.isna(m_spx.iloc[i]): continue
    casos.append(d)
C = ctx.loc[casos].copy()
C['dif_pb'] = sp.loc[casos]; C['sube_pb'] = sp.diff().loc[casos]; C['p90_pb'] = p90.loc[casos].round(1)
C['salto'] = np.where(salto.loc[casos], 'salto ≥10', 'menor'); C['repo_D_bn'] = repo.loc[casos].round(1)
C['sigue_tensa'] = sigue.loc[casos]; C['empeora'] = empeora.loc[casos]
C['spx_d1d3'] = m_spx.loc[casos].round(2); C['audjpy_d1d3'] = m_aj.loc[casos].round(2)
# referencia emparejada
ok = ~(trel | trel.shift(1, fill_value=False) | trel.shift(2, fill_value=False)) & m_spx.notna() & (idx >= pd.Timestamp('2019-04-01')) & ~idx.isin(list(fx))
R = ctx[ok].assign(spx=m_spx[ok], aj=m_aj[ok])
key = ['bolsa', 'cal', 'vix', 'mitad']
pools = {k: g for k, g in R.groupby(key)}
def comparar(Z, col, rcol):
    obs = (Z[col] > 0).mean() * 100
    draws, esp = [], []
    for _, r in Z.iterrows():
        g = pools.get(tuple(r[key]));
        if g is None or len(g) < 10: g = R
        v = (g[rcol].dropna() > 0).values; esp.append(v.mean()); draws.append(rng.choice(v, 10000))
    sim = np.mean(draws, axis=0) * 100; e = np.mean(esp) * 100
    p = (np.abs(sim - e) >= abs(obs - e) - 1e-9).mean()
    return {'n': len(Z), 'observado': round(obs), 'esperado': round(e), 'dif': round(obs - e), 'p': round(p, 3)}
res = {'n_casos': len(C)}
grupos = {'todos': C}
for c, vals in (('bolsa', ['alcista', 'bajista']), ('salto', ['salto ≥10', 'menor']), ('cal', ['calendario', 'sin calendario']), ('mitad', ['2019-21', '2022-26'])):
    for v in vals: grupos[f'{c}={v}'] = C[C[c] == v]
for nombre, Z in grupos.items():
    if len(Z) == 0: continue
    fila = {'spx': comparar(Z, 'spx_d1d3', 'spx'), 'audjpy': comparar(Z.dropna(subset=['audjpy_d1d3']), 'audjpy_d1d3', 'aj'),
            'liquidez_sigue_tensa_%': round(Z.sigue_tensa.mean() * 100), 'liquidez_empeora_%': round(Z.empeora.mean() * 100)}
    fila['spx_por_mitad'] = {m: comparar(Z[Z.mitad == m], 'spx_d1d3', 'spx')['dif'] if (Z.mitad == m).sum() >= 3 else None for m in ('2019-21', '2022-26')}
    res[nombre] = fila
# control negativo: días 1 P-065 con SOFR bajo el tope
neg = [d for d in idx[dia1.values] if d >= pd.Timestamp('2019-04-01') and d not in fx and sp.loc[d] < 0 and pd.notna(m_spx.loc[d])]
N = ctx.loc[neg].assign(spx_d1d3=m_spx.loc[neg])
res['control_negativo_P065_bajo_IORB'] = comparar(N, 'spx_d1d3', 'spx')
C.to_csv(O + 'casos.csv'); json.dump(res, open(O + 'resultados.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
print(C.to_string())
