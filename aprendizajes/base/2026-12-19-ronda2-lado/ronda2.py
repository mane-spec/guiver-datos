"""Ronda 2 del lado on/off (PREREGISTRO_ronda2.md).
Uso: python3 -I ronda2.py <carpeta_datos> <salida.json> [reciente|largo] [ruta_btc.csv]
Reutiliza la construcción de variables y la evaluación de ../2026-12-19-lado-variables/lado_variables.py (modo víspera)."""
import sys, os, json
import numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS, SALIDA = sys.argv[1], sys.argv[2]
PERIODO = sys.argv[3] if len(sys.argv) > 3 else 'reciente'
BTC = sys.argv[4] if len(sys.argv) > 4 else os.path.join(AQUI, 'datos', 'btc_diario.csv')
src = open(os.path.join(AQUI, '..', '2026-12-19-lado-variables', 'lado_variables.py')).read()
src = src[:src.index('UMBRAL = ')]
sys.argv = ['lado_variables.py', DATOS, SALIDA, 'vispera'] + (['reciente'] if PERIODO == 'reciente' else [])
exec(compile(src, 'lado_variables.py', 'exec'))
from sklearn.ensemble import HistGradientBoostingClassifier

# ---------- F1 calendario ----------
idx = X.index
todos = pd.bdate_range('2006-01-01', '2026-12-31')
festivos = set(todos.difference(lab.index)[todos.difference(lab.index) <= lab.index.max()])
X['vispera_festivo'] = [int((d + pd.offsets.BDay(1)) in festivos) for d in idx]
fomc = sorted(cal.index[cal['fomc'] == 1])
def sem_fomc(d):
    i = np.searchsorted(np.array(fomc, dtype='datetime64[ns]'), np.datetime64(d + pd.Timedelta(days=1)), side='right') - 1
    if i < 0: return np.nan
    return int(((d - fomc[i]).days + 1) // 7)
X['fomc_sem_par'] = [(lambda s: np.nan if s != s else int(s % 2 == 0))(sem_fomc(d)) for d in idx]
def tercer_viernes(y, m):
    d = pd.Timestamp(y, m, 1); d += pd.Timedelta(days=(4 - d.weekday()) % 7); return d + pd.Timedelta(days=14)
tv = {(d.year, d.month): tercer_viernes(d.year, d.month) for d in idx}
X['opex_viernes'] = [int(d == tv[(d.year, d.month)] or (tv[(d.year, d.month)] in festivos and d == tv[(d.year, d.month)] - pd.Timedelta(days=1))) for d in idx]
X['opex_semana'] = [int(0 <= (tv[(d.year, d.month)] - d).days <= 4) for d in idx]
def vix_exp(y, m):  # miércoles 30 días antes del tercer viernes del mes siguiente
    y2, m2 = (y + (m == 12), 1 if m == 12 else m + 1); return tercer_viernes(y2, m2) - pd.Timedelta(days=30)
X['vix_vencimiento'] = [int(d == vix_exp(d.year, d.month)) for d in idx]
ultimos = set()
for (y, q), g in pd.Series(lab.index, index=lab.index).groupby([lab.index.year, lab.index.quarter]):
    ultimos |= set(g.iloc[-3:])
X['fin_trimestre'] = [int(d in ultimos) for d in idx]
X['mes'] = idx.month

# ---------- F2 estado no lineal de la cesta (hasta D-1) ----------
nota = lab['nota']; lado = np.sign(nota)
racha = []; r = 0; prev = 0
for v in lado.values:
    r = r + v if (v == prev and v != 0) else v; prev = v; racha.append(r)
racha = pd.Series(racha, index=lab.index).shift(1)
cum = nota.cumsum()
caida = (cum - cum.rolling(20).max()).shift(1)
ext = nota.shift(1).where(nota.shift(1).abs() >= 2, 0).pipe(np.sign)
s5 = nota.rolling(5).sum().shift(1)
tv60 = (nota.rolling(60).mean() / nota.rolling(60).std()).shift(1)
for k, s in (('racha', racha), ('caida_20d', caida), ('vispera_extrema', ext), ('nota_5d', s5), ('tendencia_vol_60d', tv60)):
    X[k] = s.reindex(idx).values

# ---------- F3 BTC ----------
X['btc_1d'] = np.nan; X['btc_finde'] = np.nan
if os.path.exists(BTC):
    b = pd.read_csv(BTC, parse_dates=['fecha']).set_index('fecha')['cierre'].sort_index()
    lb = np.log(b)
    # vela UTC del día fecha cierra a fecha+1 00:00 UTC, antes de la apertura europea de D=fecha+1
    r1 = lb.diff(); r1.index = r1.index + pd.Timedelta(days=1)
    X['btc_1d'] = r1.reindex(idx).values
    fin = []
    for d in idx:
        if d.weekday() == 0:
            v = lb.get(d - pd.Timedelta(days=1)); v0 = lb.get(d - pd.Timedelta(days=4))  # cierre domingo (lunes 00:00) − cierre jueves (viernes 00:00)
            fin.append(v - v0 if v is not None and v0 is not None else np.nan)
        else: fin.append(np.nan)
    X['btc_finde'] = fin
X['es_lunes'] = (idx.weekday == 0).astype(int)

NUEVAS_CONT = ['racha', 'caida_20d', 'nota_5d', 'tendencia_vol_60d', 'btc_1d']
NUEVAS_DUM = ['vispera_festivo', 'fomc_sem_par', 'opex_viernes', 'opex_semana', 'vix_vencimiento', 'fin_trimestre', 'vispera_extrema']
CONT += NUEVAS_CONT; DUM += NUEVAS_DUM
_dis_ant = diseño
def diseño(df, var, mu=None, sd=None):
    if var == 'mes':
        return np.stack([(df['mes'] == i).astype(float) for i in range(2, 13)], 1), None, None
    if var == 'vispera_extrema':
        return np.stack([(df[var] == 1).astype(float), (df[var] == -1).astype(float)], 1), None, None
    return _dis_ant(df, var, mu, sd)
_col_ant = columnas
def columnas(var):
    return ['mes'] if var == 'mes' else _col_ant(var)

UMBRAL = 0.05 / 15
res = {'periodo': PERIODO, 'modo': 'vispera', 'umbral_p': UMBRAL, 'individual': {}, 'descriptivo': {}}
def aprueba(e, u): return bool(e['p_unilateral'] < u and (e['mejora_hasta_2019'] or 0) > 0 and (e['mejora_desde_2020'] or 0) > 0 and e['acierto_modelo'] > e['acierto_constante'])
cand = NUEVAS_DUM + ['mes'] + NUEVAS_CONT
for v in cand:
    e = evaluar(adelante(v)); e['aprueba'] = aprueba(e, UMBRAL); res['individual'][v] = e
    print(f"{v:18s} mejora {e['mejora']:+.5f} p={e['p_unilateral']:.3f} m1={e['mejora_hasta_2019']} m2={e['mejora_desde_2020']} acc {e['acierto_modelo']:.3f}/{e['acierto_constante']:.3f} {'APRUEBA' if e['aprueba'] else ''}", flush=True)
# btc del fin de semana: solo lunes
L = X[X['es_lunes'] == 1].copy()
Xg = X; X = L; CONT.append('btc_finde'); HSEM = 1  # solo baja el mínimo de entrenamiento a 60 (hay ~50 lunes por año)
if L['btc_finde'].notna().sum() > 200:
    e = evaluar(adelante('btc_finde')); e['aprueba'] = aprueba(e, UMBRAL); res['individual']['btc_finde_lunes'] = e
    print('btc_finde_lunes', e['mejora'], e['p_unilateral'], e['acierto_modelo'], e['acierto_constante'], flush=True)
X = Xg; HSEM = 0
# descriptivo: % on ponderado por categoría (2012–2026)
Z = X[X['anio'] >= 2012]
for v in NUEVAS_DUM:
    g = {str(k): {'n': int(len(s)), 'pct_on': round(float(np.average(s['y'], weights=s['w'])), 3)} for k, s in Z.groupby(v)}
    res['descriptivo'][v] = g

# ---------- F4 gradient boosting con todo ----------
TODAS = [c for c in CONT if c != 'btc_finde'] + [c for c in DUM if c != 'vispera_extrema'] + ['dow', 'mes', 'vispera_extrema']
def adelante_gbm(cols):
    df = X; ini = max(DESDE, df['anio'].min() + (2 if RECIENTE else 3)); pred = []
    for Y in range(ini, 2027):
        tr = df[(df['anio'] < Y) & (df['anio'] >= Y - VENTANA)]; te = df[df['anio'] == Y]
        if len(te) == 0 or len(tr) < 400: continue
        m = HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.05, random_state=0)
        m.fit(tr[cols].astype(float), tr['y'], sample_weight=tr['w'])
        p = m.predict_proba(te[cols].astype(float))[:, 1]
        pred.append(pd.DataFrame({'p': p, 'const': np.average(tr['y'], weights=tr['w']), 'y': te['y'], 'w': te['w'],
                                  'sem': te['sem'], 'anio': Y, 'clase': te['clase']}, index=te.index))
    return pd.concat(pred)
e = evaluar(adelante_gbm(TODAS)); e['aprueba'] = aprueba(e, 0.05); e['variables'] = TODAS; res['gradient_boosting_todas'] = e
print('GBM todas', {k: e[k] for k in ('mejora', 'p_unilateral', 'mejora_hasta_2019', 'mejora_desde_2020', 'acierto_modelo', 'acierto_constante', 'acierto_dias_fuertes', 'aprueba')}, flush=True)
res['aprobadas'] = [v for v, e in res['individual'].items() if e['aprueba']] + (['gradient_boosting_todas'] if res['gradient_boosting_todas']['aprueba'] else [])
json.dump(res, open(SALIDA, 'w'), indent=1, ensure_ascii=False, default=str)
print('aprobadas:', res['aprobadas'])
