"""Opciones y transmisión (PREREGISTRO_transmision_opciones.md). Uso: python3 -I transmision_opciones.py <aprendizajes/base> <salida.json>"""
import sys, json, os
import numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; _s = sys.argv[2]
exec(open(AQ + 'funding.py').read().split('# comprobación con el zip')[0])
rng = np.random.default_rng(20261221)
lab = pd.read_csv(B + '2026-12-18-etiqueta-v2/dias_v21.csv', parse_dates=['fecha']).set_index('fecha').sort_index()
baa = fred('2026-12-18-caso-a-caso/datos/BAA10Y.csv')
OP = B + '2026-12-18-datos-opciones-calendario/'
def ser(n): return pd.read_csv(OP + n + '.csv', parse_dates=['fecha']).set_index('fecha')['valor'].astype(float).sort_index()
vix, v3, v9, vv, sk = ser('vix'), ser('vix3m'), ser('vix9d'), ser('vvix'), ser('skew')
vix = vix.reindex(v3.index).dropna(); v3 = v3.reindex(vix.index); vv = vv.reindex(vix.index).ffill(); sk = sk.reindex(vix.index).ffill()  # solo sesiones con VIX y VIX3M
ts = np.log(vix / v3); med = lambda s: s > s.rolling(250).median().shift(1)
v9a = v9.reindex(vix.index)
S = pd.DataFrame({'ts': med(ts), 'dv5': np.log(vix).diff(5) > 0, 'v9': (v9a > vix).where(v9a.notna()), 'vvix': med(vv).reindex(vix.index), 'skew': med(sk).reindex(vix.index)}).astype(float)[ts.rolling(250).median().shift(1).notna()]
T = D[['R1', 'R2', 'R3']].join(lab[['rv']], how='inner'); T['calma'] = ~(T['R1'] | T['R2'] | T['R3']); T['bl'] = np.arange(len(T)) // 20
T['rv3'] = T['rv'] + T['rv'].shift(-1) + T['rv'].shift(-2); b = baa.reindex(T.index); T['cred'] = b.shift(-2) - b.shift(1); lv = np.log(vix.reindex(T.index)); T['vixs'] = lv.shift(-2) - lv.shift(1)
Sv = S.shift(1).reindex(T.index)            # señal del cierre de D−1
for c in S.columns: T['s_' + c] = Sv[c]
T = T.dropna(subset=['rv3', 's_ts'])
def prueba(reg, sen, obj):
    Z = T.dropna(subset=[obj, sen]); y = {'rv3': Z['rv3'] < 0, 'cred': Z['cred'] > 0, 'vixs': Z['vixs'] > 0}[obj].values.astype(float); s = Z[sen].values.astype(bool); r = Z[reg].values.astype(bool); c = Z['calma'].values; bl = Z['bl'].values
    f = lambda m: float(y[m].mean()) if m.sum() else np.nan
    e = {'n_tenso_nervioso': int((r & s).sum()), 'n_tenso_tranquilo': int((r & ~s).sum()), 'tenso_nervioso': round(f(r & s), 3), 'tenso_tranquilo': round(f(r & ~s), 3), 'calma_nervioso': round(f(c & s), 3), 'calma_tranquilo': round(f(c & ~s), 3)}
    ub = np.unique(bl); ix = [np.where(bl == u)[0] for u in ub]; d1 = []; d2 = []
    for _ in range(3000):
        i = np.concatenate([ix[j] for j in rng.integers(0, len(ub), len(ub))]); yy, ss, rr, cc = y[i], s[i], r[i], c[i]
        if min((rr & ss).sum(), (rr & ~ss).sum(), (cc & ss).sum(), (cc & ~ss).sum()) == 0: continue
        a = yy[rr & ss].mean() - yy[rr & ~ss].mean(); d1.append(a); d2.append(a - (yy[cc & ss].mean() - yy[cc & ~ss].mean()))
    e['dif'] = round(e['tenso_nervioso'] - e['tenso_tranquilo'], 3); e['p'] = round(float((np.array(d1) <= 0).mean()), 4)
    e['dif_de_dif'] = round(e['dif'] - (e['calma_nervioso'] - e['calma_tranquilo']), 3); e['p_dif_de_dif'] = round(float((np.array(d2) <= 0).mean()), 4)
    return e
res = {'dias': len(T), 'desde': str(T.index.min().date()), 'hasta': str(T.index.max().date())}
res['principal_R2_bolsa'] = prueba('R2', 's_ts', 'rv3'); res['principal_R2_bolsa']['aprueba'] = bool(res['principal_R2_bolsa']['p'] < 0.05)
res['secundarias'] = {f'{reg}_{obj}': prueba(reg, 's_ts', obj) for reg in ('R2', 'R1', 'R3') for obj in ('rv3', 'cred', 'vixs') if not (reg == 'R2' and obj == 'rv3')}
res['exploratorio_R2_bolsa'] = {c: prueba('R2', 's_' + c, 'rv3') for c in ('dv5', 'v9', 'vvix', 'skew')}
json.dump(res, open(_s, 'w'), indent=1, ensure_ascii=False)
print(res['dias'], res['desde'], res['hasta']); print('PRINCIPAL', res['principal_R2_bolsa'])
for k in ('secundarias', 'exploratorio_R2_bolsa'):
    for a, e in res[k].items(): print(a, e)
