"""Anexo: cruces de riesgo frente a cruces flojos tras la tensión real. Uso: python3 -I cruces.py <aprendizajes/base>"""
import sys, json, numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'; rng = np.random.default_rng(38)
def f(n):
    s = pd.read_csv(B + '2026-12-18-cesta-fx/datos/' + n + '.csv'); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f'])
    return pd.to_numeric(s.set_index('f')['v'], errors='coerce').dropna()
au, nz, uk, jp = f('DEXUSAL'), f('DEXUSNZ'), f('DEXUSUK'), f('DEXJPUS')
X = pd.DataFrame({'AUDJPY': au * jp, 'NZDJPY': nz * jp, 'GBPAUD': uk / au, 'AUDNZD': au / nz}).dropna()
R = (X.shift(-3) / X - 1) * 100
T = pd.read_csv('casos.csv', parse_dates=['fecha'])
exec(open(B + '2026-12-21-riesgo-transmision/riesgo.py').read().split("T = pd.DataFrame")[0].split("rng = np.random")[0])  # idx, sp, cal, fx
C = pd.DataFrame({'fecha': [d for d in idx[(sp < 0).values] if d >= pd.Timestamp('2018-04-03') and d not in fx]})
spx_r = fred('2026-12-18-base-historica/datos/SP500.csv'); ma = spx_r.rolling(200).mean()
def ctx(d):
    s = spx_r[spx_r.index < d]; m = ma[ma.index < d]
    return ('bajista' if s.iloc[-1] < m.iloc[-1] else 'alcista', bool(pd.Series(cal.values, index=idx).get(d, False)))
C['bolsa'], C['cal'] = zip(*[ctx(d) for d in C.fecha])
def val(df):
    r = R.reindex(df.fecha.values); r.index = df.index; return r
out = {}
for nombre, Z in (('todos', T), ('cantidad', T[T.causa == 'cantidad']), ('balance', T[T.causa != 'cantidad']), ('desde dic-2025', T[T.regimen == 'desde dic-2025'])):
    rz = val(Z).dropna(); Z2 = Z.loc[rz.index]; rc = val(C)
    pools = {k: rc.loc[g.index].dropna() for k, g in C.groupby(['bolsa', 'cal'])}
    o = {'n': len(rz)}
    for c in X.columns:
        obs = (rz[c] > 0).mean() * 100; esp, dr = [], []
        for i, r in Z2.iterrows():
            v = (pools[(r.bolsa, r.cal)][c] > 0).values; esp.append(v.mean()); dr.append(rng.choice(v, 10000))
        e = np.mean(esp) * 100; sim = np.mean(dr, axis=0) * 100; p = (np.abs(sim - e) >= abs(obs - e) - 1e-9).mean()
        mit = {m: round(((rz[c][Z2.mitad == m] > 0).mean() - np.mean(esp)) * 100) for m in ('2018-21', '2022-26') if (Z2.mitad == m).sum() >= 5}
        o[c] = {'sube_%': round(obs), 'normal_%': round(e), 'dif': round(obs - e), 'p': round(p, 3), 'por_mitad': mit,
                'mediana_%': round(rz[c].median(), 2), 'mediana_normal_%': round(rc[c].median(), 2)}
    absr = (rz[['AUDJPY', 'NZDJPY']].abs().mean(axis=1) / rz[['GBPAUD', 'AUDNZD']].abs().mean(axis=1)).median()
    absc = (rc[['AUDJPY', 'NZDJPY']].abs().mean(axis=1) / rc[['GBPAUD', 'AUDNZD']].abs().mean(axis=1)).median()
    o['cociente_mov_riesgo/flojo'] = {'senal': round(absr, 2), 'normal': round(absc, 2)}
    out[nombre] = o
json.dump(out, open('cruces.json', 'w'), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(k, v['n'], {c: (v[c]['sube_%'], v[c]['normal_%'], v[c]['p'], v[c]['por_mitad'], v[c]['mediana_%']) for c in X.columns}, v['cociente_mov_riesgo/flojo'])
