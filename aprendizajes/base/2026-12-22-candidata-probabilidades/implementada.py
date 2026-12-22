"""La versión tal como queda en motor.py (no la del estudio). Uso: python3 implementada.py <motor.py> <csv de resultados> <REPORTES POR PARTES> <guiver-archivo>"""
import sys, json, glob, os, csv, shutil, subprocess, tempfile, importlib.util, numpy as np
MOT, CSV, REP, ARC = sys.argv[1:5]
sp = importlib.util.spec_from_file_location('m', MOT); mo = importlib.util.module_from_spec(sp); sp.loader.exec_module(mo)
real = {r['dia']: r for r in csv.DictReader(open(CSV))}; T = tempfile.mkdtemp(); m2 = T + '/motor.py'
open(m2, 'w').write(open(MOT).read().replace('FECHA_V610 = "2026-12-31"', 'FECHA_V610 = "2026-01-01"'))
R = []
for p in sorted(glob.glob(ARC + '/*/datos3.json')) + sorted(glob.glob(REP + '/semanas/*/datos3.json')):
    if not json.load(open(p)).get('dias'): continue
    w = T + '/w'; shutil.rmtree(w, ignore_errors=True); shutil.copytree(os.path.dirname(p), w); subprocess.run([sys.executable, m2, 'prob', w + '/datos3.json'], check=True, capture_output=True)
    for x in json.load(open(w + '/datos3.json'))['resultado']['dias']:
        r = real.get(x['fecha'])
        if not r or not r['on']: continue
        pre = 'provisional_' if r['resultado'] == 'nc' else ''; o = r[pre + 'resultado'] or None; nt = r['provisional_nota'] if pre else r['nota_cesta']
        lr = mo.lado_real(o, {'tramo': r[pre + 'tramo'] or None, 'nota': float(nt) if nt else None}) if o else None
        R.append((x['fecha'], {'v6.9.1': {'on': float(r['on']), 'neu': float(r['neutral']), 'off': float(r['off'])}, 'v6.10': x['prob']}, o, lr, x['riesgo']))
sem = lambda f: __import__('datetime').date.fromisoformat(f).isocalendar()[1]; rng = np.random.default_rng(1)
L = [r for r in R if r[3]]; N = [r for r in R if r[2] in ('on', 'neu', 'off')]; S = {}
for k in ('v6.9.1', 'v6.10'):
    w = np.array([r[3][1] for r in L]); b = np.array([mo.brier_lado(r[1][k], r[3][0]) for r in L]); c = np.array([mo.brier(r[1][k], r[2]) for r in N]); S[k] = (b, c)
    d = [(r[1][k]['on'] - r[1][k]['off'], r[3][0]) for r in L]; cl = [x for x in d if abs(x[0]) >= 8]; a = lambda z: f"{sum((x > 0) == (l == 'on') for x, l in z if x)}/{sum(1 for x, _ in z if x)}"
    print(k, 'lado', round((b * w).sum() / w.sum(), 4), 'aciertos', a(d), '| claros ≥8:', a(cl), '| 3 clases', round(c.mean(), 4), len(L), len(N))
sN = np.array([sem(r[0]) for r in N]); g = S['v6.9.1'][1] - S['v6.10'][1]; u = np.unique(sN)
bs = [g[np.concatenate([np.where(sN == z)[0] for z in rng.choice(u, len(u))])].mean() for _ in range(4000)]
print('mejora 3 clases', round(g.mean(), 3), np.percentile(bs, [5, 95]).round(3), {int(z): round(float(g[sN == z].mean()), 3) for z in u})
print('etiqueta v6.10 con desempate', sum(r[4]['lado'] == r[3][0] for r in L if r[4]['lado']), '/', sum(1 for r in L if r[4]['lado']), 'siempre on', sum(r[3][0] == 'on' for r in L), '| real off con lado', sum(r[3][0] == 'off' for r in L))
print({k: round(np.mean([r[1][k]['off'] for r in N]), 1) for k in S}, 'off fuerte real %', round(100 * np.mean([r[2] == 'off' for r in N]), 1))
