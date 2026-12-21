"""Pista «previsto + ≥2 capas» en todos los canales de la cesta y en la etiqueta v2.1.
Uso: python3 -I canales.py <aprendizajes/base> <todos_dias.csv de la ventana cierre D→D+2>
Signo: + = risk-on en cada canal (crédito, MOVE, dólar y 10 años bajando se cuentan al revés)."""
import sys, json, numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'; rng = np.random.default_rng(36)
F = pd.read_csv(sys.argv[2], index_col=0, parse_dates=True); idx = F.index
def fred(p):
    s = pd.read_csv(B + p); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('f')['v'].sort_index()
lv = lambda p: fred('2026-12-18-base-historica/datos/' + p + '.csv')
todo = pd.date_range(idx.min(), idx.max() + pd.Timedelta(days=10), freq='B')
def ser(x): return x.reindex(todo).ffill()
def pos(x): return x.reindex(idx.union(todo)).ffill()
mv = pd.read_csv(B + '2026-12-21-tension-prevista-capas/datos/move_diario_2021.csv', parse_dates=['fecha']).set_index('fecha')['move']
ret = lambda x: lambda a, b: (x.shift(-b) / x.shift(-a) - 1) * 100
dif = lambda x: lambda a, b: (x.shift(-b) - x.shift(-a)) * 100
C = {
 'bolsa_S&P': (ret(ser(lv('SP500'))), 1), 'bolsa_Nasdaq100': (ret(ser(lv('NASDAQ100'))), 1),
 'credito_HY_OAS': (dif(ser(lv('BAMLH0A0HYM2'))), -1), 'MOVE': (ret(ser(mv)), -1),
 'dolar_amplio': (ret(ser(lv('DTWEXBGS'))), -1), 'carry_AUDJPY': (ret(ser(lv('DEXUSAL') * lv('DEXJPUS'))), 1),
 'refugio_10a(tipo)': (dif(ser(lv('DGS10'))), 1), 'VIX': (ret(ser(lv('VIXCLS'))), -1), 'petroleo_WTI': (ret(ser(lv('DCOILWTICO'))), 1)}
# etiqueta v2.1: suma de la nota de los 2 días siguientes a D
E = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha')
nota = E['nota']; cls = E['clase']
def sig(series_fn, s):
    v = series_fn(0, 2); return (v * s).reindex(idx)
X = pd.DataFrame({k: sig(f, s) for k, (f, s) in C.items()}, index=idx)
nd = [nota.index[nota.index > d][:2] for d in idx]
X['etiqueta_v21(nota D+1..D+2)'] = [nota.loc[n].sum() if len(n) == 2 else np.nan for n in nd]
lado = lambda c: 1 if c in ('on', 'lateral alcista') else (-1 if c in ('off', 'lateral bajista') else 0)
X['etiqueta_v21_off_en_D+1/D+2'] = [(-1.0 if any(cls.loc[n].isin(['off'])) else 1.0) if len(n) == 2 else np.nan for n in nd]
S = F.prev & (F.ncap >= 2); N = ~F.prev
out = {}
for c in X.columns:
    x = X[c]; xs, xn = x[S].dropna(), x[N].dropna()
    if len(xs) < 10: continue
    obs = (xs > 0).mean() * 100; e = (xn > 0).mean() * 100
    sim = np.array([(rng.choice(xn.values, len(xs)) > 0).mean() for _ in range(10000)]) * 100
    p = (np.abs(sim - e) >= abs(obs - e) - 1e-9).mean()
    mit = {}
    for m in ('2018-21', '2022-26'):
        a, b = x[S & (F.mitad == m)].dropna(), x[N & (F.mitad == m)].dropna()
        if len(a) >= 5: mit[m] = round(((a > 0).mean() - (b > 0).mean()) * 100)
    out[c] = {'n': len(xs), 'lado_on_%': round(obs), 'normal_%': round(e), 'dif': round(obs - e), 'p': round(p, 3), 'dif_por_mitad': mit,
              'mediana_senal': round(xs.median(), 2), 'mediana_normal': round(xn.median(), 2)}
json.dump(out, open('canales.json', 'w'), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v)
