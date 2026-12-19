"""Ronda 4 (PREREGISTRO_ronda4.md): índice compuesto a pesos iguales + réplicas + calibración de v6.9.
Uso: python3 -I ronda4.py <carpeta aprendizajes/base> <salida.json>"""
import sys, json, math
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
B = sys.argv[1].rstrip('/') + '/'; SAL = sys.argv[2]
rng = np.random.default_rng(20261219)
def fred(p):
    s = pd.read_csv(B + p); s.columns = ['f', 'v']; s['f'] = pd.to_datetime(s['f']); s['v'] = pd.to_numeric(s['v'], errors='coerce')
    return s.dropna().set_index('f')['v'].sort_index()
CC = '2026-12-18-caso-a-caso/datos/'; FX = '2026-12-18-cesta-fx/datos/'; GL = '2026-12-19-gli-ciclo/datos/'
lab = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
lab = lab[lab.index <= '2026-12-11']
vix = fred(CC + 'VIXCLS.csv'); nq = fred(CC + 'NASDAQCOM.csv'); g2 = fred(CC + 'DGS2.csv'); baa = fred(CC + 'BAA10Y.csv')
wti = fred(CC + 'DCOILWTICO.csv'); wti = wti[wti > 0]; nfci = fred(CC + 'NFCI.csv')
fx = {}
for k, inv in (('DEXUSEU', 1), ('DEXJPUS', 0), ('DEXUSUK', 1), ('DEXCAUS', 0), ('DEXSZUS', 0), ('DEXUSAL', 1)):
    s = fred(FX + k + '.csv'); fx[k] = -np.log(s) if inv else np.log(s)
usd = pd.concat(fx, axis=1).dropna().mean(axis=1)
G = {s: fred(GL + s + '.csv') for s in ('WALCL', 'WTREGEN', 'RRPONTSYD', 'ECBASSETSW', 'JPNASSETS', 'DEXUSEU', 'DEXJPUS')}
sem = G['WALCL'].index; af = lambda s: s.reindex(sem.union(s.index)).ffill().reindex(sem)
gli = (G['WALCL'] - af(G['WTREGEN']) - af(G['RRPONTSYD']).fillna(0) * 1000 + af(G['ECBASSETSW']) * af(G['DEXUSEU']) + af(G['JPNASSETS']) * 100 / af(G['DEXJPUS'])).dropna()
gli = gli[gli.index >= '2008-01-01']; gli13 = (np.log(gli) - np.log(gli).shift(13)).dropna()
rv21 = np.log(nq).diff().rolling(21).std() * math.sqrt(252) * 100
vrp = (vix ** 2 - rv21.reindex(vix.index, method='ffill') ** 2).dropna()

def hist(s, t, n):
    i = s.index.searchsorted(t, side='right'); return s.iloc[max(0, i - n):i]
per = lab.index.to_period('W-FRI'); ns = lab['nota'].groupby(per).sum()
ult = pd.Series(lab.index, index=lab.index).groupby(per).max()
filas = []
semanas = list(ns.index)
for j in range(1, len(semanas)):
    p = semanas[j]; t = ult[semanas[j - 1]]; tw = t - pd.Timedelta(days=7); r = {'semana': p, 't': t}
    v = hist(vix, t, 252); r['s1'] = -(v <= v.iloc[-1]).mean() if len(v) > 200 else np.nan
    q = hist(nq, t, 200); r['s2'] = math.log(q.iloc[-1] / q.mean()) if len(q) == 200 else np.nan
    n60 = hist(lab['nota'], t, 60); r['s3'] = n60.mean() if len(n60) == 60 else np.nan
    h = hist(g2, t, 64); r['s4'] = -(h.iloc[-1] - h.iloc[0]) if len(h) == 64 else np.nan
    u = hist(usd, t, 64); r['s5'] = -(u.iloc[-1] - u.iloc[0]) if len(u) == 64 else np.nan
    o = hist(wti, t, 64); r['s6'] = math.log(o.iloc[-1] / o.iloc[0]) if len(o) == 64 else np.nan
    b = hist(baa, t, 21); r['s7'] = -(b.iloc[-1] - b.iloc[0]) if len(b) == 21 else np.nan
    x = hist(vrp, t, 252); r['s8'] = (x <= x.iloc[-1]).mean() if len(x) > 200 else np.nan
    g = hist(gli13, tw, 1); r['s9'] = g.iloc[-1] if len(g) else np.nan
    f = hist(nfci, tw, 5); r['s10'] = -(f.iloc[-1] - f.iloc[0]) if len(f) == 5 else np.nan
    filas.append(r)
W = pd.DataFrame(filas).set_index('semana'); SE = [f's{i}' for i in range(1, 11)]
Z = pd.DataFrame(index=W.index)
for c in SE:  # estandarizar con el pasado (expansivo, mínimo 104 semanas), recortar a ±3
    x = W[c]; mu = x.expanding(104).mean().shift(1); sd = x.expanding(104).std().shift(1)
    Z[c] = ((x - mu) / sd).clip(-3, 3)
W['C'] = Z.mean(axis=1).where(Z.notna().sum(axis=1) >= 6)
W['nsen'] = Z.notna().sum(axis=1); W['anio'] = W['t'].dt.year.where(W['t'].dt.month < 12, W['t'].dt.year)  # año del viernes
W['anio'] = [p.end_time.year for p in W.index]
W['bloque'] = (np.arange(len(W)) // 4)
ALFA = 0.05 / 3

def evaluar(Zd, nombre, peso=None):
    Zd = Zd.dropna(subset=['C', 'mov']); Zd = Zd[Zd['mov'] != 0].copy(); Zd['y'] = (Zd['mov'] > 0).astype(int)
    Zd['w'] = 1.0 if peso is None else Zd[peso]
    pred = []
    for Y in range(2012, 2027):
        tr = Zd[Zd['anio'] < Y]; te = Zd[Zd['anio'] == Y]
        if len(te) == 0 or len(tr) < 100: continue
        m = LogisticRegression(C=1e4).fit(tr[['C']], tr['y'], sample_weight=tr['w'])
        const = float(np.average(tr['y'], weights=tr['w'])); b = float(m.coef_[0][0])
        p = m.predict_proba(te[['C']])[:, 1] if b > 0 else np.full(len(te), const)
        pred.append(pd.DataFrame({'p': p, 'const': const, 'b': max(b, 0), 'y': te['y'], 'w': te['w'], 'mov': te['mov'], 'bloque': te['bloque'], 'anio': Y, 'C': te['C']}, index=te.index))
    P = pd.concat(pred)
    def bloque_stats(P):
        w = P['w'].values; y = P['y'].values
        bc = (P['const'].values - y) ** 2; b5 = (0.5 - y) ** 2
        ref = bc if np.average(bc, weights=w) <= np.average(b5, weights=w) else b5
        gan = (ref - (P['p'].values - y) ** 2) * w
        return gan, w, float(np.average(bc, weights=w)), float(np.average((P['p'].values - y) ** 2, weights=w))
    gan, w, bconst, bmod = bloque_stats(P)
    bl = P['bloque'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
    gs = np.array([gan[i].sum() for i in ix]); ws = np.array([w[i].sum() for i in ix])
    kk = rng.integers(0, len(ub), (2000, len(ub))); bb = gs[kk].sum(1) / ws[kk].sum(1)
    ret = np.clip(2 * (P['p'] - P['const']) / 0.2, -1, 1) * P['mov']
    def sub(mask):
        if mask.sum() == 0: return None
        return {'n': int(mask.sum()), 'mejora_brier': round(float(gan[mask].sum() / w[mask].sum()), 5), 'tamaño': round(float(ret[mask].mean()), 4),
                'on_real': round(float(np.average(P['y'][mask], weights=w[mask])), 3)}
    a = P['anio'].values
    arriba = (P['p'] > P['const']).values; y = P['y'].values
    # acuerdo «por encima de la base → on»; tabla 2x2
    t11 = (arriba & (y == 1)).sum(); t10 = (arriba & (y == 0)).sum(); t01 = (~arriba & (y == 1)).sum(); t00 = (~arriba & (y == 0)).sum()
    cal = np.polyfit(P['p'], P['y'], 1, w=np.sqrt(w))[0] if P['p'].std() > 1e-9 else float('nan')
    e = {'n': int(len(P)), 'brier_modelo': round(bmod, 5), 'brier_constante': round(bconst, 5), 'brier_moneda': 0.25,
         'mejora_brier': round(float(gan.sum() / w.sum()), 5), 'p': round(float((bb <= 0).mean()), 4), 'ic90': [round(float(np.quantile(bb, .05)), 5), round(float(np.quantile(bb, .95)), 5)],
         '2012_19': sub(a <= 2019), '2020_26': sub(a >= 2020), '2018_26': sub(a >= 2018),
         'pendiente_calibracion': round(float(cal), 2), 'b_medio': round(float(P['b'].mean()), 3),
         'rango_p': [round(float(P['p'].min()), 3), round(float(P['p'].max()), 3)],
         'on_si_indice_alto': round(float(t11 / max(t11 + t10, 1)), 3), 'on_si_indice_bajo': round(float(t01 / max(t01 + t00, 1)), 3),
         'n_alto': int(t11 + t10), 'n_bajo': int(t01 + t00),
         'acierto': round(float(np.average((P['p'] > .5) == (y == 1), weights=w)), 3), 'siempre_on': round(float(np.average(y, weights=w)), 3)}
    # terciles del índice (descriptivo)
    q = pd.qcut(P['C'], 3, labels=['bajo', 'medio', 'alto']); e['on_por_tercil_C'] = {k: round(float(P['y'][q == k].mean()), 3) for k in ('bajo', 'medio', 'alto')}
    e['aprueba'] = bool(e['p'] < ALFA and e['2012_19']['mejora_brier'] > 0 and e['2020_26']['mejora_brier'] > 0 and 0.5 <= e['pendiente_calibracion'] <= 1.5
                        and e['2012_19']['tamaño'] > 0 and e['2020_26']['tamaño'] > 0)
    print(nombre, json.dumps(e, ensure_ascii=False), flush=True); return e

res = {'señales_disponibles_desde': {c: str(W.loc[Z[c].notna(), 't'].min().date()) for c in SE}, 'A': {}, 'B': {}, 'C': {}}
# A1 semana siguiente
Z1 = W.copy(); Z1['mov'] = ns.reindex(Z1.index); res['A']['A1_semana'] = evaluar(Z1, 'A1')
# A3 tres semanas
fut3 = ns[::-1].rolling(3).sum()[::-1]; Z3 = W.copy(); Z3['mov'] = fut3.reindex(Z3.index); res['A']['A3_tres_semanas'] = evaluar(Z3, 'A3')
# A2 cada día
Dd = lab[['nota', 'clase']].copy(); Dd['semana'] = Dd.index.to_period('W-FRI')
Dd = Dd.join(W[['C', 'anio', 'bloque']], on='semana'); Dd['mov'] = Dd['nota']
Dd['peso'] = Dd['clase'].map({'on': 2, 'off': 2, 'lateral alcista': 1, 'lateral bajista': 1, 'plano': 0.5})
res['A']['A2_dia'] = evaluar(Dd.dropna(subset=['anio']), 'A2', 'peso')
# señal a señal dentro del índice (descriptivo): correlación con el lado de la semana, 2012–26
d = {}
for c in SE:
    zz = pd.concat([Z[c], np.sign(ns.reindex(Z.index))], axis=1).dropna(); zz = zz[[p.end_time.year >= 2012 for p in zz.index]]
    d[c] = round(float(np.corrcoef(zz.iloc[:, 0], zz.iloc[:, 1])[0, 1]), 3)
res['A']['correlacion_señal_lado_semana_2012_26'] = d

# B1 viernes de vencimiento, 1996–2011, cesta de sustitución
TF = '2026-12-19-tanda-final-lado/datos/'
A = pd.concat({k: fred(TF + k + '.csv') for k in ('NASDAQCOM', 'DEXJPUS', 'DEXUSAL')}, axis=1).dropna()
zf = lambda r: r / r.rolling(60).std().shift(1)
proxy = ((zf(np.log(A.NASDAQCOM).diff()) + zf(np.log(A.DEXUSAL * A.DEXJPUS).diff())) / 2).dropna()
def opex(idx): return np.array([(d.weekday() == 4 and 15 <= d.day <= 21) for d in idx])
def dif_boot(y, m, grupos):
    ug = np.unique(grupos); ix = [np.where(grupos == u)[0] for u in ug]; out = []
    for _ in range(2000):
        i = np.concatenate([ix[j] for j in rng.integers(0, len(ug), len(ug))])
        if m[i].sum() == 0: continue
        out.append(y[i][m[i]].mean() - y[i][~m[i]].mean())
    return np.array(out)
for nom, a, b in (('1996_2011', '1996-01-01', '2011-12-31'), ('1986_1995', '1986-01-01', '1995-12-31')):
    s = proxy[(proxy.index >= a) & (proxy.index <= b)]; s = s[s != 0]
    if len(s) < 500: continue
    y = (s > 0).values.astype(float); m = opex(s.index); bb = dif_boot(y, m, s.index.to_period('W-FRI').astype(str).values)
    res['B'][f'B1_vencimiento_{nom}'] = {'n_venc': int(m.sum()), 'on_vencimiento': round(float(y[m].mean()), 3), 'on_resto': round(float(y[~m].mean()), 3), 'p_una_cola': round(float((bb >= 0).mean()), 4)}
# comprobación: mismo cálculo con la v2.1 2012–26 (la pista original)
s = lab['nota'][(lab.index >= '2012-01-01')]; s = s[s != 0]; y = (s > 0).values.astype(float); m = opex(s.index)
res['B']['B1_original_v21_2012_26'] = {'n_venc': int(m.sum()), 'on_vencimiento': round(float(y[m].mean()), 3), 'on_resto': round(float(y[~m].mean()), 3)}
# B2 tras FOMC (D+1..D+2), 2007–2017 y 2018–26
cal = pd.read_csv(B + '2026-12-18-datos-opciones-calendario/calendario.csv', parse_dates=['fecha']).set_index('fecha')
n = lab['nota']; fut2 = (n.shift(-1) + n.shift(-2)); fomc = cal['fomc'].reindex(n.index).fillna(0).astype(bool)
for nom, a, b in (('2007_2017', '2007-01-01', '2017-12-31'), ('2018_2026', '2018-01-01', '2026-12-31')):
    k = (n.index >= a) & (n.index <= b) & fut2.notna().values & (fut2.values != 0)
    y = (fut2[k] > 0).values.astype(float); m = fomc[k].values; bb = dif_boot(y, m, n.index[k].to_period('M').astype(str).values)
    res['B'][f'B2_tras_fomc_{nom}'] = {'n_fomc': int(m.sum()), 'on_tras_fomc': round(float(y[m].mean()), 3), 'on_resto': round(float(y[~m].mean()), 3), 'p_una_cola': round(float((bb >= 0).mean()), 4)}
print(json.dumps(res['B'], ensure_ascii=False, indent=1))

# C calibración de v6.9
h = pd.read_csv(B + '2026-12-19-motor7-vs-v69/dias_ampliado.csv', parse_dates=['fecha']).set_index('fecha')
h = h.join(lab['nota']); h = h.dropna(subset=['nota']); h = h[h['nota'] != 0]; y = (h['nota'] > 0).astype(float)
pv = h['v69_on'] / (h['v69_on'] + h['v69_off']); pm = h['m7_on'] / (h['m7_on'] + h['m7_off'])
br = lambda p: round(float(((p - y) ** 2).mean()), 4)
res['C'] = {'dias': int(len(h)), 'on_real': round(float(y.mean()), 3), 'v69_tal_cual': br(pv), 'v69_encogido_0.5': br(0.55 + 0.5 * (pv - 0.55)), 'v69_encogido_0.25': br(0.55 + 0.25 * (pv - 0.55)),
            'constante_0.55': br(pd.Series(0.55, index=y.index)), 'moneda': 0.25, 'motor7_tal_cual': br(pm), 'acierto_lado_v69': round(float(((pv > .5) == (y == 1)).mean()), 3),
            'rango_p_v69': [round(float(pv.min()), 2), round(float(pv.max()), 2)]}
print(json.dumps(res['C'], ensure_ascii=False, indent=1))
json.dump(res, open(SAL, 'w'), ensure_ascii=False, indent=1, default=str)

# ---- Anexo (PREREGISTRO_off_fuerte.md): lado de los días fuertes ----
F = Dd.dropna(subset=['anio']).copy(); F = F[F['clase'].isin(['on', 'off'])]; F['y'] = (F['clase'] == 'off').astype(int)
F['vixp'] = -W['s1'].reindex(F['semana']).values; F['postfomc'] = (fomc.shift(1).fillna(False) | fomc.shift(2).fillna(False)).reindex(F.index).values
res['off_fuerte'] = {'dias_fuertes_2012_26': int((F['anio'] >= 2012).sum()), 'off_entre_fuertes_2012_26': round(float(F.loc[F['anio'] >= 2012, 'y'].mean()), 3)}
for nom, col, signo in (('V1_indice', 'C', -1), ('V2_vix', 'vixp', 1)):
    Fd = F.dropna(subset=[col]); pred = []
    for Y in range(2012, 2027):
        tr = Fd[Fd['anio'] < Y]; te = Fd[Fd['anio'] == Y]
        if len(te) == 0 or len(tr) < 60: continue
        m = LogisticRegression(C=1e4).fit(tr[[col]], tr['y']); const = tr['y'].mean(); b = m.coef_[0][0]
        p = m.predict_proba(te[[col]])[:, 1] if b * signo > 0 else np.full(len(te), const)
        pred.append(pd.DataFrame({'p': p, 'const': const, 'y': te['y'], 'bloque': te['bloque'], 'anio': Y, 'x': te[col]}, index=te.index))
    P = pd.concat(pred); gan = ((P['const'] - P['y']) ** 2 - (P['p'] - P['y']) ** 2).values
    bl = P['bloque'].values; ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]
    gs = np.array([gan[i].sum() for i in ix]); nn = np.array([len(i) for i in ix]); kk = rng.integers(0, len(ub), (2000, len(ub))); bb = gs[kk].sum(1) / nn[kk].sum(1)
    a = P['anio'].values; q = pd.qcut(P['x'], 3, labels=['bajo', 'medio', 'alto'])
    e = {'n': int(len(P)), 'mejora_brier': round(float(gan.mean()), 5), 'p': round(float((bb <= 0).mean()), 4), 'mejora_2012_19': round(float(gan[a <= 2019].mean()), 5), 'mejora_2020_26': round(float(gan[a >= 2020].mean()), 5),
         'off_por_tercil': {k: round(float(P['y'][q == k].mean()), 3) for k in ('bajo', 'medio', 'alto')}, 'n_por_tercil': int((q == 'bajo').sum())}
    e['aprueba'] = bool(e['p'] < 0.025 and e['mejora_2012_19'] > 0 and e['mejora_2020_26'] > 0); res['off_fuerte'][nom] = e
G = F[F['anio'] >= 2012]
res['off_fuerte']['tras_fomc'] = {'n': int(G['postfomc'].sum()), 'off_tras_fomc': round(float(G.loc[G['postfomc'] == True, 'y'].mean()), 3), 'off_resto': round(float(G.loc[G['postfomc'] != True, 'y'].mean()), 3)}
print(json.dumps(res['off_fuerte'], ensure_ascii=False, indent=1))
json.dump(res, open(SAL, 'w'), ensure_ascii=False, indent=1, default=str)
