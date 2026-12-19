"""Prueba de variables para el lado on/off (preregistro PREREGISTRO_lado_variables.md).
Uso: python3 -I lado_variables.py <carpeta_datos> <salida.json> [viernes|vispera] [reciente]
  reciente (anexo 1): prueba 2020–2026, ventana móvil de 6 años, mitades 2020–22 / 2023–26, +GPR e IA."""
import sys, json, csv, math, datetime as dt
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
D = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; MODO = sys.argv[3] if len(sys.argv) > 3 else 'viernes'
RECIENTE = len(sys.argv) > 4 and sys.argv[4] == 'reciente'
SWING = len(sys.argv) > 5 and sys.argv[5] == 'swing'
HSEM = int(sys.argv[5][3:]) if len(sys.argv) > 5 and sys.argv[5].startswith('sem') else 0  # anexo 6
VENTANA = 6 if RECIENTE else 99; DESDE = 2020 if RECIENTE else 2012; CORTE_MITAD = 2022 if RECIENTE else 2019
rng = np.random.default_rng(20261219)

def fred(n, col=None):
    s = pd.read_csv(D + n); s.columns = ['fecha', 'v']
    s['fecha'] = pd.to_datetime(s['fecha']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('fecha')['v'].sort_index()

lab = pd.read_csv(D + '2026-12-18-etiqueta-v2__dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
lab = lab[(lab.index >= '2006-03-01') & (lab.index <= '2026-12-11')]
cal = pd.read_csv(D + '2026-12-18-datos-opciones-calendario__calendario.csv', parse_dates=['fecha']).set_index('fecha')

S = {}
S['dgs2'] = fred('2026-12-18-contexto__datos__DGS2.csv'); S['dgs10'] = fred('2026-12-18-contexto__datos__DGS10.csv')
S['walcl'] = fred('2026-12-18-contexto__datos__WALCL.csv')
S['tga'] = fred('2026-12-18-base-historica__datos__WTREGEN.csv'); S['rrp'] = fred('2026-12-18-base-historica__datos__RRPONTSYD.csv')
S['nfci'] = fred('2026-12-18-base-historica__datos__NFCI.csv'); S['stl'] = fred('2026-12-18-base-historica__datos__STLFSI4.csv')
S['baa'] = fred('2026-12-18-cesta-fx__datos__BAA10Y.csv'); S['wti'] = fred('2026-12-18-base-historica__datos__DCOILWTICO.csv')
S['nq'] = fred('2026-12-18-cesta-fx__datos__NASDAQCOM.csv')
S['vix'] = fred('2026-12-18-datos-opciones-calendario__vix.csv'); S['vix3m'] = fred('2026-12-18-datos-opciones-calendario__vix3m.csv')
S['vix9d'] = fred('2026-12-18-datos-opciones-calendario__vix9d.csv')
S['nq100'] = fred('2026-12-18-base-historica__datos__NASDAQ100.csv'); S['sp'] = fred('2026-12-18-base-historica__datos__SP500.csv')
_g = pd.read_csv(D + 'gpr_diario.csv', parse_dates=['fecha']).set_index('fecha').sort_index(); S['gpr'] = _g['GPRD_MA7'].dropna()
# dólar: media de log(USD por divisa) frente a EUR, JPY, GBP, CAD, CHF, AUD (sube = dólar fuerte)
fx = {}
for k, inv in (('DEXUSEU', 1), ('DEXJPUS', 0), ('DEXUSUK', 1), ('DEXCAUS', 0), ('DEXSZUS', 0), ('DEXUSAL', 1)):
    s = fred(f'2026-12-18-cesta-fx__datos__{k}.csv'); fx[k] = -np.log(s) if inv else np.log(s)
S['usd'] = pd.concat(fx, axis=1).dropna().mean(axis=1)
# liquidez neta semanal (miércoles): WALCL (mill.) − TGA (mill.) − RRP (miles de mill. → mill.)
rrp_w = S['rrp'].reindex(S['walcl'].index, method='ffill').fillna(0) * 1000
tga_w = S['tga'].reindex(S['walcl'].index, method='ffill')
S['liqneta'] = (S['walcl'] - tga_w - rrp_w).where(S['walcl'].index >= '2016-01-13').dropna()

def asof(s, t):
    i = s.index.searchsorted(t, side='right') - 1
    return s.iloc[i] if i >= 0 else np.nan
def hist(s, t, n):  # últimos n valores hasta t
    i = s.index.searchsorted(t, side='right'); return s.iloc[max(0, i - n):i]

dias = lab.index
semana = dias.to_period('W-SUN')
fin_mes = set(dias[:-1][dias[:-1].month != dias[1:].month]); ini_mes = set(dias[1:][dias[1:].month != dias[:-1].month])
filas = []
for k, d in enumerate(dias):
    if d < pd.Timestamp('2007-01-01'): continue
    if MODO == 'viernes':
        lunes = d - pd.Timedelta(days=d.weekday()); prev = dias[dias < lunes]
    else:
        prev = dias[dias < d]
    if len(prev) == 0: continue
    t = prev[-1]; tw = t - pd.Timedelta(days=7)  # series semanales con 1 semana de retraso
    r = {'fecha': d, 'nota': lab.at[d, 'nota'], 'clase': lab.at[d, 'clase']}
    g2 = hist(S['dgs2'], t, 64); r['tipos_3m'] = g2.iloc[-1] - g2.iloc[0] if len(g2) > 60 else np.nan
    r['curva'] = asof(S['dgs10'], t) - asof(S['dgs2'], t)
    w = hist(S['walcl'], tw, 5); r['fed_4s'] = math.log(w.iloc[-1] / w.iloc[0]) if len(w) == 5 else np.nan
    l = hist(S['liqneta'], tw, 5); r['liqneta_4s'] = math.log(l.iloc[-1] / l.iloc[0]) if len(l) == 5 else np.nan
    r['nfci'] = asof(S['nfci'], tw) if t >= pd.Timestamp('2016-01-20') else np.nan
    r['stlfsi'] = asof(S['stl'], tw) if t >= pd.Timestamp('2016-01-20') else np.nan
    b = hist(S['baa'], t, 252); r['credito_20d'] = b.iloc[-1] - b.iloc[-21] if len(b) > 21 else np.nan
    r['credito_pctl'] = (b <= b.iloc[-1]).mean() if len(b) > 200 else np.nan
    u = hist(S['usd'], t, 21); r['dolar_20d'] = u.iloc[-1] - u.iloc[0] if len(u) == 21 else np.nan
    o = hist(S['wti'], t, 21); r['petroleo_20d'] = math.log(o.iloc[-1] / o.iloc[0]) if len(o) == 21 and o.min() > 0 else np.nan
    v = hist(S['vix'], t, 252); r['vix_pctl'] = (v <= v.iloc[-1]).mean() if len(v) > 200 else np.nan
    v3 = asof(S['vix3m'], t); r['vix_term'] = v.iloc[-1] / v3 if t >= pd.Timestamp('2009-10-01') else np.nan
    r['vix9d_vix'] = asof(S['vix9d'], t) / v.iloc[-1] if t >= pd.Timestamp('2011-02-01') else np.nan
    q = hist(S['nq'], t, 200); r['nq_20d'] = math.log(q.iloc[-1] / q.iloc[-21]) if len(q) > 21 else np.nan
    r['nq_ma200'] = math.log(q.iloc[-1] / q.mean()) if len(q) == 200 else np.nan
    gg = hist(S['gpr'], t, 365); r['gpr_pctl'] = (gg <= gg.iloc[-1]).mean() if len(gg) > 300 and t >= pd.Timestamp('2007-01-01') else np.nan
    a1 = hist(S['nq100'], t, 21); a2 = hist(S['sp'], t, 21)
    r['ia_nq_sp_20d'] = math.log(a1.iloc[-1] / a1.iloc[0]) - math.log(a2.iloc[-1] / a2.iloc[0]) if len(a1) == 21 and len(a2) == 21 and t >= pd.Timestamp('2017-01-20') else np.nan
    sem_t = lab.loc[(lab.index > t - pd.Timedelta(days=t.weekday() + 1)) & (lab.index <= t), 'nota']
    r['nota_semana'] = sem_t.mean(); r['nota_ultimo'] = lab.at[t, 'nota']
    c = cal.loc[d] if d in cal.index else None
    for e in ('nfp', 'cpi', 'fomc'): r[e] = int(c[e]) if c is not None else 0
    r['fin_mes'] = int(d in fin_mes); r['ini_mes'] = int(d in ini_mes); r['dow'] = d.weekday()
    filas.append(r)
X = pd.DataFrame(filas).set_index('fecha')
if HSEM:  # anexo 6: una fila por semana (features del viernes), objetivo = suma de la nota de H semanas
    X['semana'] = X.index.to_period('W-SUN')
    notas = X.groupby('semana')['nota'].sum()
    tot = notas[::-1].rolling(HSEM).sum()[::-1]
    W = X.groupby('semana').head(1).copy()
    W['nota'] = W['semana'].map(tot); W['clase'] = 'semana'
    W = W.dropna(subset=['nota'])
    W['bloque'] = (W['semana'].map(lambda p: p.ordinal) // 4).astype(str)
    X = W
if SWING:  # anexo 3: signo de la suma de la nota D..D+2, peso 1
    n3 = lab['nota'][::-1].rolling(3).sum()[::-1]
    X['nota'] = n3.reindex(X.index); X = X.dropna(subset=['nota'])
X = X[X['nota'] != 0]
X['y'] = (X['nota'] > 0).astype(int)
X['w'] = 1.0 if (SWING or HSEM) else X['clase'].map({'on': 2, 'off': 2, 'lateral alcista': 1, 'lateral bajista': 1, 'plano': 0.5})
X['cat'] = ((X['nfp'] + X['cpi'] + X['fomc']) > 0).astype(int)
X['sem'] = X['bloque'] if HSEM else X.index.to_period('W-SUN').astype(str)
X['anio'] = X.index.year

CONT = ['tipos_3m', 'curva', 'fed_4s', 'liqneta_4s', 'nfci', 'stlfsi', 'credito_20d', 'credito_pctl', 'dolar_20d',
        'petroleo_20d', 'vix_pctl', 'vix_term', 'vix9d_vix', 'nq_20d', 'nq_ma200', 'nota_semana', 'nota_ultimo'] + (['gpr_pctl', 'ia_nq_sp_20d'] if RECIENTE else [])
DUM = ['nfp', 'cpi', 'fomc', 'fin_mes', 'ini_mes']
INTER = {'cat_x_tipos': 'tipos_3m', 'cat_x_tendencia': 'nq_20d', 'cat_x_vix': 'vix_pctl'}

def diseño(df, var, mu=None, sd=None):
    if isinstance(var, list):
        x = df[var].values.astype(float)
    elif var in CONT:
        x = df[[var]].values.astype(float)
    elif var in DUM:
        return df[[var]].values.astype(float), None, None
    elif var == 'dow':
        return np.stack([(df['dow'] == i).astype(float) for i in range(1, 5)], 1), None, None
    elif var in INTER:
        x = df[[INTER[var]]].values.astype(float)
    if mu is None: mu, sd = x.mean(0), x.std(0) + 1e-12
    z = (x - mu) / sd
    if not isinstance(var, list) and var in INTER:
        z = np.column_stack([z[:, 0], df['cat'].values, z[:, 0] * df['cat'].values])
    return z, mu, sd

def columnas(var):
    if isinstance(var, list): return var
    if var in INTER: return [INTER[var], 'cat']
    if var == 'dow': return ['dow']
    return [var]

def adelante(var, C=1e4, desde=None):
    desde = DESDE if desde is None else desde
    df = X.dropna(subset=columnas(var))
    ini = max(desde, df['anio'].min() + (2 if RECIENTE else 3))
    pred = []
    for Y in range(ini, 2027):
        tr = df[(df['anio'] < Y) & (df['anio'] >= Y - VENTANA)]; te = df[df['anio'] == Y]
        if len(te) == 0 or len(tr) < (60 if HSEM else 400): continue
        ztr, mu, sd = diseño(tr, var); zte, _, _ = diseño(te, var, mu, sd)
        m = LogisticRegression(C=C, max_iter=2000).fit(ztr, tr['y'], sample_weight=tr['w'])
        p = m.predict_proba(zte)[:, 1]
        const = np.average(tr['y'], weights=tr['w'])
        pred.append(pd.DataFrame({'p': p, 'const': const, 'y': te['y'], 'w': te['w'], 'sem': te['sem'],
                                  'anio': Y, 'clase': te['clase']}, index=te.index))
    return pd.concat(pred)

def evaluar(P):
    bm = (P['p'] - P['y']) ** 2; bc = (P['const'] - P['y']) ** 2; b5 = (0.5 - P['y']) ** 2
    def br(b, msk=None):
        m = P.index == P.index if msk is None else msk
        return np.average(b[m], weights=P['w'][m])
    ref_c, ref_5 = br(bc), br(b5)
    ref = bc if ref_c <= ref_5 else b5
    gan = (ref - bm) * P['w']
    sems = P['sem'].values; us = np.unique(sems)
    idx = {s: np.where(sems == s)[0] for s in us}
    gs = np.array([gan.values[idx[s]].sum() for s in us]); ws = np.array([P['w'].values[idx[s]].sum() for s in us])
    boots = []
    for _ in range(2000):
        k = rng.integers(0, len(us), len(us)); boots.append(gs[k].sum() / ws[k].sum())
    boots = np.array(boots)
    mitad1 = P['anio'] <= CORTE_MITAD; mitad2 = P['anio'] > CORTE_MITAD
    def mejora(msk): return float(np.average(ref[msk], weights=P['w'][msk]) - np.average(bm[msk], weights=P['w'][msk])) if msk.any() else None
    acc = np.average(((P['p'] > 0.5) == (P['y'] == 1)), weights=P['w'])
    accc = np.average(((P['const'] > 0.5) == (P['y'] == 1)), weights=P['w'])
    fu = P['clase'].isin(['on', 'off'])
    accf = float(np.mean((P['p'][fu] > 0.5) == (P['y'][fu] == 1))) if fu.any() else None
    sel = (P['p'] - P['const']).abs() >= 0.08
    conv = None
    if sel.sum() > 0:
        hit_m = ((P['p'] > .5) == (P['y'] == 1)).astype(float); hit_c = ((P['const'] > .5) == (P['y'] == 1)).astype(float)
        dif = (hit_m - hit_c)[sel]; ss = P['sem'][sel].values; uu = np.unique(ss)
        gd = np.array([dif.values[ss == u].sum() for u in uu]); nd = np.array([(ss == u).sum() for u in uu])
        bb = []
        for _ in range(2000):
            k = rng.integers(0, len(uu), len(uu)); bb.append(gd[k].sum() / nd[k].sum())
        conv = {'cobertura': round(float(sel.mean()), 3), 'dias': int(sel.sum()), 'acierto_modelo': round(float(hit_m[sel].mean()), 3),
                'acierto_constante': round(float(hit_c[sel].mean()), 3), 'p': round(float((np.array(bb) <= 0).mean()), 4)}
    return {'alta_conviccion': conv, 'dias': int(len(P)), 'años': f"{P['anio'].min()}–{P['anio'].max()}", 'brier_modelo': round(br(bm), 5),
            'brier_constante': round(ref_c, 5), 'brier_50_50': round(ref_5, 5), 'referencia': 'constante' if ref_c <= ref_5 else '50/50',
            'mejora': round(float(gs.sum() / ws.sum()), 5), 'ic90': [round(float(np.percentile(boots, 5)), 5), round(float(np.percentile(boots, 95)), 5)],
            'p_unilateral': round(float((boots <= 0).mean()), 4),
            'mejora_hasta_2019': None if mejora(mitad1) is None else round(mejora(mitad1), 5),
            'mejora_desde_2020': None if mejora(mitad2) is None else round(mejora(mitad2), 5),
            'acierto_modelo': round(float(acc), 4), 'acierto_constante': round(float(accc), 4),
            'acierto_dias_fuertes': None if accf is None else round(accf, 4), 'p_media': round(float(P['p'].mean()), 3),
            'p_rango_5_95': [round(float(P['p'].quantile(.05)), 3), round(float(P['p'].quantile(.95)), 3)]}

UMBRAL = 0.05 / (28 if RECIENTE else 26)
res = {'horizonte_semanas': HSEM, 'swing_D_D2': SWING, 'modo': MODO, 'reciente': RECIENTE, 'ventana_años': VENTANA, 'umbral_p': UMBRAL, 'frecuencia_on_ponderada_2007_2026': round(float(np.average(X['y'], weights=X['w'])), 4), 'individual': {}}
cand = CONT if HSEM else CONT + DUM + ['dow'] + list(INTER)
for v in cand:
    e = evaluar(adelante(v))
    e = {k.replace('hasta_2019', 'mitad_1').replace('desde_2020', 'mitad_2'): x for k, x in e.items()}
    e['aprueba'] = bool(e['p_unilateral'] < UMBRAL and (e['mejora_mitad_1'] or 0) > 0 and (e['mejora_mitad_2'] or 0) > 0 and e['acierto_modelo'] > e['acierto_constante'])
    res['individual'][v] = e
    print(f"{v:16s} mejora {e['mejora']:+.5f} p={e['p_unilateral']:.3f} m1={e['mejora_mitad_1']} m2={e['mejora_mitad_2']} acc {e['acierto_modelo']:.3f}/{e['acierto_constante']:.3f} fuertes {e['acierto_dias_fuertes']} {'APRUEBA' if e['aprueba'] else ''}", flush=True)
ok = [v for v, e in res['individual'].items() if e['aprueba']]
res['aprobadas'] = ok
# control: todas las continuas de historia larga juntas (L2 C=0,1) + catalizadores
larga = [v for v in CONT if v not in ('liqneta_4s', 'nfci', 'stlfsi', 'petroleo_20d', 'vix9d_vix', 'vix_term', 'gpr_pctl', 'ia_nq_sp_20d')]
DUMc = [] if HSEM else DUM
res['control_todas_largas'] = evaluar(adelante(larga + DUMc, C=0.1)); res['control_todas_largas']['variables'] = larga + DUMc
corta = CONT + DUMc
res['control_todas_desde_2016'] = evaluar(adelante(corta, C=0.1)); res['control_todas_desde_2016']['variables'] = corta
if ok:
    cols = [c for v in ok for c in columnas(v) if c not in ('dow',)]
    res['combinacion'] = evaluar(adelante(sorted(set(cols)), C=0.1))
print(json.dumps({k: v for k, v in res.items() if k != 'individual'}, indent=1, ensure_ascii=False))
json.dump(res, open(SAL, 'w'), indent=1, ensure_ascii=False)
