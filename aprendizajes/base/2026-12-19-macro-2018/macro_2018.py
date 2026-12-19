"""Tabla por catalizador 2018–2026 (pedida por Mario: «¿por qué lo macro no se ve mejor en los últimos 8 años?»).
Uso: python3 -I macro_2018.py <carpeta_datos> <salida.json>. Lado = signo de la suma de la nota v2.1.
Antes del dato: D..D+2 (swing). Con la sorpresa conocida y sin fuga: D+1..D+2 (empieza al cierre del día del dato)."""
import sys, json
import numpy as np, pandas as pd
from scipy.stats import binomtest
D = sys.argv[1].rstrip('/') + '/'
lab = pd.read_csv(D + '2026-12-18-etiqueta-v2__dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
lab = lab[lab.index <= '2026-12-11']; dias = lab.index; nota = lab['nota']
g2 = pd.read_csv(D + '2026-12-18-contexto__datos__DGS2.csv'); g2.columns = ['f', 'v']; g2['f'] = pd.to_datetime(g2['f'])
g2 = pd.to_numeric(g2.set_index('f')['v'], errors='coerce').dropna()
def ciclo(d):
    h = g2[g2.index < d]
    x = h.iloc[-1] - h.iloc[-64]
    return 'sube' if x > 0.25 else ('baja' if x < -0.25 else 'estable')
ev = pd.concat([pd.read_csv(D + 'biblioteca.csv', parse_dates=['fecha'])[['fecha', 'tipo', 'sorpresa']],
                pd.read_csv(D + 'biblioteca_iv.csv', parse_dates=['fecha'])[['fecha', 'tipo', 'sorpresa']]])
ev = ev[(ev['fecha'] >= '2018-01-01') & ev['fecha'].isin(dias)].drop_duplicates(['fecha', 'tipo'])
k = np.array([dias.get_loc(d) for d in ev['fecha']]); ok = k + 2 < len(dias); ev = ev[ok]; k = k[ok]
ev['clase'] = lab['clase'].values[k]
ev['sw'] = [nota.iloc[i:i + 3].sum() for i in k]; ev['post'] = [nota.iloc[i + 1:i + 3].sum() for i in k]
ev['ciclo'] = [ciclo(d) for d in ev['fecha']]
# base: todos los días 2018–2026
idx = np.where((dias >= '2018-01-01'))[0]; idx = idx[idx + 2 < len(dias)]
base_sw = np.mean([nota.iloc[i:i + 3].sum() > 0 for i in idx]); base_post = np.mean([nota.iloc[i + 1:i + 3].sum() > 0 for i in idx])
cl_base = lab.loc['2018-01-01':, 'clase'].value_counts(normalize=True)
def pon(s, base):
    s = s[s != 0]; n = len(s); on = int((s > 0).sum())
    return {'n': n, 'pct_on': round(on / n, 3) if n else None, 'p_vs_base': round(binomtest(on, n, base).pvalue, 3) if n else None}
res = {'base_2018_2026': {'pct_on_D_a_D2': round(float(base_sw), 3), 'pct_on_D1_a_D2': round(float(base_post), 3),
                          'clases_dia': {c: round(float(v), 3) for c, v in cl_base.items()}}, 'tipos': {}}
for t, g in ev.groupby('tipo'):
    r = {'n': int(len(g)), 'clases_dia_del_dato': {c: round(float(v), 3) for c, v in g['clase'].value_counts(normalize=True).items()},
         'antes_del_dato_D_a_D2': pon(g['sw'], base_sw),
         'antes_por_ciclo': {c: pon(h['sw'], base_sw) for c, h in g.groupby('ciclo')},
         'sorpresa_conocida_D1_a_D2': {s: pon(h['post'], base_post) for s, h in g.groupby('sorpresa')},
         'sorpresa_x_ciclo_D1_a_D2': {f'{s}|{c}': pon(h['post'], base_post) for (s, c), h in g.groupby(['sorpresa', 'ciclo'])}}
    res['tipos'][t] = r
print(json.dumps(res, indent=1, ensure_ascii=False)); json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
