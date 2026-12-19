"""Exploratorio: método A frente a la previsión de funding del informe, en los mismos días (2-nov a 10-dic-2026).
Uso: python3 -I comparar_informe.py <aprendizajes/base> <salida.json>. En nov–dic no hay subastas en fiscaldata: la regla mecánica usa las marcas del informe."""
import sys, json, os
import numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; _s = sys.argv[2]
exec(open(AQ + 'funding.py').read().split('# comprobación con el zip')[0].replace("D = D[D.index >= '2021-07-29']", "D = D[D.index >= '2021-07-29']"))
B_ = sys.argv[1].rstrip('/') + '/'
s = pd.read_csv(B_ + '2026-12-19-ronda6-tesoro-boj-gamma/datos/subastas.csv', parse_dates=['issue_date', 'maturity_date'])
s['imp'] = pd.to_numeric(s['offering_amt'], errors='coerce').fillna(pd.to_numeric(s['total_accepted'], errors='coerce')) / 1e9; cup = s[s['security_type'] != 'Bill']
D['netc'] = cup.groupby('issue_date')['imp'].sum().reindex(D.index).fillna(0) - cup.groupby('maturity_date')['imp'].sum().reindex(D.index).fillna(0)
idx = D.index; pm = idx.to_period('M'); ult_m = np.r_[pm[:-1] != pm[1:], False]; pri_m = np.r_[False, pm[1:] != pm[:-1]]
D['mec'] = (ult_m | pri_m | (D['netc'] >= 20)).astype(float)
I = pd.read_csv(B_ + '2026-12-19-motor7-vs-v69/funding_prevista_por_dia.csv', parse_dates=['dia']).set_index('dia'); I = I[I['tenso'].isin(['sí', 'no'])]
marca = I['motivo_prevista'].fillna('').str.contains('settle_neto_absorcion20|fin_mes') & (I['tension_prevista'] == 'sí')
nov = D.index >= '2026-11-01'; D.loc[nov, 'mec'] = (ult_m | pri_m)[nov].astype(float); D.loc[marca.index[marca.values].intersection(D.index), 'mec'] = 1.0
n = len(D); mec = D['mec'].values; res = {}
for R in ('R2', 'R1'):
    y = D[R].astype(float).values; out = {}
    for inf in ('dom', 'vis'):
        rows = []
        for d in I.index:
            if d not in D.index: continue
            i = idx.get_loc(d)
            if inf == 'dom': lunes = d - pd.Timedelta(days=d.weekday()); k = np.searchsorted(idx, lunes) - 2
            else: k = i - 2
            def ultimo(j): 
                if inf == 'dom': l = idx[j] - pd.Timedelta(days=idx[j].weekday()); return y[max(np.searchsorted(idx, l) - 2, 0)]
                return y[max(j - 2, 0)]
            a = max(0, k - 249); js = np.arange(a, k + 1); uw = np.array([ultimo(j) for j in js]); yw = y[js]; f = yw.mean(); u = ultimo(i); c = (mec[js] == mec[i]) & (uw == u)
            rows.append({'dia': d, 'y': y[i], 'A': (yw[c].sum() + 10 * f) / (c.sum() + 10), 'mec': mec[i], 'ult': u, 'F250': f})
        T = pd.DataFrame(rows).set_index('dia'); T['inf'] = (I['tension_prevista'].reindex(T.index) == 'sí').astype(float)
        def av(mk): return {'avisos': int(mk.sum()), 'aciertos': int(T['y'][mk].sum()), 'precision': round(float(T['y'][mk].mean()), 2) if mk.sum() else None, 'cobertura': round(float(T['y'][mk].sum() / max(T['y'].sum(), 1)), 2)}
        out[inf] = {'dias': len(T), 'tensos': int(T['y'].sum()), 'informe': av(T['inf'] == 1), 'A_30': av(T['A'] >= .3), 'A_20': av(T['A'] >= .2), 'ultimo_tenso': av(T['ult'] == 1), 'regla_mecanica': av(T['mec'] == 1),
                    'brier': {'informe_si_no': round(float(((T['inf'] - T['y']) ** 2).mean()), 3), 'informe_como_70_10': round(float(((T['inf'] * .6 + .1 - T['y']) ** 2).mean()), 3), 'A': round(float(((T['A'] - T['y']) ** 2).mean()), 3), 'F250': round(float(((T['F250'] - T['y']) ** 2).mean()), 3)},
                    'A_por_dia': {str(d.date()): [round(float(a), 2), int(yy), int(ii)] for d, a, yy, ii in zip(T.index, T['A'], T['y'], T['inf'])}}
    res[R] = out
    if R == 'R2': res['coincide_tenso_informe'] = int(((I['tenso'].reindex(T.index) == 'sí').astype(float) == T['y']).sum())
json.dump(res, open(_s, 'w'), indent=1, ensure_ascii=False)
for R in res:
    if R[0] != 'R': print(R, res[R]); continue
    for inf in res[R]: print(R, inf, {k: v for k, v in res[R][inf].items() if k != 'A_por_dia'})
print(res['R2']['dom']['A_por_dia'])
