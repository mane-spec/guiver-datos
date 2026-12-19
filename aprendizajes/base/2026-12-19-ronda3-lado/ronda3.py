"""Ronda 3 del lado on/off (PREREGISTRO_ronda3.md). Uso: python3 -I ronda3.py <carpeta_datos> <salida.json> [reciente|largo] [gdelt.csv]"""
import sys, os, json
import numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS, SALIDA = sys.argv[1], sys.argv[2]; PERIODO = sys.argv[3] if len(sys.argv) > 3 else 'reciente'
GD = sys.argv[4] if len(sys.argv) > 4 else os.path.join(AQUI, 'datos', 'gdelt_timelinetone.csv')
src = open(os.path.join(AQUI, '..', '2026-12-19-lado-variables', 'lado_variables.py')).read()
src = src[:src.index('UMBRAL = ')]
sys.argv = ['lado_variables.py', DATOS, SALIDA, 'vispera'] + (['reciente'] if PERIODO == 'reciente' else [])
exec(compile(src, 'lado_variables.py', 'exec'))
idx = X.index
prev = pd.Series(lab.index, index=lab.index).shift(1).reindex(idx)  # D-1 hábil de la cesta
def cambio(s, log=False, esc=1.0):
    s = np.log(s) if log else s
    d = s.diff() * esc
    return np.array([asof(d, t) if t == t else np.nan for t in prev])
def nivel_cambio_ok(s, t):  # el valor de D-1 debe existir en D-1 (evita arrastrar un cambio viejo)
    return t in s.index
X['d_2y'] = cambio(S['dgs2'], esc=100); X['d_10y'] = cambio(S['dgs10'], esc=100)
X['d_curva'] = cambio(S['dgs10'] - S['dgs2'].reindex(S['dgs10'].index), esc=100)
X['d_dolar'] = cambio(S['usd']); X['d_petroleo'] = cambio(S['wti'].where(S['wti'] > 0).dropna(), log=True)
X['d_vix'] = cambio(S['vix'], log=True)
X['d_vix9d_vix'] = cambio((S['vix9d'] / S['vix'].reindex(S['vix9d'].index)).dropna())
X['salto_vix'] = (X['d_vix'] > np.log(1.15)).astype(float).where(X['d_vix'].notna())
X['d_rrp'] = cambio(S['rrp'].where(S['rrp'] > 0.5).dropna(), log=True)
X['d_baa'] = cambio(S['baa'], esc=100); X['d_gpr'] = cambio(S['gpr'])
X['div_fx_rv'] = (lab['forex'] - lab['rv']).shift(1).reindex(idx).values
X['credito_d1'] = lab['credito'].shift(1).reindex(idx).values
X['tono'] = np.nan
if os.path.exists(GD):
    g = pd.read_csv(GD); g['fecha'] = pd.to_datetime(g['fecha'].astype(str), format='%Y%m%d'); g = g.set_index('fecha')['valor'].sort_index()
    z = g.rolling(3).mean() - g.rolling(365, min_periods=200).mean()
    X['tono'] = [asof(z, t) if t == t and (t - z.dropna().index[z.dropna().index.searchsorted(t, side='right') - 1]).days <= 3 else np.nan for t in prev]
CONTN = ['d_2y', 'd_10y', 'd_curva', 'd_dolar', 'd_petroleo', 'd_vix', 'd_vix9d_vix', 'd_rrp', 'd_baa', 'd_gpr', 'div_fx_rv', 'credito_d1', 'tono']
CONT += CONTN; DUM += ['salto_vix']
# régimen: interacción nota de D-1 × contexto
REG = {'nota_x_vix': 'vix_pctl', 'nota_x_tipos': 'tipos_3m', 'nota_x_nq': 'nq_20d'}
_dis = diseño
def diseño(df, var, mu=None, sd=None):
    if var in REG:
        x = df[['nota_ultimo', REG[var]]].values.astype(float)
        if mu is None: mu, sd = x.mean(0), x.std(0) + 1e-12
        z = (x - mu) / sd; return np.column_stack([z, z[:, 0] * z[:, 1]]), mu, sd
    return _dis(df, var, mu, sd)
_col = columnas
def columnas(var): return ['nota_ultimo', REG[var]] if var in REG else _col(var)
UMBRAL = 0.05 / 17
res = {'periodo': PERIODO, 'umbral_p': UMBRAL, 'individual': {}, 'cobertura_tono': int(X['tono'].notna().sum())}
for v in CONTN[:-1] + ['salto_vix'] + list(REG) + (['tono'] if X['tono'].notna().sum() > 800 else []):
    try: e = evaluar(adelante(v))
    except ValueError as ex: res['individual'][v] = {'error': str(ex)}; continue
    e['aprueba'] = bool(e['p_unilateral'] < UMBRAL and (e['mejora_hasta_2019'] or 0) > 0 and (e['mejora_desde_2020'] or 0) > 0 and e['acierto_modelo'] > e['acierto_constante'])
    res['individual'][v] = e
    print(f"{v:14s} mejora {e['mejora']:+.5f} p={e['p_unilateral']:.3f} m1={e['mejora_hasta_2019']} m2={e['mejora_desde_2020']} acc {e['acierto_modelo']:.3f}/{e['acierto_constante']:.3f} n={e['dias']} {'APRUEBA' if e['aprueba'] else ''}", flush=True)
res['aprobadas'] = [v for v, e in res['individual'].items() if e.get('aprueba')]
json.dump(res, open(SALIDA, 'w'), indent=1, ensure_ascii=False, default=str); print('aprobadas:', res['aprobadas'])
