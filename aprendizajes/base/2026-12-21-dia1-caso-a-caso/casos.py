"""Día 1 de tensión caso a caso, con causa y contexto. Uso: python3 -I casos.py <aprendizajes/base> <salida.csv>"""
import sys, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-20-rebote-forex-regimenes/rebote.py').read().split('# resultados D−1 → D+2')[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
def lvl(p): return fred(p).reindex(idx).ffill()
spx, aud, jpy, usd, vix = (lvl('2026-12-18-base-historica/datos/' + n + '.csv') for n in ('SP500', 'DEXUSAL', 'DEXJPUS', 'DTWEXBGS', 'VIXCLS'))
d2 = lvl('2026-12-18-base-historica/datos/DGS2.csv'); hy = lvl('2026-12-18-base-historica/datos/BAMLH0A0HYM2.csv'); rrp = lvl('2026-12-18-base-historica/datos/RRPONTSYD.csv')
aj = aud * jpy
def rd(x):
    return None if pd.isna(x) else int(round(x))
_d = fred('2026-12-18-base-historica/datos/DGS2.csv').dropna(); d2c = _d.diff(63).reindex(idx).ffill()  # cambio del 2Y en ~3 meses, sobre su propia serie
w = lambda x: (x.shift(-2) / x.shift(1) - 1) * 100
op = pd.read_csv(B + '2026-12-19-funding-tension/datos/nyfed_operaciones.csv', parse_dates=['fecha'])
repo = op[op['tipo'] == 'Repo'].groupby('fecha')['aceptado'].sum().reindex(idx).fillna(0) / 1e9
_s = fred('2026-12-18-base-historica/datos/SP500.csv').dropna(); ma200 = _s.rolling(200).mean().reindex(idx).ffill()  # media de 200 sesiones sobre la serie propia (no sobre idx, que empieza en abr-2018)
dur = tenso.groupby((~tenso).cumsum()).transform('sum')
rows = []
for d in idx[dia1.values]:
    if d < pd.Timestamp('2018-04-03') or d in fx: continue
    i = idx.get_loc(d)
    causa = [n for n, c in (('fin de mes', ult[i]), ('inicio de mes', pri[i]), ('impuestos', imp.iloc[i]), ('cupones ≥20', netc.iloc[i] >= 20)) if c]
    if ult[i] and d.month in (3, 6, 9, 12): causa.insert(0, 'fin de trimestre')
    rows.append({'fecha': d.date(), 'dif_pb': sp.iloc[i], 'sube_pb': round(sp.iloc[i] - sp.iloc[i - 1], 1), 'duracion': int(dur.iloc[i]),
                 'causa': ', '.join(causa) or 'sin calendario',
                 'repo_fed_bn': round(repo.iloc[i], 1), 'rrp_bn': round(rrp.iloc[i - 1], 0),
                 'bolsa': 'alcista' if spx.iloc[i - 1] > ma200.iloc[i - 1] else 'bajista', 'vix': round(vix.iloc[i - 1], 1),
                 'tipos_3m_pb': rd(d2c.iloc[i - 1] * 100), 'hy_5d_pb': rd((hy.iloc[i - 1] - hy.iloc[max(0, i - 6)]) * 100),
                 'spx': round(w(spx).iloc[i], 2), 'audjpy': round(w(aj).iloc[i], 2), 'usd': round(w(usd).iloc[i], 2)})
T = pd.DataFrame(rows); T.to_csv(sys.argv[2], index=False); print(len(T)); print(T.to_string(max_rows=400))
