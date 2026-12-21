"""Anexo 2: reservas y control por tipos. Uso: python3 -I anexo2.py <aprendizajes/base>"""
import sys, json, numpy as np, pandas as pd
exec(open('regimen.py').read().split("PER = {")[0])
w = pd.read_csv(B + '2026-12-19-funding-tension/datos/fred_WRESBAL.csv', parse_dates=['fecha']).set_index('fecha')['valor'] / 1e6
c10_5 = (d10.ffill() - d10.ffill().shift(5)) * 100
ok = (idx >= pd.Timestamp('2025-12-01')) & ~idx.isin(list(fx)); cnd = cond['T0 SOFR>=IORB'].fillna(False); d1 = cnd & ~cnd.shift(1, fill_value=False)
def add(df):
    df['res'] = [w[w.index <= d].iloc[-1] for d in df.fecha]; df['res4'] = [w[w.index <= d].iloc[-1] - w[w.index <= d].iloc[-5] for d in df.fecha]
    df['t1'] = [bool(c10.get(d, 0) >= 3) for d in df.fecha]; df['t5'] = [bool(c10_5.get(d, 0) >= 10) for d in df.fecha]; return df
Z = add(pd.DataFrame([r for r in (fila(d) for d in idx[(d1 & ok).values]) if r]))
C = add(pd.DataFrame([r for r in (fila(d) for d in idx[(~cnd & ok).values]) if r]))
out = {'reservas_mediana_bn': round(Z.res.median()), 'reservas_rango_bn': [round(Z.res.min()), round(Z.res.max())]}
m = C.res.median()
for nom, s in (('reservas bajas', Z.res <= m), ('reservas altas', Z.res > m), ('reservas bajando 4s', Z.res4 < 0), ('reservas subiendo 4s', Z.res4 >= 0)):
    zc = Z[s]; cc = C[(C.res <= m) if 'bajas' in nom else (C.res > m) if 'altas' in nom else (C.res4 < 0) if 'bajando' in nom else (C.res4 >= 0)]
    out[nom] = {'n': int(len(zc)), 'off_lat_%': round(zc.off_lat.mean() * 100), 'normal_%': round(cc.off_lat.mean() * 100)}
def emp(keys):
    pools = {k: g.off_lat.astype(float).values for k, g in C.groupby(keys)}; esp, dr = [], []
    for _, r in Z.iterrows():
        v = pools.get(tuple(r[k] for k in keys))
        if v is None or len(v) < 8: v = C.off_lat.astype(float).values
        esp.append(v.mean()); dr.append(rng.choice(v, 10000))
    obs = Z.off_lat.mean() * 100; e = np.mean(esp) * 100; sim = np.mean(dr, axis=0) * 100
    return {'obs_%': round(obs), 'normal_%': round(e), 'dif': round(obs - e), 'p': round((np.abs(sim - e) >= abs(obs - e) - 1e-9).mean(), 3)}
out['control cal+bolsa+10a dia'] = emp(['cal', 'bolsa', 't1']); out['control cal+bolsa+10a 5 sesiones'] = emp(['cal', 'bolsa', 't5'])
out['casos con 10a subiendo 5s'] = {'n': int(Z.t5.sum()), 'off_lat_%': round(Z[Z.t5].off_lat.mean() * 100) if Z.t5.any() else None,
                                   'sin': round(Z[~Z.t5].off_lat.mean() * 100)}
json.dump(out, open('anexo2.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
