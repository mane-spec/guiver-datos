"""Tensión prevista y capas del mismo día (PREREGISTRO.md). Uso: python3 -I capas.py <aprendizajes/base> <carpeta salida> [move.csv]"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'; O = sys.argv[2].rstrip('/') + '/'
src = open(B + '2026-12-20-rebote-forex-regimenes/rebote.py').read().split('# resultados D−1 → D+2')[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
rng = np.random.default_rng(36)
def lv(p): return fred('2026-12-18-base-historica/datos/' + p + '.csv')
spx_r = lv('SP500'); spx = spx_r.reindex(idx).ffill(); ma = spx_r.rolling(200).mean().reindex(idx).ffill()
aj = (lv('DEXUSAL') * lv('DEXJPUS')).dropna().reindex(idx).ffill()
vix = lv('VIXCLS').reindex(idx); d10 = lv('DGS10').reindex(idx); hy = lv('BAMLH0A0HYM2').reindex(idx); rrp = lv('RRPONTSYD').reindex(idx)
vx = pd.read_csv(B + '2026-12-19-funding-tension/datos/cboe_VXTLT.csv'); vx.columns = ['f', 'v']; vx['f'] = pd.to_datetime(vx['f'], format='%m/%d/%Y')
vx = pd.to_numeric(vx.set_index('f')['v'], errors='coerce').dropna().reindex(idx)
op = pd.read_csv(B + '2026-12-19-funding-tension/datos/nyfed_operaciones.csv', parse_dates=['fecha'])
repo = op[op['tipo'] == 'Repo'].groupby('fecha')['aceptado'].sum().reindex(idx).fillna(0) / 1e9
ch = lambda x: (x / x.shift(1) - 1) * 100
c_repo = repo >= 1
c_rrp = (rrp.shift(1) > 50) & (ch(rrp) <= -10)
c_vix = ch(vix) >= 5
USAR_MOVE = len(sys.argv) > 3
if USAR_MOVE:
    mv = pd.read_csv(sys.argv[3], parse_dates=['fecha']).set_index('fecha')['move'].reindex(idx)
    c_vx = (ch(mv) >= 5) & ((d10 - d10.shift(1)) * 100 > -3)
else:
    c_vx = ch(vx) >= 5
c_bon = (d10 - d10.shift(1)) * 100 >= 5
c_hy = (hy - hy.shift(1)) * 100 >= 5
L = pd.DataFrame({'repo_srf': c_repo, 'rrp_cae': c_rrp, 'vix_sube': c_vix, ('move_sube' if USAR_MOVE else 'vxtlt_sube(sust. MOVE)'): c_vx, 'bonos_venta': c_bon, 'hy_ensancha': c_hy}).fillna(False)
ncap = L.sum(axis=1)
w = lambda x, a, b: (x.shift(-b) / x.shift(-a) - 1) * 100
sA, aA = w(spx, -1, 2), w(aj, -1, 2)
sB, aB = w(spx, 1, 3), w(aj, 1, 3)
tenso_fut = (tenso.shift(-1, fill_value=False) | tenso.shift(-2, fill_value=False))
ctx = pd.DataFrame({'bolsa': np.where(spx.shift(1) < ma.shift(1), 'bajista', 'alcista'), 'vix': np.where(vix.ffill().shift(1) >= 20, 'VIX≥20', 'VIX<20'),
                    'mitad': np.where(idx < pd.Timestamp('2022-01-01'), '2018-21', '2022-26')}, index=idx)
base = (idx >= pd.Timestamp('2021-01-05' if USAR_MOVE else '2018-04-03')) & ~idx.isin(list(fx)) & sA.notna().values & sB.notna().values
F = ctx.assign(prev=cal.values, ncap=ncap, tenso_D=tenso, tenso_fut=tenso_fut, sA=sA, aA=aA, sB=sB, aB=aB)[base]
key = ['bolsa', 'vix', 'mitad']
def comparar(Z, R, col):
    Z = Z.dropna(subset=[col]); R = R.dropna(subset=[col])
    if len(Z) == 0: return None
    pools = {k: g for k, g in R.groupby(key)}
    obs = (Z[col] > 0).mean() * 100; draws, esp = [], []
    for _, r in Z.iterrows():
        g = pools.get(tuple(r[key]))
        if g is None or len(g) < 10: g = R
        v = (g[col] > 0).values; esp.append(v.mean()); draws.append(rng.choice(v, 10000))
    sim = np.mean(draws, axis=0) * 100; e = np.mean(esp) * 100
    p = (np.abs(sim - e) >= abs(obs - e) - 1e-9).mean()
    out = {'n': len(Z), 'sube_%': round(obs), 'esperado_%': round(e), 'dif': round(obs - e), 'p': round(p, 3)}
    out['dif_por_mitad'] = {}
    for m in ('2018-21', '2022-26'):
        Zm = Z[Z.mitad == m]
        if len(Zm) >= 5:
            pm_ = {k: g for k, g in R.groupby(key)}
            em = np.mean([(pm_.get(tuple(r[key]), R)[col] > 0).mean() for _, r in Zm.iterrows()]) * 100
            out['dif_por_mitad'][m] = round((Zm[col] > 0).mean() * 100 - em)
    return out
P, N = F[F.prev], F[~F.prev]
res = {'capas_activas_por_dia_%': {c: round(L[base][c].mean() * 100, 1) for c in L.columns}}
res['A_prevision_sola'] = {'spx_D-1_D+2': comparar(P, N, 'sA'), 'audjpy_D-1_D+2': comparar(P, N, 'aA'),
                           'tension_en_D_%_previstos': round(P.tenso_D.mean() * 100), 'tension_en_D_%_no_previstos': round(N.tenso_D.mean() * 100)}
res['B_prevision_y_capas'] = {}
for nombre, Z in (('prev_0_capas', P[P.ncap == 0]), ('prev_1_capa', P[P.ncap == 1]), ('prev_2+_capas', P[P.ncap >= 2])):
    res['B_prevision_y_capas'][nombre] = {'spx_D_D+2_vs_no_previstos_misma_capa': comparar(Z, N[(N.ncap >= 2) if nombre == 'prev_2+_capas' else (N.ncap == Z.ncap.iloc[0] if len(Z) else N.ncap == 0)], 'sB'),
                                          'spx_D_D+2_vs_no_previstos_todos': comparar(Z, N, 'sB'),
                                          'audjpy_D_D+2_vs_no_previstos_todos': comparar(Z, N, 'aB'),
                                          'C_tension_en_D_%': round(Z.tenso_D.mean() * 100) if len(Z) else None,
                                          'C_tension_D+1..D+2_%': round(Z.tenso_fut.mean() * 100) if len(Z) else None}
res['B_2+_capas_previstos_vs_previstos_0_capas'] = comparar(P[P.ncap >= 2], P[P.ncap == 0], 'sB')
res['extra_no_previstos_2+_capas'] = {'spx_D_D+2': comparar(N[N.ncap >= 2], N[N.ncap == 0], 'sB'), 'tension_en_D_%': round(N[N.ncap >= 2].tenso_D.mean() * 100),
                                      'tension_en_D_%_0_capas': round(N[N.ncap == 0].tenso_D.mean() * 100)}
# capa a capa en días previstos (descriptivo)
res['capa_a_capa_previstos'] = {c: {'n': int(P[L.loc[P.index, c]].shape[0]), 'spx_D_D+2_sube_%': round((P[L.loc[P.index, c]].sB > 0).mean() * 100) if L.loc[P.index, c].any() else None,
                                    'tension_D+1..D+2_%': round(P[L.loc[P.index, c]].tenso_fut.mean() * 100) if L.loc[P.index, c].any() else None} for c in L.columns}
res['capa_a_capa_previstos']['ninguna'] = {'n': int((P.ncap == 0).sum()), 'spx_D_D+2_sube_%': round((P[P.ncap == 0].sB > 0).mean() * 100), 'tension_D+1..D+2_%': round(P[P.ncap == 0].tenso_fut.mean() * 100)}
json.dump(res, open(O + 'resultados.json', 'w'), ensure_ascii=False, indent=1); F.to_csv(O + 'todos_dias.csv')
P.assign(**{c: L.loc[P.index, c] for c in L.columns}).to_csv(O + 'dias_previstos.csv')
print(json.dumps(res, ensure_ascii=False, indent=1))
