"""Anexo 4: descuento previo y canales (forex, rv, crédito, Nasdaq, funding) en IPC, empleo y FOMC, 2020–2026.
Uso: python3 -I ventanas_canales.py <carpeta_datos> <salida.json>"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
D = sys.argv[1].rstrip('/') + '/'; rng = np.random.default_rng(20261219)
lab = pd.read_csv(D + '2026-12-18-etiqueta-v2__dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
def fred(n):
    s = pd.read_csv(D + n); s.columns = ['fecha', 'v']; s['fecha'] = pd.to_datetime(s['fecha'])
    return pd.to_numeric(s['v'], errors='coerce').set_axis(s['fecha']).dropna().sort_index()
sp = (fred('2026-12-18-base-historica__datos__SOFR.csv') - fred('2026-12-18-base-historica__datos__IORB.csv')).dropna()
lab['funding'] = -sp.reindex(lab.index, method='ffill').diff().where(lab.index >= '2021-08-02')  # + = se relaja = on
b = pd.read_csv(D + 'biblioteca.csv', parse_dates=['fecha']).sort_values('fecha')
ev = b[b['fecha'].isin(lab.index)].copy().reset_index(drop=True); ev['anio'] = ev['fecha'].dt.year
pos = {d: i for i, d in enumerate(lab.index)}
CAN = {'forex': 'forex', 'rv': 'rv', 'credito': 'credito', 'nasdaq': 'nq_pct', 'funding': 'funding', 'cesta': 'nota'}
def ventana(col, d, a, z):
    i = pos[d]
    if a == 'lunes':  # desde el lunes de la semana del dato (tras la previsión del domingo)
        lunes = d - pd.Timedelta(days=d.weekday()); a = int(((lab.index >= lunes) & (lab.index < d)).sum()) * -1
        if a == 0 and z < 0: return np.nan
    if i + a < 0 or i + z >= len(lab): return np.nan
    x = lab[col].iloc[i + a:i + z + 1]
    return np.nan if x.isna().any() else x.sum()
for k, c in CAN.items():
    ev[f'{k}_pre'] = [ventana(c, d, 'lunes', -1) for d in ev['fecha']]
    ev[f'{k}_prelarga'] = [ventana(c, d, -10, -1) for d in ev['fecha']]
    ev[f'{k}_post'] = [ventana(c, d, 0, 2) for d in ev['fecha']]
    ev[f'{k}_todo'] = [ventana(c, d, 'lunes', 2) for d in ev['fecha']]
CTX = ['descontado', 'que_manda', 'macro_global', 'liquidez', 'riesgo_de_fondo']
def X_ctx(df):
    cols = {f't={t}': (df['tipo'] == t).astype(float) for t in ('nfp', 'fomc')}
    for c in CTX:
        for v in sorted(ev[c].dropna().unique())[1:]: cols[f'{c}={v}'] = (df[c] == v).astype(float)
    for t in ('nfp', 'fomc'):
        for v in sorted(ev['descontado'].dropna().unique()): cols[f'{t}×ciclo={v}'] = (df['tipo'] == t) * (df['descontado'] == v)
    return pd.DataFrame(cols, index=df.index).astype(float)
def X_pre(df, k):
    larga = k.endswith('@larga'); k = k.replace('@larga', ''); suf = 'prelarga' if larga else 'pre'
    cols = list(dict.fromkeys([f'{k}_{suf}', f'cesta_{suf}'])); return df[cols].copy()
def adelante(obj, feats):
    extra = [] if feats in (None, 'ctx') else [f"{feats.replace('@larga', '')}_{'prelarga' if feats.endswith('@larga') else 'pre'}"]
    df = ev.dropna(subset=[obj] + extra).copy()
    df = df[df[obj] != 0]; y = (df[obj] > 0).astype(int); out = []
    for Y in range(2020, 2027):
        tr = (df['anio'] < Y) & (df['anio'] >= Y - 6); te = df['anio'] == Y
        if te.sum() == 0 or tr.sum() < 40: continue
        if feats is None: p = np.full(te.sum(), y[tr].mean())
        else:
            Xa = X_ctx(df) if feats == 'ctx' else X_pre(df, feats)
            Xa = Xa.fillna(0)
            mu, sd = Xa[tr].mean(), Xa[tr].std() + 1e-9
            if feats != 'ctx': Xa = (Xa - mu) / sd
            m = LogisticRegression(C=0.3, max_iter=3000).fit(Xa[tr], y[tr]); p = m.predict_proba(Xa[te])[:, 1]
        out.append(pd.DataFrame({'p': p, 'y': y[te].values, 'anio': Y}, index=df.index[te]))
    return pd.concat(out) if out else None
def comparar(Pm, Pr):
    j = Pm.index.intersection(Pr.index); Pm, Pr = Pm.loc[j], Pr.loc[j]
    g = ((Pr['p'] - Pr['y']) ** 2 - (Pm['p'] - Pm['y']) ** 2).values
    boots = np.array([g[rng.integers(0, len(g), len(g))].mean() for _ in range(2000)]); m1 = (Pm['anio'] <= 2022).values
    r = {'n': int(len(g)), 'años': f"{Pm['anio'].min()}–{Pm['anio'].max()}", 'mejora': round(float(g.mean()), 4),
         'ic90': [round(float(np.percentile(boots, 5)), 4), round(float(np.percentile(boots, 95)), 4)], 'p': round(float((boots <= 0).mean()), 4),
         'mejora_mitad_1': round(float(g[m1].mean()), 4) if m1.any() else None, 'mejora_mitad_2': round(float(g[~m1].mean()), 4) if (~m1).any() else None,
         'acierto_modelo': round(float(((Pm['p'] > .5) == (Pm['y'] == 1)).mean()), 3), 'acierto_ref': round(float(((Pr['p'] > .5) == (Pr['y'] == 1)).mean()), 3)}
    r['aprueba'] = bool(r['p'] < 0.01 and (r['mejora_mitad_1'] or 0) > 0 and (r['mejora_mitad_2'] or 0) > 0)
    return r
def ref(obj):
    P0 = adelante(obj, None); P5 = P0.assign(p=0.5)
    return P0 if ((P0['p'] - P0['y']) ** 2).mean() <= 0.25 else P5
res = {'C1_contexto': {}, 'C2_previa_a_posterior': {}, 'C3_acuerdo_previa_posterior': {}}
for k in CAN:
    for w in ('todo', 'pre', 'post'):
        o = f'{k}_{w}'; res['C1_contexto'][o] = comparar(adelante(o, 'ctx'), ref(o))
    o = f'{k}_post'; res['C2_previa_a_posterior'][o] = comparar(adelante(o, k), ref(o))
    res['C2_previa_a_posterior'][o + ' (previa larga, secundaria)'] = comparar(adelante(o, k + '@larga'), ref(o))
    sub = ev[(ev['anio'] >= 2020)].dropna(subset=['cesta_pre', o]); sub = sub[(sub['cesta_pre'] != 0) & (sub[o] != 0)]
    res['C3_acuerdo_previa_posterior'][k] = {'n': int(len(sub)), 'misma_direccion_%': round(100 * float((np.sign(sub['cesta_pre']) == np.sign(sub[o])).mean()), 1)}
for s, d in res.items():
    print(s)
    for k, v in d.items(): print('  ', k, v)
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
