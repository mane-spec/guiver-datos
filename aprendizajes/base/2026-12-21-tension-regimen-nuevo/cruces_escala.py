"""Anexo 3: escala de riesgo de los cruces y su dirección tras la tensión. Uso: python3 -I cruces_escala.py <aprendizajes/base>"""
import sys, json, numpy as np, pandas as pd
exec(open('regimen.py').read().split("PER = {")[0])
usd = {k: fx_(v) for k, v in (('AUD', 'DEXUSAL'), ('NZD', 'DEXUSNZ'), ('GBP', 'DEXUSUK'), ('EUR', 'DEXUSEU'))}  # USD por unidad
for k, v in (('JPY', 'DEXJPUS'), ('CAD', 'DEXCAUS'), ('CHF', 'DEXSZUS')): usd[k] = 1 / fx_(v)
usd['USD'] = usd['AUD'] * 0 + 1
P = pd.DataFrame(usd).dropna()
pares = ['AUDJPY', 'NZDJPY', 'CADJPY', 'GBPJPY', 'EURJPY', 'AUDUSD', 'NZDUSD', 'AUDCHF', 'GBPAUD', 'EURAUD', 'AUDNZD', 'EURGBP', 'GBPCAD', 'EURCHF', 'USDCAD', 'USDJPY', 'GBPUSD', 'EURUSD']
X = pd.DataFrame({p: P[p[:3]] / P[p[3:]] for p in pares})
wk = X.resample('W-FRI').last().pct_change(); sw = spx_r.resample('W-FRI').last().pct_change()
J = wk.join(sw.rename('S'), how='inner').loc['2019-01-01':'2025-11-30'].dropna()
beta = {p: float(np.cov(J[p], J['S'])[0, 1] / J['S'].var()) for p in pares}
esc = sorted(beta, key=lambda p: -abs(beta[p]))
R3 = (X.shift(-3) / X - 1) * 100
cnd = cond['T0 SOFR>=IORB'].fillna(False); d1 = cnd & ~cnd.shift(1, fill_value=False)
spx_p2 = spx_p
def ctx(d):
    i = idx.get_loc(d); return (bool(calb.iloc[i]), 'bajista' if spx_p.iloc[i - 1] < ma_p.iloc[i - 1] else 'alcista')
out = {'escala': [{p: round(beta[p], 2)} for p in esc]}
flojos = esc[-6:]
for per, (a, b) in {'A dic25-dic26': ('2025-12-01', '2026-12-31'), 'B 2019-nov25': ('2019-01-01', '2025-11-30')}.items():
    ok = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b)) & ~idx.isin(list(fx))
    Zd = [d for d in idx[(d1 & ok).values] if d in R3.index]; Cd = [d for d in idx[(~cnd & ok).values] if d in R3.index]
    zc = [ctx(d) for d in Zd]; cc = pd.Series([ctx(d) for d in Cd], index=Cd)
    o = {}
    for p in esc:
        s = -np.sign(beta[p])  # + = sentido off
        z = (R3.loc[Zd, p] * s).values; c = (R3.loc[Cd, p] * s)
        e = np.nanmean([ (c[cc == k] > 0).mean() for k in zc]) * 100
        o[p] = {'beta': round(beta[p], 2), 'sentido_off_%': round(np.nanmean(z > 0) * 100), 'normal_%': round(e), 'mediana_off_%': round(np.nanmedian(z), 2)}
    # grupo flojo agregado (media de los 6 flojos, en sentido off)
    zf = (R3.loc[Zd, flojos] * -np.sign([beta[p] for p in flojos])).mean(axis=1); cf = (R3.loc[Cd, flojos] * -np.sign([beta[p] for p in flojos])).mean(axis=1)
    pools = {k: (cf[cc == k] > 0).values for k in set(zc)}; esp = [pools[k].mean() for k in zc]
    sim = np.mean([rng.choice(pools[k], 10000) for k in zc], axis=0) * 100; obs = (zf > 0).mean() * 100; e = np.mean(esp) * 100
    o['GRUPO FLOJO ' + '+'.join(flojos)] = {'n': len(Zd), 'sentido_off_%': round(obs), 'normal_%': round(e), 'p': round((np.abs(sim - e) >= abs(obs - e) - 1e-9).mean(), 3), 'mediana_off_%': round(zf.median(), 3)}
    out[per] = o
json.dump(out, open('cruces_escala.json', 'w'), ensure_ascii=False, indent=1)
print(out['escala'])
for per in ('A dic25-dic26', 'B 2019-nov25'):
    print(per); [print(' ', k, v) for k, v in out[per].items()]
