"""Agrupa los primeros días de tensión por contexto. Uso: python3 -I analisis.py <aprendizajes/base> <casos.csv>"""
import sys, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-20-rebote-forex-regimenes/rebote.py').read().split('# resultados D−1 → D+2')[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
spxl = fred('2026-12-18-base-historica/datos/SP500.csv').reindex(idx).ffill()
w = ((spxl.shift(-2) / spxl.shift(1) - 1) * 100)
T = pd.read_csv(sys.argv[2], parse_dates=['fecha'])
def era(d):
    if d < pd.Timestamp('2019-09-16'): return '1 reservas escasas 2018-19'
    if d < pd.Timestamp('2021-03-01'): return '2 crisis repo y repo Fed 2019-21'
    if d < pd.Timestamp('2024-03-01'): return '3 RRP lleno 2021-24'
    if d < pd.Timestamp('2025-12-01'): return '4 RRP vaciándose 2024-25'
    return '5 SRF sin tope y compras 2025-26'
T['era'] = T.fecha.map(era)
T['tipo'] = np.where(T.dif_pb >= 5, 'nivel ≥5', np.where(T.dif_pb >= 0, 'sobre IORB <5', 'subida bajo IORB'))
T['tam'] = np.where(T.sube_pb >= 10, 'salto ≥10', 'pequeño')
T['cal'] = np.where(T.causa == 'sin calendario', 'sin calendario', 'calendario')
T['fed'] = np.where(T.repo_fed_bn > 0, 'repo Fed/SRF', 'sin repo')
T['tipos'] = np.where(T.tipos_3m_pb > 0, '2Y subiendo', '2Y bajando')
T['vixg'] = np.where(T.vix >= 20, 'VIX≥20', 'VIX<20')
T['dur'] = np.where(T.duracion >= 2, 'sigue ≥2 días', 'solo 1 día')
T['sube'] = T.spx > 0
# referencia por era: todos los días no tensos
ref = pd.DataFrame({'w': w, 'tenso': tenso}).dropna()
ref['era'] = ref.index.map(era)
ref = ref[(ref.index >= '2018-04-03') & ~ref.tenso].groupby('era')['w'].apply(lambda x: (x > 0).mean() * 100).round(0)
def g(cols):
    r = T.groupby(cols).agg(n=('sube', 'size'), sp_sube=('sube', lambda x: round(x.mean() * 100)), sp_media=('spx', lambda x: round(x.mean(), 2)),
                            aj_sube=('audjpy', lambda x: round((x > 0).mean() * 100)), usd_baja=('usd', lambda x: round((x < 0).mean() * 100)))
    return r
print('Referencia: % días no tensos con S&P subiendo D-1→D+2, por era'); print(ref.to_string())
for c in (['era'], ['era', 'tipo'], ['tipo'], ['tam'], ['cal'], ['fed'], ['bolsa'], ['tipos'], ['vixg'], ['dur'], ['bolsa', 'tipos'], ['era', 'cal'], ['era', 'bolsa']):
    print('\n==', c); print(g(c).to_string())
T.to_csv(sys.argv[2].replace('.csv', '_clasificados.csv'), index=False)
for e, Z in T.groupby('era'):
    print('\n####', e)
    print(Z[['fecha', 'dif_pb', 'sube_pb', 'duracion', 'causa', 'repo_fed_bn', 'bolsa', 'vix', 'tipos_3m_pb', 'hy_5d_pb', 'spx', 'audjpy', 'usd']].to_string(index=False))
