"""Lo que se habría visto el domingo, desde dic-2025: mezcla según la probabilidad de estar en ventana. Uso: python3 domingo.py <aprendizajes/base>
Las tasas se midieron en estos mismos días: comprueba que la mezcla está calibrada, no que prevea."""
import sys, os
if os.path.isdir('/tmp/pylib'): sys.path.append('/tmp/pylib')
BASE = sys.argv[1].rstrip('/'); s = open(BASE + '/2026-12-22-linea-liquidez/linea.py').read().split("lun = idx")[0]; sys.argv = ['x', BASE, 'x']; exec(s)
E = pd.read_csv(BASE + '/2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha'); S = full.index; Y = full['Y'].values; M = full['mec'].values
P = {(0, 0): .11, (0, 1): .22, (1, 0): .47, (1, 1): .47}; R = {'off': (.29, .42), 'on': (.41, .32)}; r = []
for i, d in enumerate(S):
    if d < pd.Timestamp('2025-12-11') or d not in E.index: continue
    k = S.searchsorted(d - pd.Timedelta(days=d.weekday())) - 2; q = 1
    for j in (i - 1, i - 2, i - 3): q *= 1 - (Y[j] if j <= k else P[(int(M[j]), int(Y[k]))])
    w = 1 - q; c = E.clase[d]; r.append((d, w, *(a + w * (b - a) for a, b in (R['off'], R['on'])), c in ('off', 'lateral bajista'), c in ('on', 'lateral alcista')))
F = pd.DataFrame(r, columns=['d', 'w', 'poff', 'pon', 'off', 'on']); print(len(F), F[['w', 'poff', 'pon', 'off', 'on']].mean().round(3).to_dict())
F['g'] = pd.cut(F.poff, [0, .325, .345, .365, .385, .5]); print(F.groupby('g', observed=True)[['poff', 'off', 'pon', 'on']].mean().round(2).assign(n=F.groupby('g', observed=True).size()))
for s in ('off', 'on'): print(s, 'Brier', round(((F['p' + s] - F[s]) ** 2).mean(), 4), 'siempre lo normal', round(((F[s].mean() - F[s]) ** 2).mean(), 4))
