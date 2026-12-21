"""Tensión redefinida en el régimen nuevo (PREREGISTRO.md). Uso: python3 -I regimen.py <aprendizajes/base>"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-20-rebote-forex-regimenes/rebote.py').read().split('# resultados D−1 → D+2')[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
rng = np.random.default_rng(39)
t = pd.read_csv(B + '2026-12-19-funding-tension/datos/nyfed_tipos.csv', parse_dates=['fecha'])
p99 = t[t.tipo == 'SOFR'].set_index('fecha')['p99'].reindex(idx); tg = t[t.tipo == 'TGCR'].set_index('fecha')['tasa'].reindex(idx)
top = tope.reindex(idx).ffill()
op = pd.read_csv(B + '2026-12-19-funding-tension/datos/nyfed_operaciones.csv', parse_dates=['fecha'])
repo = op[op.tipo == 'Repo'].groupby('fecha')['aceptado'].sum().reindex(idx).fillna(0) / 1e9
lv = lambda p: fred('2026-12-18-base-historica/datos/' + p + '.csv')
spx_r = lv('SP500'); ma = spx_r.rolling(200).mean(); spx_p = spx_r.reindex(idx).ffill(); ma_p = ma.reindex(idx).ffill()
d10 = lv('DGS10').reindex(idx); c10 = (d10 - d10.ffill().shift(1)) * 100
def fx_(n):
    s = pd.read_csv(B + '2026-12-18-cesta-fx/datos/' + n + '.csv'); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f']); return pd.to_numeric(s.set_index('f')['v'], errors='coerce').dropna()
aj = (fx_('DEXUSAL') * fx_('DEXJPUS')).dropna(); ajr = (aj.shift(-3) / aj - 1) * 100
E = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha')
calb = pd.Series(cal.values, index=idx)
cond = {'T0 SOFR>=IORB': sp >= 0, 'T1 SRF>=1000M': repo >= 1, 'T2 p99 SOFR-IORB>=10pb': (p99 - top) * 100 >= 10, 'T3 TGCR>=IORB': (tg - top) * 100 >= 0}
def fila(d):
    i = idx.get_loc(d); nx = E.index[E.index > d]
    if len(nx) < 3 or i < 1: return None
    c = E.loc[nx[:3], 'clase']
    return {'fecha': d, 'on': (c == 'on').any(), 'off': (c == 'off').any(),
            'on_lat': c.isin(['on', 'lateral alcista']).sum() >= 2, 'off_lat': c.isin(['off', 'lateral bajista']).sum() >= 2,
            'aj_sube': (ajr.get(d, np.nan) > 0) if not pd.isna(ajr.get(d, np.nan)) else np.nan,
            'clases': ' / '.join(E.loc[nx[:3], 'clase']), 'bolsa': 'bajista' if spx_p.iloc[i - 1] < ma_p.iloc[i - 1] else 'alcista',
            'cal': bool(calb.iloc[i]), 'causa': 'balance' if c10.iloc[i] >= 3 else 'cantidad'}
PER = {'A dic25-dic26': ('2025-12-01', '2026-12-31'), 'B 2019-nov25': ('2019-01-01', '2025-11-30')}
def medir(Z, C, col):
    Z = Z.dropna(subset=[col]); C = C.dropna(subset=[col])
    pools = {k: g[col].astype(float).values for k, g in C.groupby(['cal', 'bolsa'])}
    esp, dr = [], []
    for _, r in Z.iterrows():
        v = pools.get((r.cal, r.bolsa));
        if v is None or len(v) < 8: v = C[col].astype(float).values
        esp.append(v.mean()); dr.append(rng.choice(v, 10000))
    obs = Z[col].astype(float).mean() * 100; e = np.mean(esp) * 100; sim = np.mean(dr, axis=0) * 100
    p = (np.abs(sim - e) >= abs(obs - e) - 1e-9).mean(); k, n = Z[col].astype(float).sum(), len(Z)
    a, b = 20 * e / 100 + k, 20 * (1 - e / 100) + n - k
    return {'n': n, 'obs_%': round(obs), 'normal_%': round(e), 'dif': round(obs - e), 'p': round(p, 3), 'encogida_%': round(a / (a + b) * 100)}
res = {}; casos = []
for per, (a, b) in PER.items():
    ok = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b)) & ~idx.isin(list(fx))
    for nom, cnd in cond.items():
        cnd = cnd.fillna(False); d1 = cnd & ~cnd.shift(1, fill_value=False)
        Z = pd.DataFrame([r for r in (fila(d) for d in idx[(d1 & ok).values]) if r])
        C = pd.DataFrame([r for r in (fila(d) for d in idx[(~cnd & ok).values]) if r])
        if len(Z) < 3: res[f'{per} | {nom}'] = {'n': len(Z)}; continue
        o = {col: medir(Z, C, col) for col in ('on', 'off', 'on_lat', 'off_lat', 'aj_sube')}
        Zc = Z[Z.causa == 'cantidad']
        if len(Zc) >= 3: o['cantidad_on'] = medir(Zc, C, 'on'); o['cantidad_on_lat'] = medir(Zc, C, 'on_lat')
        res[f'{per} | {nom}'] = o
        if per.startswith('A'): casos += [dict(r, definicion=nom) for r in Z.to_dict('records')]
json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1)
pd.DataFrame(casos).to_csv('casos_regimen_nuevo.csv', index=False)
for k, v in res.items():
    print(k, {c: (x['n'], x['obs_%'], x['normal_%'], x['dif'], x['p']) for c, x in v.items() if isinstance(x, dict)} if 'on' in v else v)
