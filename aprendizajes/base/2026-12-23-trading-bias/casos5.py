"""Las 5 semanas reales: sesgo del informe frente a la regla mecánica, con el resultado de la semana. Tras bias_bt.py."""
import pandas as pd, numpy as np, json
W = pd.read_pickle('/tmp/w/Wbias.pkl'); B = json.load(open('/mnt/project-files/claude/revision-apartados-2026-12-23/bias.json'))
M = {'NDX': 'NAS100', 'RUT': 'US2000', 'AUDJPY': 'AUDJPY', 'NZDJPY': 'NZDJPY', 'USD': 'USDX', 'EURUSD': 'EURUSD', 'USDJPY': 'USDJPY', 'SPX': 'SP500'}
E = {2: 'a favor', 1: 'algo a favor', -1: 'algo en contra', -2: 'en contra'}; tot = {'inf': [0, 0], 'nue': [0, 0]}; por = {}
for w in ('11-16', '11-23', '11-30', '12-07', '12-14'):
    q = pd.Period('2026-' + w, 'W'); r = W.loc[q]; print(f"\nSemana {w}: lectura {E[int(r.e)]} (aprieta {bool(r.apr)}, saldo {r.sw:+.1f}); 2 años 20 ses {r.d20:+.0f} pb; 5 ses {r.d5:+.0f}; HY 5 ses {r.hy5:+.0f}; tensión prevista {r.pmax:.0%}; estrés {int(r.estres)}")
    for b in [x for x in B if x['sem'] == w and x['activo'] in M]:
        a = M[b['activo']]; mov = r[a]; inf = b['ok_sem']
        s = int(r.lado) if a in ('NAS100', 'US2000', 'AUDJPY', 'NZDJPY', 'SP500') else int(r.t20) * (-1 if a == 'EURUSD' else 1) if a in ('USDX', 'EURUSD') else 0
        nue = None if s == 0 else bool(np.sign(mov) == s)
        for k, v in (('inf', inf), ('nue', nue)):
            if v is not None: tot[k][0] += v; tot[k][1] += 1; por.setdefault(a, {'inf': [0, 0], 'nue': [0, 0]})[k][0] += v; por[a][k][1] += 1
        print(f"   {a:7s} informe: {b['sesgo'][:28]:28s} {'OK' if inf else '--' if inf is None else 'falla':5s} | regla: {'alcista' if s > 0 else 'bajista' if s < 0 else 'sin sesgo':9s} {'OK' if nue else '--' if nue is None else 'falla':5s} | semana {mov:+.2f} %")
print('\nTOTAL informe', tot['inf'], '| regla', tot['nue']); print(por)
# conjunto (resumen, no prueba nueva)
an = W.index.start_time.year
for nom, cols, s in (('riesgo (Nasdaq, Russell, AUD/JPY, NZD/JPY) con la lectura', ['NAS100', 'US2000', 'AUDJPY', 'NZDJPY'], W.lado), ('dólar (índice y −EUR/USD) con el 2 años a 20 sesiones', None, W.t20)):
    x = W[cols].mean(axis=1) if cols else (W.USDX - W.EURUSD) / 2
    for n, m in (('2022-23', an <= 2023), ('2024-26', an >= 2024), ('todo', an > 0)):
        a, b = x[m & (s > 0)], x[m & (s < 0)]; d = a.mean() - b.mean(); t = d / np.sqrt(a.var() / len(a) + b.var() / len(b)); print(f'{nom} · {n}: alc {a.mean():+.2f} ({int((a>0).sum())}/{len(a)}) baj {b.mean():+.2f} ({int((b>0).sum())}/{len(b)}) dif {d:+.2f} t {t:+.1f}')
    print('   por año, con signo:', ((np.sign(s) * x)[s != 0]).groupby(an[s != 0]).mean().round(2).to_dict(), '| siempre largo:', x.groupby(an).mean().round(2).to_dict())
