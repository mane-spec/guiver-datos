"""Magnitud y episodios de la pista «previsto + ≥2 capas». Uso: python3 -I magnitud_episodios.py <todos_dias D→D+2> <todos_dias D+1→D+3>"""
import sys, json, numpy as np, pandas as pd
rng = np.random.default_rng(36); out = {}
for nombre, f in (('cierre_D_a_D+2', sys.argv[1]), ('cierre_D+1_a_D+3', sys.argv[2])):
    F = pd.read_csv(f, index_col=0, parse_dates=True).dropna(subset=['sB'])
    S = F[F.prev & (F.ncap >= 2)]; N = F[~F.prev]
    d = lambda x: {'n': len(x), 'media_%': round(x.mean(), 2), 'mediana_%': round(x.median(), 2), 'peor_25%': round(x.quantile(.25), 2), 'sube_%': round((x > 0).mean() * 100)}
    r = {'senal': d(S.sB), 'no_previstos': d(N.sB)}
    # episodios: primer día de cada grupo separado por ≤3 sesiones
    pos = F.index.get_indexer(S.index); g = np.concatenate([[True], np.diff(pos) > 3])
    E = S[g]; r['episodios'] = d(E.sB)
    sim = np.array([(rng.choice(N.sB.values, len(E)) > 0).mean() for _ in range(10000)]) * 100
    e = (N.sB > 0).mean() * 100; obs = (E.sB > 0).mean() * 100
    r['episodios']['p_vs_no_previstos'] = round((np.abs(sim - e) >= abs(obs - e)).mean(), 3)
    out[nombre] = r
json.dump(out, open('magnitud_episodios.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
