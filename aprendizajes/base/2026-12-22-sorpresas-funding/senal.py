"""Señal del informe (P-065) reconstruida para todo el año con lo que se sabía cada domingo; en las semanas reales, la emitida."""
import sys, glob, json, re
exec(open('base.py').read().split("if __name__")[0]); SEM, ARCH = sys.argv[3], sys.argv[4]
real, led = {}, {}
for p in sorted(glob.glob(ARCH + '/*/datos3.json') + glob.glob(SEM + '/*/datos3.json'), key=lambda x: x.split('/')[-2]):
    d3 = json.load(open(p)); pf = d3.get('presion_funding') or {}
    ven_ = set(re.findall(r'\d{4}-\d\d-\d\d', str(pf.get('ventana') or ''))) if pf.get('confirmada') else set()
    if d3['obj'][0] < '2026-11-02': continue
    for x in d3['resultado']['dias']:
        real[x['fecha']] = bool([t for t in x.get('traza_direccion', []) if t['id'] in ('settle_neto_absorcion20', 'fin_mes', 'fin_trimestre', 'tax_date') and t.get('pts', 0) > 0]) or x['fecha'] in ven_
# neto de las semanas reales según el propio informe (CONFIRMED): corrige el PHM estimado
for p in sorted(glob.glob(SEM + '/*/datos2.json')):
    d2 = json.load(open(p)); r = {}
    for l in d2['ledger']:
        if l.get('nnc_bn') is not None: r.setdefault(l['settlement'], {'L': 0, 'C': 0})['L' if l['familia'] in ('Bills', 'CMB') else 'C'] += l['nnc_bn']
    led.update(r)
for f, v in led.items():
    if pd.Timestamp(f) in D.index:
        D.loc[f, ['netL', 'netC']] = [v['L'], v['C']]
for f, a, b in (('2026-11-05', 27, 0), ('2026-11-10', 33, 0), ('2026-11-12', 23, 0), ('2026-11-03', 43, 0)): D.loc[f, ['netL', 'netC']] = [a, b]   # evidencia citada por el informe
D['net'] = D.netL + D.netC
dt_ = D.tgcr.diff(); N = len(D); ab = (D.net >= 20).values; sub = np.maximum(D.ch.fillna(0).values, dt_.fillna(0).values)
M, PR, SE = np.zeros(N, bool), np.zeros(N, bool), np.zeros(N, bool)
for i in range(30, N):
    k = D.kd.iloc[i]; s = slice(k - 9, k + 1); r = sub[s][ab[s]]
    SE[i] = (r >= 2).any() or (r >= 1).sum() >= 2
    PR[i] = D.sofr.iloc[k] >= 0 and (D.tgcr.iloc[k] >= 0 or D.srf.iloc[k + 1] >= 5)
    M[i] = (ab[i] and (SE[i] or PR[i])) or ((D.fin.iloc[i] or D.tax.iloc[i]) and PR[i])
D['PR'], D['SE'], D['sim'] = PR, SE, M
D['inf'] = [real.get(str(d.date()), m) for d, m in zip(D.index, M)]
D['mar'] = D.fin | D.tax | (D.net >= 20); D.to_pickle('/tmp/w/D2.pkl')
if __name__ == '__main__':
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 40)
    A = D[D.index >= '2025-12-11']; w = A[A.index.isin(pd.to_datetime(list(real)))]
    print('acuerdo simulada/emitida', (w.sim == w.inf).mean(), len(w)); print(w[w.sim != w.inf][['sofr', 'net', 'sim', 'inf']])
    for k in ('sim', 'inf', 'mar'): print(k, int(A[k].sum()), int((A[k] & (A.Y == 1)).sum()), '| nov-dic', int(w[k].sum()), int((w[k] & (w.Y == 1)).sum()), int(w.Y.sum()))
    A = A.assign(kn=[D.sofr.iloc[k] for k in A.kd], tgad=A.tga.diff().round(0), n5=A.net.rolling(5, min_periods=1).sum().round(0), prev=A.net.shift(1))
    print(A[(A.Y == 1)][['dow', 'sofr', 'ch', 'kn', 'srf', 'netL', 'netC', 'net', 'prev', 'n5', 'tgad', 'fin', 'ini', 'tax', 'PR', 'SE', 'inf', 'mar']].to_string())
    print(A[(A.Y == 0) & (A.mar | A.inf)][['dow', 'sofr', 'ch', 'kn', 'netL', 'netC', 'net', 'n5', 'tgad', 'fin', 'tax', 'PR', 'SE', 'inf', 'mar']].to_string())
