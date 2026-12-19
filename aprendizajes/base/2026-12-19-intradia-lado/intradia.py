"""Lado de lo que queda del día con las primeras horas (preregistro PREREGISTRO_intradia.md).
Uso: python3 -I intradia.py <carpeta_velas_H1> <salida.json>"""
import sys, glob, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
C = sys.argv[1].rstrip('/') + '/'; rng = np.random.default_rng(20261219)
def leer(pref):
    f = glob.glob(C + pref + '*_H1_*.csv')[0]
    d = pd.read_csv(f, sep='\t'); d.columns = [c.strip('<>').lower() for c in d.columns]
    d['ts'] = pd.to_datetime(d['date'] + ' ' + d['time'], format='%Y.%m.%d %H:%M:%S')
    return d.set_index('ts')['close'].sort_index()
FX = ['AUDJPY-STD', 'NZDJPY-STD', 'EURJPY-STD', 'CADJPY-STD']; EQ = ['NAS100.', 'SP500.', 'US2000.']
S = {k: leer(k) for k in FX + EQ + ['VIX.']}
INI = pd.Timestamp('2024-11-01')
def diario(s, corte_h):
    s = s[s.index >= INI - pd.Timedelta(days=120)]
    g = s.groupby(s.index.date)
    cierre = g.last()
    # cierre de la vela que termina en el corte: vela con hora de inicio = corte_h - 1 (servidor)
    pre = s[s.index.hour <= corte_h - 1].groupby(s[s.index.hour <= corte_h - 1].index.date).last()
    out = pd.DataFrame({'cierre': cierre, 'corte': pre}).dropna()
    out.index = pd.to_datetime(out.index)
    out['prev'] = out['cierre'].shift(1)
    out['r_man'] = np.log(out['corte'] / out['prev']); out['r_resto'] = np.log(out['cierre'] / out['corte'])
    out['r_dia'] = np.log(out['cierre'] / out['prev'])
    return out
def cesta(corte_h):
    partes = {}
    for k in FX + EQ:
        d = diario(S[k], corte_h); sd = d['r_dia'].rolling(60, min_periods=40).std().shift(1)
        partes[k] = d[['r_man', 'r_resto', 'r_dia']].div(sd, axis=0)
    idx = sorted(set.intersection(*[set(p.index) for p in partes.values()]))
    def media(ks, col): return pd.concat([partes[k].loc[idx, col] for k in ks], axis=1).mean(axis=1)
    X = pd.DataFrame(index=idx)
    for col in ('r_man', 'r_resto', 'r_dia'):
        X[col + '_fx'] = media(FX, col); X[col + '_eq'] = media(EQ, col); X[col] = 0.5 * X[col + '_fx'] + 0.5 * X[col + '_eq']
    v = diario(S['VIX.'], corte_h); X['vix_man'] = v['r_man'].reindex(idx)
    X['dia_ant'] = X['r_dia'].shift(1)
    rango = []
    for k in EQ:
        s = S[k]; m = s[s.index.hour <= corte_h - 1]; g = m.groupby(m.index.date)
        rr = (np.log(g.max() / g.min())); rr.index = pd.to_datetime(rr.index); rango.append(rr.reindex(idx))
    X['rango_man'] = pd.concat(rango, axis=1).mean(axis=1)
    X = X[X.index >= INI].dropna()
    return X
def evaluar(P):
    bm = (P.p - P.y) ** 2; bc = (P.const - P.y) ** 2; b5 = (0.5 - P.y) ** 2
    ref = bc if bc.mean() <= b5.mean() else b5; g = ref - bm
    sem = P.index.to_period('W'); us = sem.unique()
    gs = np.array([g[sem == u].sum() for u in us]); ns = np.array([(sem == u).sum() for u in us])
    bb = np.array([gs[k].sum() / ns[k].sum() for k in (rng.integers(0, len(us), len(us)) for _ in range(2000))])
    mid = P.index[len(P) // 2]
    return {'dias': int(len(P)), 'desde': str(P.index.min().date()), 'brier_modelo': round(float(bm.mean()), 4), 'brier_ref': round(float(ref.mean()), 4),
            'mejora': round(float(g.mean()), 4), 'ic90': [round(float(np.percentile(bb, 5)), 4), round(float(np.percentile(bb, 95)), 4)],
            'p': round(float((bb <= 0).mean()), 4), 'mejora_mitad_1': round(float(g[P.index < mid].mean()), 4), 'mejora_mitad_2': round(float(g[P.index >= mid].mean()), 4),
            'acierto_modelo': round(float(((P.p > .5) == (P.y == 1)).mean()), 3), 'acierto_ref': round(float(((P.const > .5) == (P.y == 1)).mean()), 3),
            'on_real_%': round(100 * float(P.y.mean()), 1)}
res = {}
for nombre, ch in (('A_0900_Madrid', 10), ('B_1500_Madrid', 16)):
    X = cesta(ch)
    for obj in ('r_resto', 'r_dia'):
        for mod, cols in (('solo_manana', ['r_man']), ('todas', ['r_man', 'r_man_fx', 'r_man_eq', 'dia_ant', 'vix_man', 'rango_man'])):
            df = X[X[obj] != 0]; y = (df[obj] > 0).astype(int); out = []
            for m in pd.period_range('2025-05', '2026-12', freq='M'):
                tr = df.index < m.start_time; te = (df.index >= m.start_time) & (df.index <= m.end_time)
                if te.sum() == 0: continue
                mu, sd = df.loc[tr, cols].mean(), df.loc[tr, cols].std()
                lr = LogisticRegression(C=1.0).fit((df.loc[tr, cols] - mu) / sd, y[tr])
                out.append(pd.DataFrame({'p': lr.predict_proba((df.loc[te, cols] - mu) / sd)[:, 1], 'y': y[te], 'const': y[tr].mean()}, index=df.index[te]))
                coef = dict(zip(cols, np.round(lr.coef_[0], 3)))
            r = evaluar(pd.concat(out)); r['coef_ultimo'] = {k: float(v) for k, v in coef.items()}
            r['aprueba'] = bool(obj == 'r_resto' and r['p'] < 0.05 / 4 and r['mejora_mitad_1'] > 0 and r['mejora_mitad_2'] > 0 and r['acierto_modelo'] > r['acierto_ref'])
            res[f'{nombre}|{obj}|{mod}'] = r; print(nombre, obj, mod, r)
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
