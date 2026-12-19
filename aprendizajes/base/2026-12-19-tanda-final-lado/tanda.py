"""Tanda final del lado (PREREGISTRO_tanda_final.md). Uso: python3 -I tanda.py <carpeta_datos> <salida.json>
P1, P2 y P3 con los datos de estudio-base (carpeta plana); P5 con datos/ de esta carpeta (FRED desde 1985)."""
import sys, os, json, math
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
D = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; AQUI = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261219)
def fred(p):
    s = pd.read_csv(p); s.columns = ['fecha', 'v']; s['fecha'] = pd.to_datetime(s['fecha']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('fecha')['v'].sort_index()
lab = pd.read_csv(D + '2026-12-18-etiqueta-v2__dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
lab = lab[(lab.index >= '2006-03-01') & (lab.index <= '2026-12-11')]

def logit_adelante(df, cols, ini, ventana=99, minimo=60):
    pred = []
    for Y in range(ini, 2027):
        tr = df[(df['anio'] < Y) & (df['anio'] >= Y - ventana)].dropna(subset=cols); te = df[df['anio'] == Y].dropna(subset=cols)
        if len(te) == 0 or len(tr) < minimo: continue
        mu, sd = tr[cols].mean(), tr[cols].std() + 1e-12
        m = LogisticRegression(C=1e4, max_iter=2000).fit((tr[cols] - mu) / sd, tr['y'])
        pred.append(pd.DataFrame({'p': m.predict_proba((te[cols] - mu) / sd)[:, 1], 'const': tr['y'].mean(), 'y': te['y'],
                                  'mov': te['mov'], 'bloque': te['bloque'], 'anio': Y}, index=te.index))
    return pd.concat(pred)

def evaluar(P, alfa, corte):
    bm = (P['p'] - P['y']) ** 2; bc = (P['const'] - P['y']) ** 2; b5 = (0.5 - P['y']) ** 2
    ref = bc if bc.mean() <= b5.mean() else b5
    gan = (ref - bm).values; pos = np.clip((P['p'] - P['const']) / 0.1, -1, 1); ret = (pos * P['mov']).values
    bl = P['bloque'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
    gs = np.array([gan[i].sum() for i in ix]); rs = np.array([ret[i].sum() for i in ix]); ns = np.array([len(i) for i in ix])
    bb = []; br = []
    for _ in range(2000):
        k = rng.integers(0, len(ub), len(ub)); bb.append(gs[k].sum() / ns[k].sum()); br.append(rs[k].sum() / ns[k].sum())
    bb, br = np.array(bb), np.array(br)
    m1 = P['anio'] <= corte; m2 = ~m1
    e = {'n': int(len(P)), 'años': f"{P['anio'].min()}–{P['anio'].max()}", 'referencia': 'constante' if ref is bc else '50/50',
         'mejora_brier': round(float(gan.mean()), 5), 'p_brier': round(float((bb <= 0).mean()), 4),
         'mejora_m1': round(float(gan[m1.values].mean()), 5), 'mejora_m2': round(float(gan[m2.values].mean()), 5),
         'esperanza_tamaño': round(float(ret.mean()), 4), 'p_tamaño': round(float((br <= 0).mean()), 4),
         'esperanza_m1': round(float(ret[m1.values].mean()), 4), 'esperanza_m2': round(float(ret[m2.values].mean()), 4),
         'siempre_on_esperanza': round(float(P['mov'].mean()), 4),
         'acierto': round(float(((P['p'] > .5) == (P['y'] == 1)).mean()), 4), 'acierto_constante': round(float(((P['const'] > .5) == (P['y'] == 1)).mean()), 4),
         'p_rango_5_95': [round(float(P['p'].quantile(.05)), 3), round(float(P['p'].quantile(.95)), 3)], 'alfa': alfa}
    e['aprueba'] = bool(e['p_brier'] < alfa and e['mejora_m1'] > 0 and e['mejora_m2'] > 0 and e['esperanza_m1'] > 0 and e['esperanza_m2'] > 0)
    return e

res = {}
# ---------- semanal: activos y objetivo ----------
DX = {k: fred(D + f'2026-12-18-cesta-fx__datos__{k}.csv') for k in ('DEXJPUS', 'DEXUSAL', 'DEXUSNZ', 'DEXUSEU', 'DEXCAUS', 'DEXSZUS')}
nq = fred(D + '2026-12-18-cesta-fx__datos__NASDAQCOM.csv')
def activos(DX, nq):
    A = pd.concat(DX, axis=1).dropna()
    act = pd.DataFrame({'audjpy': A.DEXUSAL * A.DEXJPUS, 'nzdjpy': A.DEXUSNZ * A.DEXJPUS, 'eurjpy': A.DEXUSEU * A.DEXJPUS,
                        'cadjpy': A.DEXJPUS / A.DEXCAUS, 'eurchf': A.DEXUSEU * A.DEXSZUS, 'usdjpy': A.DEXJPUS, 'audusd': A.DEXUSAL})
    return act.join(nq.rename('nasdaq'), how='inner')
ACT = activos(DX, nq)
semana = lab.index.to_period('W-FRI')
notas_sem = lab['nota'].groupby(semana).sum(); viernes = pd.Series(lab.index, index=lab.index).groupby(semana).max()
def objetivo_sem(H):
    fut = notas_sem[::-1].rolling(H).sum()[::-1].shift(-1)  # semanas siguientes
    return fut
vix = fred(D + '2026-12-18-datos-opciones-calendario__vix.csv')
rv = np.log(nq).diff().rolling(21).std() * math.sqrt(252) * 100
vrp = (vix ** 2 - rv.reindex(vix.index) ** 2).dropna()
vrp_pctl = vrp.rolling(252, min_periods=200).apply(lambda x: (x <= x[-1]).mean(), raw=True)
filas = []
for s, t in viernes.items():
    a = ACT[ACT.index <= t]
    if len(a) < 61: continue
    r = {'semana': s, 'fecha': t,
         'tsm20': float(np.sign(np.log(a.iloc[-1] / a.iloc[-21])).mean()), 'tsm60': float(np.sign(np.log(a.iloc[-1] / a.iloc[-61])).mean()),
         'vrp_pctl': vrp_pctl[vrp_pctl.index <= t].iloc[-1] if (vrp_pctl.index <= t).any() else np.nan}
    filas.append(r)
W = pd.DataFrame(filas).set_index('semana')
W['anio'] = W['fecha'].dt.year; W['bloque'] = (np.arange(len(W)) // 4).astype(str)
for prueba, cols, alfa in (('P1', ['tsm20', 'tsm60'], 0.0125 / 6), ('P3', ['vrp_pctl'], 0.0125 / 3)):
    for H in (1, 2, 3):
        for c in cols:
            Z = W.copy(); Z['mov'] = objetivo_sem(H).reindex(Z.index); Z = Z.dropna(subset=['mov']); Z = Z[Z['mov'] != 0]
            Z['y'] = (Z['mov'] > 0).astype(int)
            e = evaluar(logit_adelante(Z, [c], 2012), alfa, 2019); res[f'{prueba}_{c}_H{H}'] = e
            print(f"{prueba} {c} H{H}: brier {e['mejora_brier']:+.5f} p={e['p_brier']} m1 {e['mejora_m1']} m2 {e['mejora_m2']} | tamaño {e['esperanza_tamaño']:+.3f} (on {e['siempre_on_esperanza']:+.3f}) m1 {e['esperanza_m1']} m2 {e['esperanza_m2']} | acc {e['acierto']}/{e['acierto_constante']} {'APRUEBA' if e['aprueba'] else ''}", flush=True)

# ---------- P2 deriva tras el dato ----------
bib = pd.read_csv(D + 'biblioteca.csv', parse_dates=['fecha'])
bib = bib[bib['tipo'].isin(['nfp', 'cpi']) & (bib['fecha'] >= '2007-01-01')]
dias = lab.index; filas = []
for _, b in bib.iterrows():
    if b['fecha'] not in lab.index: continue
    k = dias.get_loc(b['fecha'])
    if k + 3 >= len(dias): continue
    mov = lab['nota'].iloc[k + 1:k + 4].sum()
    s = {'caliente': 1, 'frio': -1}.get(b['sorpresa'], 0)
    filas.append({'fecha': b['fecha'], 'tipo': b['tipo'], 'reac': lab['nota'].iloc[k], 'sorp': s, 'mov': mov})
E = pd.DataFrame(filas).set_index('fecha'); E = E[E['mov'] != 0]
E['y'] = (E['mov'] > 0).astype(int); E['anio'] = E.index.year; E['bloque'] = np.arange(len(E)).astype(str)
E['reac_x_sorp'] = E['reac'] * E['sorp']
for nombre, cols in (('P2_reaccion', ['reac']), ('P2_reaccion_x_sorpresa', ['reac', 'sorp', 'reac_x_sorp'])):
    e = evaluar(logit_adelante(E, cols, 2012, minimo=40), 0.0125 / 2, 2019); res[nombre] = e
    print(nombre, e, flush=True)
# descriptivo: ¿sigue o se da la vuelta? (2007–2026)
E['sigue'] = (np.sign(E['reac']) == np.sign(E['mov'])).astype(int)
res['P2_descriptivo'] = {f'{t}_{s}': {'n': int(len(g)), 'sigue_la_reaccion': round(float(g['sigue'].mean()), 3)} for (t, s), g in E.groupby(['tipo', 'sorp'])}
print(res['P2_descriptivo'])
json.dump(res, open(SAL, 'w'), indent=1, ensure_ascii=False, default=str)
