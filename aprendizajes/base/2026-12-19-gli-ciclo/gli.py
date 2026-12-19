"""GLI y ciclo de liquidez (PREREGISTRO_gli.md). Uso: python3 -I gli.py <carpeta_datos_estudio> <salida.json>"""
import sys, os, json
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
D = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]; AQUI = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261219)
def fred(s):
    x = pd.read_csv(f'{AQUI}/datos/{s}.csv'); x.columns = ['f', 'v']; x['f'] = pd.to_datetime(x['f']); x['v'] = pd.to_numeric(x['v'], errors='coerce')
    return x.dropna().set_index('f')['v'].sort_index()
F = {s: fred(s) for s in ('WALCL', 'WTREGEN', 'RRPONTSYD', 'ECBASSETSW', 'JPNASSETS', 'DEXUSEU', 'DEXJPUS')}
sem = F['WALCL'].index  # miércoles
af = lambda s: s.reindex(sem.union(s.index)).ffill().reindex(sem)
fed = F['WALCL'] - af(F['WTREGEN']) - af(F['RRPONTSYD']).fillna(0) * 1000           # millones de USD
ecb = af(F['ECBASSETSW']) * af(F['DEXUSEU'])                                       # millones de EUR → USD
boj = af(F['JPNASSETS']) * 100 / af(F['DEXJPUS'])                                  # cientos de millones de JPY → millones de USD
gli = (fed + ecb + boj).dropna(); gli = gli[gli.index >= '2008-01-01']
lg = np.log(gli); s1 = lg - lg.shift(13); s2 = s1 - s1.shift(13)
s3 = ((s2 > 0) & (s2.shift(1).rolling(4).min() < 0)).astype(float); s4 = ((s1 > 0) & (s2 > 0)).astype(float)
SEN = pd.DataFrame({'impulso': s1, 'aceleracion': s2, 'giro_al_alza': s3, 'expansion_acelerando': s4}).dropna()
lab = pd.read_csv(D + '2026-12-18-etiqueta-v2__dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()['nota']
lab = lab[lab.index <= '2026-12-11']
per = lab.index.to_period('W-FRI'); ns = lab.groupby(per).sum(); vie = pd.Series(lab.index, index=lab.index).groupby(per).max()
filas = []
for p, t in vie.items():
    k = SEN.index.searchsorted(t - pd.Timedelta(days=9), side='right') - 1  # balance del miércoles de la semana anterior
    if k < 0: continue
    r = SEN.iloc[k].to_dict(); r.update({'semana': p, 'fecha': t, 'tend13': ns[:p].tail(13).sum()}); filas.append(r)
W = pd.DataFrame(filas).set_index('semana'); W['anio'] = W['fecha'].dt.year
W['bloque'] = (np.arange(len(W)) // 13).astype(str)
res = {'gli_desde': str(gli.index.min().date()), 'nota': 'GLI = Fed neta + BCE + BoJ en USD; sin PBoC ni BoE', 'pruebas': {}}
ALFA = 0.05 / 12
def correr(Z, col, H):
    pred = []
    for Y in range(2012, 2027):
        tr = Z[Z['anio'] < Y]; te = Z[Z['anio'] == Y]
        if len(te) == 0 or len(tr) < 100: continue
        mu, sd = tr[col].mean(), tr[col].std() + 1e-12
        m = LogisticRegression(C=1e4).fit((tr[[col]] - mu) / sd, tr['y'])
        pred.append(pd.DataFrame({'p': m.predict_proba((te[[col]] - mu) / sd)[:, 1], 'const': tr['y'].mean(), 'y': te['y'], 'mov': te['mov'], 'bloque': te['bloque'], 'anio': Y}, index=te.index))
    P = pd.concat(pred)
    bc = (P['const'] - P['y']) ** 2; b5 = (0.5 - P['y']) ** 2; ref = bc if bc.mean() <= b5.mean() else b5
    gan = (ref - (P['p'] - P['y']) ** 2).values; ret = (np.clip((P['p'] - P['const']) / 0.1, -1, 1) * P['mov']).values
    bl = P['bloque'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
    gs = np.array([gan[i].sum() for i in ix]); n_ = np.array([len(i) for i in ix])
    bb = np.array([(lambda k: gs[k].sum() / n_[k].sum())(rng.integers(0, len(ub), len(ub))) for _ in range(2000)])
    m1 = (P['anio'] <= 2019).values
    e = {'n': int(len(P)), 'mejora_brier': round(float(gan.mean()), 5), 'p': round(float((bb <= 0).mean()), 4),
         'mejora_2012_19': round(float(gan[m1].mean()), 5), 'mejora_2020_26': round(float(gan[~m1].mean()), 5),
         'tamaño_2012_19': round(float(ret[m1].mean()), 3), 'tamaño_2020_26': round(float(ret[~m1].mean()), 3),
         'acierto': round(float(((P['p'] > .5) == (P['y'] == 1)).mean()), 3), 'acierto_siempre_on': round(float(P['y'].mean()), 3)}
    e['aprueba'] = bool(e['p'] < ALFA and min(e['mejora_2012_19'], e['mejora_2020_26'], e['tamaño_2012_19'], e['tamaño_2020_26']) > 0)
    return e
for H in (4, 8, 13):
    fut = ns[::-1].rolling(H).sum()[::-1].shift(-1)
    Z = W.copy(); Z['mov'] = fut.reindex(Z.index); Z = Z.dropna(subset=['mov']); Z = Z[Z['mov'] != 0]; Z['y'] = (Z['mov'] > 0).astype(int)
    for col in ('impulso', 'aceleracion', 'giro_al_alza', 'expansion_acelerando'):
        e = correr(Z, col, H); res['pruebas'][f'{col}_H{H}'] = e
        print(f"{col:22s} H{H:2d}: brier {e['mejora_brier']:+.5f} p={e['p']} m {e['mejora_2012_19']}/{e['mejora_2020_26']} tamaño {e['tamaño_2012_19']}/{e['tamaño_2020_26']} acc {e['acierto']} vs on {e['acierto_siempre_on']} {'APRUEBA' if e['aprueba'] else ''}", flush=True)
    # descriptivo: cuándo la tendencia es off, ¿el GLI dice si se da la vuelta?
    O = Z[(Z['tend13'] < 0) & (Z['anio'] >= 2012)]
    res[f'tendencia_off_H{H}'] = {g: {'n': int(len(x)), 'pct_on_despues': round(float(x['y'].mean()), 3)} for g, x in
                                   (('gli_expansion_acelerando', O[O['expansion_acelerando'] == 1]), ('gli_resto', O[O['expansion_acelerando'] == 0]),
                                    ('gli_impulso_pos', O[O['impulso'] > 0]), ('gli_impulso_neg', O[O['impulso'] <= 0]))}
    print('  tendencia off:', res[f'tendencia_off_H{H}'])
res['aprobadas'] = [k for k, e in res['pruebas'].items() if e['aprueba']]
json.dump(res, open(SAL, 'w'), indent=1, ensure_ascii=False); print('aprobadas', res['aprobadas'])
