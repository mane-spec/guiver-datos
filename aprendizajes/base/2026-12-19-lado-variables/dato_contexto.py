"""Anexos 2 y 3: ¿el contexto cambia el lado del día de IPC y empleo? B1 antes del dato, B2 con la sorpresa conocida.
Uso: python3 -I dato_contexto.py <carpeta_datos> <salida.json>"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
D = sys.argv[1].rstrip('/') + '/'; rng = np.random.default_rng(20261219)
lab = pd.read_csv(D + '2026-12-18-etiqueta-v2__dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
b = pd.read_csv(D + 'biblioteca.csv', parse_dates=['fecha']).sort_values('fecha')
iv = pd.read_csv(D + 'biblioteca_iv.csv', parse_dates=['fecha']).sort_values('fecha')
SG = {'caliente': 1, 'frio': -1, 'en_linea': 0}
b['s'] = b['sorpresa'].map(SG).fillna(0)
ism = iv[iv['tipo'] == 'ism'].assign(s=lambda x: x['sorpresa'].map(SG).fillna(0))
ev = b[b['tipo'].isin(['cpi', 'nfp'])].copy()
def ultimo(df, t, antes):
    x = df[df['fecha'] < antes]; return x['s'].iloc[-1] if len(x) else 0
ev['otro_s'] = [ultimo(b[b['tipo'] == ('nfp' if t == 'cpi' else 'cpi')], t, f) for t, f in zip(ev['tipo'], ev['fecha'])]
ev['ism_s'] = [ultimo(ism, None, f) for f in ev['fecha']]
# objetivos: cesta del día, bolsa del día, dólar del día (fx_USD > 0 = dólar fuerte), y swing D..D+2
idx = {d: i for i, d in enumerate(lab.index)}
def suma(col, d, n=3, signo=1):
    if d not in idx or idx[d] + n > len(lab): return np.nan
    return signo * lab[col].iloc[idx[d]:idx[d] + n].sum()
ev['y_cesta'] = [lab['nota'].get(d, np.nan) for d in ev['fecha']]
ev['y_bolsa'] = [lab['rv'].get(d, np.nan) for d in ev['fecha']]
ev['y_dolar'] = ev['fx_USD']
ev['y_cesta_swing'] = [suma('nota', d) for d in ev['fecha']]
ev['y_bolsa_swing'] = [suma('rv', d) for d in ev['fecha']]
ev['y_dolar_swing'] = [suma('forex', d, signo=-1) for d in ev['fecha']]
ev['anio'] = ev['fecha'].dt.year
CTX = ['descontado', 'que_manda', 'macro_global', 'liquidez', 'riesgo_de_fondo']
def X_de(df, conj):
    cols = {}
    cols['nfp'] = (df['tipo'] == 'nfp').astype(float)
    if conj in ('B1', 'B2ctx'):
        for c in CTX:
            for v in sorted(ev[c].dropna().unique())[1:]:
                cols[f'{c}={v}'] = (df[c] == v).astype(float) * np.where(df['tipo'] == 'nfp', 1, -1) if False else (df[c] == v).astype(float)
        cols['otro_s'] = df['otro_s']; cols['ism_s'] = df['ism_s']
        for c in ('descontado', 'que_manda'):  # el ciclo y qué manda cambian el signo de lo que se espera
            for v in sorted(ev[c].dropna().unique()):
                cols[f'nfp×{c}={v}'] = cols['nfp'] * (df[c] == v)
    if conj in ('B2sola', 'B2ctx'):
        for t in ('cpi', 'nfp'):
            m = (df['tipo'] == t).astype(float); cols[f's×{t}'] = df['s'] * m
    if conj == 'B2ctx':
        for t in ('cpi', 'nfp'):
            m = (df['tipo'] == t).astype(float)
            for c in ('descontado', 'que_manda', 'macro_global'):
                for v in sorted(ev[c].dropna().unique()):
                    cols[f's×{t}×{c}={v}'] = df['s'] * m * (df[c] == v)
            cols[f's×{t}×otro'] = df['s'] * m * df['otro_s']; cols[f's×{t}×ism'] = df['s'] * m * df['ism_s']
    return pd.DataFrame(cols, index=df.index).astype(float)
def adelante(obj, conj, C=0.3):
    df = ev.dropna(subset=[obj]); df = df[df[obj] != 0]; y = (df[obj] > 0).astype(int)
    out = []
    for Y in range(2020, 2027):
        tr = (df['anio'] < Y) & (df['anio'] >= Y - 6); te = df['anio'] == Y
        if te.sum() == 0: continue
        if conj == 'const':
            p = np.full(te.sum(), y[tr].mean())
        else:
            Xa = X_de(df, conj); m = LogisticRegression(C=C, max_iter=3000).fit(Xa[tr], y[tr]); p = m.predict_proba(Xa[te])[:, 1]
        out.append(pd.DataFrame({'p': p, 'y': y[te].values, 'anio': Y}, index=df.index[te]))
    return pd.concat(out)
def comparar(Pm, Pr):
    bm = (Pm['p'] - Pm['y']) ** 2; br = (Pr['p'] - Pr['y']) ** 2; g = (br - bm).values
    boots = np.array([g[rng.integers(0, len(g), len(g))].mean() for _ in range(2000)])
    m1 = Pm['anio'] <= 2022
    return {'n': int(len(g)), 'brier_modelo': round(float(bm.mean()), 4), 'brier_ref': round(float(br.mean()), 4),
            'mejora': round(float(g.mean()), 4), 'ic90': [round(float(np.percentile(boots, 5)), 4), round(float(np.percentile(boots, 95)), 4)],
            'p': round(float((boots <= 0).mean()), 4), 'mejora_2020_22': round(float(g[m1.values].mean()), 4), 'mejora_2023_26': round(float(g[~m1.values].mean()), 4),
            'acierto_modelo': round(float(((Pm['p'] > .5) == (Pm['y'] == 1)).mean()), 3), 'acierto_ref': round(float(((Pr['p'] > .5) == (Pr['y'] == 1)).mean()), 3)}
res = {}
for obj in ('y_cesta', 'y_bolsa', 'y_dolar', 'y_cesta_swing', 'y_bolsa_swing', 'y_dolar_swing'):
    P0 = adelante(obj, 'const'); P5 = P0.assign(p=0.5)
    ref = P0 if ((P0['p'] - P0['y']) ** 2).mean() <= 0.25 else P5
    r1 = comparar(adelante(obj, 'B1'), ref); Ps = adelante(obj, 'B2sola'); r2s = comparar(Ps, ref); r2c = comparar(adelante(obj, 'B2ctx'), Ps)
    for r in (r1, r2c): r['aprueba'] = bool(r['p'] < 0.05 and r['mejora_2020_22'] > 0 and r['mejora_2023_26'] > 0)
    res[obj] = {'B1_antes_del_dato_vs_referencia': r1, 'B2_sorpresa_sola_vs_referencia': r2s, 'B2_sorpresa_x_contexto_vs_sorpresa_sola': r2c}
    print(obj); [print('  ', k, v) for k, v in res[obj].items()]
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
