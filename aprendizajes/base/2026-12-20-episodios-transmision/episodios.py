"""Momento del episodio (PREREGISTRO.md). Uso: python3 -I episodios.py <aprendizajes/base> <referencia_dias_v21.csv> <salida.json> [contar]"""
import sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-20-filtro-variables-liquidez/filtro.py').read().split('# objetivo y controles')[0]
src = src.replace("B = sys.argv[1].rstrip('/') + '/'; FT = B + '2026-12-19-funding-tension/'; _s = sys.argv[2]", "FT = B + '2026-12-19-funding-tension/'")
exec(src)
idx = D.index; R2 = D['R2'].astype(bool)
fomc = set()
cal = json.load(open(B + '2026-12-18-datos-opciones-calendario/calendario.json')) if False else None
# fechas de decisión del FOMC 2021–2023 (calendario oficial de la Fed)
FOMC = ['2021-11-03','2021-12-15','2022-01-26','2022-03-16','2022-05-04','2022-06-15','2022-07-27','2022-09-21','2022-11-02','2022-12-14',
        '2023-02-01','2023-03-22','2023-05-03','2023-06-14','2023-07-26','2023-09-20','2023-11-01','2023-12-13']
for f in FOMC:
    j = idx.searchsorted(pd.Timestamp(f))
    for k in (j, j + 1):
        if k < len(idx): fomc.add(idx[k])
E = pd.DataFrame({'R2': R2}, index=idx)
E['nuevo'] = E['R2'] & ~E['R2'].shift(1, fill_value=False)
E['ep'] = E['nuevo'].cumsum().where(E['R2'])
E['dia_ep'] = E.groupby('ep').cumcount() + 1
E.loc[~E['R2'], 'dia_ep'] = np.nan
E['fomc'] = E.index.isin(list(fomc))
cal_d = ((mec > 0) | (V['fin_trimestre'] > 0) | (V['fecha_impuestos'] > 0))
E['cal'] = np.asarray(cal_d, dtype=bool)
M = E[(E.index >= '2021-10-01') & (E.index <= '2023-12-31') & ~E['fomc']]
d1 = M[M['dia_ep'] == 1]; d2 = M[M['dia_ep'] >= 2]; ctl = M[M['cal'] & ~M['R2']]
cuenta = {"episodios_dia1": int(len(d1)), "dias_2_o_mas": int(len(d2)), "episodios_con_dia2": int(d2['ep'].nunique()), "control_calendario_sin_tension": int(len(ctl))}
print(cuenta)
if len(sys.argv) > 4 and sys.argv[4] == 'contar': sys.exit()
sp = fred('2026-12-18-base-historica/datos/SP500.csv').dropna()
spi = sp.reindex(idx).ffill()
ret = (spi.shift(-2) / spi.shift(1) - 1) * 100          # cierre D−1 → cierre D+2
lab = pd.read_csv(sys.argv[2], parse_dates=['fecha']).set_index('fecha')['nota'].reindex(idx)
nota3 = lab + lab.shift(-1) + lab.shift(-2)
M = M.assign(off=(ret.reindex(M.index) < 0).astype(float).where(ret.reindex(M.index).notna()),
             off2=(nota3.reindex(M.index) < 0).astype(float).where(nota3.reindex(M.index).notna()), ret=ret.reindex(M.index))
d1 = M[M['dia_ep'] == 1]; d2 = M[M['dia_ep'] >= 2]; ctl = M[M['cal'] & ~M['R2']]
rng = np.random.default_rng(20261220)
def mide(col):
    a = d1.groupby('ep')[col].mean(); b = d2.groupby('ep')[col].mean()
    eps = sorted(set(a.index) | set(b.index)); bs = []
    for _ in range(2000):
        s = rng.choice(eps, len(eps)); aa = a.reindex(s).dropna(); bb = b.reindex(s).dropna()
        if len(aa) and len(bb): bs.append(bb.mean() - aa.mean())
    return {"off_dia1": round(a.mean(), 3), "off_dia2_o_mas": round(b.mean(), 3), "dif_2_menos_1": round(b.mean() - a.mean(), 3),
            "ic90": [round(np.percentile(bs, 5), 3), round(np.percentile(bs, 95), 3)], "off_control_calendario": round(ctl[col].mean(), 3),
            "n_dia1": int(a.notna().sum()), "n_ep_dia2": int(b.notna().sum())}
out = {"cuenta": cuenta, "sp500_D-1_a_D+2": mide('off'), "nota_v21_D_a_D+2": mide('off2'),
       "ret_medio": {"dia1": round(d1['ret'].mean(), 3), "dia2_o_mas": round(d2['ret'].mean(), 3), "control": round(ctl['ret'].mean(), 3)}}
r = out["sp500_D-1_a_D+2"]
out["aprueba"] = bool(cuenta["episodios_dia1"] >= 12 and r["dif_2_menos_1"] >= 0.10 and r["ic90"][0] > 0 and r["off_dia1"] < r["off_control_calendario"])
json.dump(out, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
