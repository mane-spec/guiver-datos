"""Riesgo de transmisión por contexto y risk-on (PREREGISTRO.md). Uso: python3 -I riesgo.py <aprendizajes/base>"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from scipy.stats import beta
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-20-rebote-forex-regimenes/rebote.py').read().split('# resultados D−1 → D+2')[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
rng = np.random.default_rng(37)
lv = lambda p: fred('2026-12-18-base-historica/datos/' + p + '.csv')
spx_r = lv('SP500'); spx = spx_r.reindex(idx).ffill(); ma = spx_r.rolling(200).mean().reindex(idx).ffill()
d10 = lv('DGS10').reindex(idx); c10 = (d10 - d10.ffill().shift(1)) * 100
E = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha')
calb = pd.Series(cal.values, index=idx)
casos = pd.read_csv(B + '2026-12-21-dia1-caso-a-caso/casos_clasificados.csv', parse_dates=['fecha'])
casos = casos[casos.tipo != 'subida bajo IORB']
def fila(d):
    i = idx.get_loc(d)
    nx = E.index[E.index > d]; pr = E.index[E.index >= d]
    if len(nx) < 3 or i < 1: return None
    c13, c02 = E.loc[nx[:3], 'clase'], E.loc[pr[:3], 'clase']
    j3 = min(i + 3, len(idx) - 1)
    return {'fecha': d, 'off_13': (c13 == 'off').any(), 'on_13': (c13 == 'on').any(), 'nota_13': round(E.loc[nx[:3], 'nota'].sum(), 2),
            'off_02': (c02 == 'off').any(), 'on_02': (c02 == 'on').any(),
            'clases_D..D+3': ' / '.join(E.loc[pr[:4], 'clase']), 'spx_D_D+3': round((spx.iloc[j3] / spx.iloc[i] - 1) * 100, 2),
            'bolsa': 'bajista' if spx.iloc[i - 1] < ma.iloc[i - 1] else 'alcista', 'cal': bool(calb.iloc[i]),
            'causa': 'balance (10a +3 pb)' if c10.iloc[i] >= 3 else 'cantidad', 'c10_pb': None if pd.isna(c10.iloc[i]) else round(c10.iloc[i], 1),
            'mitad': '2018-21' if d.year <= 2021 else '2022-26', 'regimen': 'desde dic-2025' if d >= pd.Timestamp('2025-12-01') else 'antes'}
T = pd.DataFrame([r for r in (fila(d) for d in casos.fecha) if r]); T = T.merge(casos[['fecha', 'dif_pb', 'causa']].rename(columns={'causa': 'calendario'}), on='fecha')
ctrl_d = [d for d in idx[(sp < 0).values] if d >= pd.Timestamp('2018-04-03') and d not in fx]
C = pd.DataFrame([r for r in (fila(d) for d in ctrl_d) if r])
def medir(Z, col):
    pools = {k: g[col].values for k, g in C.groupby(['cal', 'bolsa'])}
    obs = Z[col].mean() * 100; esp, draws = [], []
    for _, r in Z.iterrows():
        v = pools[(r.cal, r.bolsa)]; esp.append(v.mean()); draws.append(rng.choice(v, 10000))
    e = np.mean(esp) * 100; sim = np.mean(draws, axis=0) * 100
    p = (np.abs(sim - e) >= abs(obs - e) - 1e-9).mean()
    k, n = Z[col].sum(), len(Z); a, b = 20 * e / 100 + k, 20 * (1 - e / 100) + n - k
    mit = {}
    for m in ('2018-21', '2022-26'):
        Zm = Z[Z.mitad == m]
        if len(Zm) >= 5: mit[m] = round((Zm[col].mean() - np.mean([pools[(r.cal, r.bolsa)].mean() for _, r in Zm.iterrows()])) * 100)
    return {'n': n, 'obs_%': round(obs), 'normal_%': round(e), 'dif': round(obs - e), 'p': round(p, 3), 'dif_por_mitad': mit,
            'prob_encogida_%': round(a / (a + b) * 100), 'IC90_%': [round(beta.ppf(.05, a, b) * 100), round(beta.ppf(.95, a, b) * 100)]}
grupos = {'todos': T, 'causa balance': T[T.causa == 'balance (10a +3 pb)'], 'causa cantidad': T[T.causa == 'cantidad'],
          'bolsa bajista': T[T.bolsa == 'bajista'], 'bolsa alcista': T[T.bolsa == 'alcista'],
          'balance + bajista': T[(T.causa != 'cantidad') & (T.bolsa == 'bajista')], 'balance + alcista': T[(T.causa != 'cantidad') & (T.bolsa == 'alcista')],
          'cantidad + bajista': T[(T.causa == 'cantidad') & (T.bolsa == 'bajista')], 'cantidad + alcista': T[(T.causa == 'cantidad') & (T.bolsa == 'alcista')],
          'régimen desde dic-2025 (descr.)': T[T.regimen == 'desde dic-2025']}
res = {}
for g, Z in grupos.items():
    if len(Z) == 0: continue
    res[g] = {'risk_off_D+1..D+3': medir(Z, 'off_13'), 'risk_on_D+1..D+3': medir(Z, 'on_13'),
              'risk_off_D..D+2': medir(Z, 'off_02'), 'risk_on_D..D+2': medir(Z, 'on_02'),
              'spx_D_D+3_mediana': round(Z['spx_D_D+3'].median(), 2)}
res['control_spx_D_D+3_mediana'] = round(C['spx_D_D+3'].median(), 2)
json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1)
T.sort_values('fecha').to_csv('casos.csv', index=False)
for g, v in res.items():
    if isinstance(v, dict):
        print(g, '| OFF', {k: v['risk_off_D+1..D+3'][k] for k in ('n','obs_%','normal_%','dif','p','dif_por_mitad','prob_encogida_%')},
              '| ON', {k: v['risk_on_D+1..D+3'][k] for k in ('obs_%','normal_%','dif','p','dif_por_mitad','prob_encogida_%')}, '| spx', v['spx_D_D+3_mediana'])
print('control spx', res['control_spx_D_D+3_mediana'])
