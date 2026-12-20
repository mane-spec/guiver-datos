"""Prueba de cada regla con 2–3 años (PREREGISTRO.md). Uso: python3 -I reglas.py <aprendizajes/base> <referencia_dias_v21.csv> <salida.json>"""
import sys, json, os, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-20-filtro-variables-liquidez/filtro.py').read().split('# objetivo y controles')[0]
src = src.replace("B = sys.argv[1].rstrip('/') + '/'; FT = B + '2026-12-19-funding-tension/'; _s = sys.argv[2]", "FT = B + '2026-12-19-funding-tension/'")
src = src.replace('from sklearn.linear_model import LogisticRegression', '')
exec(src)
rng = np.random.default_rng(20261220)
lab = pd.read_csv(sys.argv[2], parse_dates=['fecha']).set_index('fecha')['clase']
idx = D.index
# semana: lunes de cada día; corte = viernes anterior; dato conocido = último ≤ jueves anterior al lunes (T+1)
lunes = idx - pd.to_timedelta(idx.weekday, unit='D')
jue = lunes - pd.Timedelta(days=4)
def al_corte(x):
    x = x.dropna(); pos = x.index.searchsorted(jue, side='right') - 1
    return pd.Series(np.where(pos >= 0, x.values[np.clip(pos, 0, None)], np.nan), index=idx)
sp = D['sp']; sp_j = al_corte(sp); sp_j5 = al_corte(sp.shift(5))
imp = V['fecha_impuestos']; cat = ((mec > 0) | (V['fin_trimestre'] > 0) | (imp > 0)).astype(bool)
cat = pd.Series(cat.values if hasattr(cat, 'values') else cat, index=idx)
F = pd.DataFrame(index=idx)
F['R1'] = D['R1'].astype(float); F['R2'] = D['R2'].astype(float); F['cat'] = cat.astype(float)
F['sofr_semana'] = (sp_j >= 0).astype(float)
F['sofr_p021'] = ((sp_j >= 0) & cat).astype(float)
F['sofr_prop'] = (cat & ((sp_j >= 0) | ((sp_j - sp_j5) >= 2))).astype(float)
F['solo_catalizador'] = cat.astype(float)
d2 = fred('2026-12-18-base-historica/datos/DGS2.csv'); ef = tasa['EFFR']
s2 = ((d2.reindex(idx).ffill() - ef.reindex(idx).ffill()) * 100)
s2c = al_corte(s2.shift(-1)); s2c5 = al_corte(s2.shift(4))   # viernes de corte y 5 sesiones antes (FRED del viernes se conoce el sábado)
F['fw_nivel'] = (s2c >= 0).astype(float); F['fw_cambio'] = ((s2c - s2c5) >= 10).astype(float)
hy = fred('2026-12-18-base-historica/datos/BAMLH0A0HYM2.csv') * 100; hyy = fred('2026-12-18-base-historica/datos/BAMLH0A0HYM2EY.csv') * 100
hyc = al_corte(hy.reindex(idx).ffill().shift(-1)); hyc5 = al_corte(hy.reindex(idx).ffill().shift(4))
hyyc = al_corte(hyy.reindex(idx).ffill().shift(-1)); hyyc5 = al_corte(hyy.reindex(idx).ffill().shift(4))
F['hy15'] = ((hyc - hyc5) >= 15).astype(float); F['hy15_causa'] = (((hyc - hyc5) >= 15) & ((hyyc - hyyc5) > 0)).astype(float)
L = lab.reindex(idx); F['off'] = (L == 'off').astype(float); F['on'] = (L == 'on').astype(float); F['lab'] = L
F['sem'] = lunes
F = F[(F.index >= '2024-01-01') & (F.index <= '2026-10-30')].dropna(subset=['R1'])
mitad = F.index < '2025-06-01'
sems = F['sem'].unique()
def dif(Z, r, y):
    a, b = Z.loc[Z[r] == 1, y], Z.loc[Z[r] == 0, y]
    return (a.mean() - b.mean()) if len(a) and len(b) else np.nan
def auc(Z, r, y):
    Z = Z.dropna(subset=[y]); p, n = Z.loc[Z[y] == 1, r].values, Z.loc[Z[y] == 0, r].values
    if not len(p) or not len(n): return np.nan
    return ((p[:, None] > n[None, :]).mean() + 0.5 * (p[:, None] == n[None, :]).mean())
g = {s: F.index[F['sem'] == s] for s in sems}
boot = [np.concatenate([g[s] for s in rng.choice(sems, len(sems))]) for _ in range(2000)]
def mide(r, y, Z=F):
    Z = Z.dropna(subset=[y]); act = Z[r] == 1
    bs = [dif(F.loc[b].dropna(subset=[y]), r, y) for b in boot]
    return {"dias_activa": int(act.sum()), "dias": int(len(Z)), "p_si": round(Z.loc[act, y].mean(), 3) if act.any() else None,
            "p_no": round(Z.loc[~act, y].mean(), 3), "diferencia": round(dif(Z, r, y), 3),
            "ic90": [round(np.nanpercentile(bs, 5), 3), round(np.nanpercentile(bs, 95), 3)], "auc": round(auc(Z, r, y), 3),
            "mitad1": round(dif(Z[Z.index < '2025-06-01'], r, y), 3), "mitad2": round(dif(Z[Z.index >= '2025-06-01'], r, y), 3)}
def pasa(m):
    return bool(m["ic90"][0] > 0 and m["mitad1"] > 0 and m["mitad2"] > 0)
out = {"muestra": [str(F.index[0].date()), str(F.index[-1].date())], "semanas": len(sems), "reglas": {}}
for r in ('sofr_semana', 'sofr_p021', 'sofr_prop', 'solo_catalizador'):
    out["reglas"][r] = {y: mide(r, y) for y in ('R1', 'R2')}
for r in ('fw_nivel', 'fw_cambio', 'hy15', 'hy15_causa'):
    out["reglas"][r] = {y: mide(r, y) for y in ('off', 'R1')}
for r, m in out["reglas"].items():
    for y, v in m.items(): v["pasa"] = pasa(v)
# 4. base
Fl = F.dropna(subset=['lab']).copy(); cls = Fl['lab'].map(lambda c: 'on' if c == 'on' else 'off' if c == 'off' else 'neu')
def brier3(p, o): return sum((p[k] - (1.0 if k == o else 0.0)) ** 2 for k in ('on', 'neu', 'off'))
full = lab.map(lambda c: 'on' if c == 'on' else 'off' if c == 'off' else 'neu')
res_b = {"fija_20_60_20": [], "frecuencia_2_anos": [], "actual_semilla_30_40_30": []}
for d, o in cls.items():
    w = full[(full.index < d - pd.Timedelta(days=3)) & (full.index >= d - pd.Timedelta(days=730))]
    fq = {k: (w == k).mean() for k in ('on', 'neu', 'off')}
    res_b["fija_20_60_20"].append(brier3({'on': .2, 'neu': .6, 'off': .2}, o))
    res_b["frecuencia_2_anos"].append(brier3(fq, o))
    n = len(w); pr = {'on': .3, 'neu': .4, 'off': .3}   # fórmula del motor con N grande: (N_k + 10·prior)/(N + 10)
    res_b["actual_semilla_30_40_30"].append(brier3({k: ((w == k).sum() + 10 * pr[k]) / (n + 10) for k in pr}, o))
out["base"] = {k: round(float(np.mean(v)), 4) for k, v in res_b.items()} | {"dias": len(cls),
    "frecuencia_muestra": {k: round(float((cls == k).mean()), 3) for k in ('on', 'neu', 'off')}}
json.dump(out, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
for r, m in out["reglas"].items():
    for y, v in m.items(): print(f'{r:18s} {y:4s} activa {v["dias_activa"]:4d}/{v["dias"]} p_si {v["p_si"]} p_no {v["p_no"]} dif {v["diferencia"]} ic90 {v["ic90"]} auc {v["auc"]} mitades {v["mitad1"]}/{v["mitad2"]} pasa {v["pasa"]}')
print(out["base"])
