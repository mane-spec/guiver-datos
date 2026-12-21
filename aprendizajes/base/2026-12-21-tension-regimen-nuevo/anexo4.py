"""Anexo 4: placebo de ventanas y balance de los dealers. Uso: python3 -I anexo4.py <aprendizajes/base>"""
import sys, json, numpy as np, pandas as pd
exec(open('regimen.py').read().split("PER = {")[0])
cnd = cond['T0 SOFR>=IORB'].fillna(False); d1 = cnd & ~cnd.shift(1, fill_value=False)
F = pd.DataFrame([r for r in (fila(d) for d in idx[(idx >= pd.Timestamp('2019-01-01')) & ~idx.isin(list(fx))]) if r]).set_index('fecha')
F['d1'] = d1.reindex(F.index).values; F['cnd'] = cnd.reindex(F.index).values
def dif(a, b, col='off_lat'):
    W = F[(F.index >= a) & (F.index < b)]; Z = W[W.d1]; C = W[~W.cnd]
    if len(Z) < 8: return None, len(Z)
    pools = {k: g[col].mean() for k, g in C.groupby(['cal', 'bolsa'])}
    e = np.mean([pools.get((r.cal, r.bolsa), C[col].mean()) for _, r in Z.iterrows()])
    return round((Z[col].mean() - e) * 100), len(Z)
ven = []
for m in pd.date_range('2019-01-01', '2025-12-01', freq='MS'):
    dd, n = dif(m, m + pd.DateOffset(months=12))
    if dd is not None: ven.append({'inicio': str(m.date()), 'dif_off_lat': dd, 'n': n})
V = pd.DataFrame(ven); ref = V[V.inicio == '2025-12-01'].dif_off_lat.iloc[0]
prev = V[V.inicio < '2025-01-01']  # ventanas que no se solapan con dic-2025
out = {'dif_dic2025': int(ref), 'ventanas_previas_sin_solape': len(prev), 'previas_con_dif_>=_ref': int((prev.dif_off_lat >= ref).sum()),
       'max_previa': int(prev.dif_off_lat.max()), 'mediana_previa': float(prev.dif_off_lat.median()),
       'ultimas_ventanas': V.tail(14).to_dict('records')}
pdd = pd.DataFrame(json.load(open(B + '2026-12-19-funding-tension/datos/nyfed_pd.json'))['pd']['timeseries']); pdd['v'] = pd.to_numeric(pdd.value, errors='coerce')
pv = pdd.pivot_table(index='asofdate', columns='keyid', values='v'); pv.index = pd.to_datetime(pv.index) + pd.Timedelta(days=8)
s = pd.DataFrame({'repo': pv['PDSORA-UTSETTOT'], 'fails': pv['PDFTD-USTET'] + pv['PDFTR-USTET']})
for c in ('repo', 'fails'): s[c + '_alto'] = s[c] > s[c].rolling(52).median()
def ult(d): return s[s.index <= d].iloc[-1]
Z = F[F.d1].copy(); Z[['repo_alto', 'fails_alto']] = [[bool(ult(d).repo_alto), bool(ult(d).fails_alto)] for d in Z.index]
for per, (a, b, col) in {'A': ('2025-12-01', '2027-01-01', 'off_lat'), 'B': ('2019-01-01', '2025-12-01', 'on')}.items():
    z = Z[(Z.index >= a) & (Z.index < b)]
    out['dealers_' + per + '_' + col] = {f'{v}={x}': {'n': int((z[v] == x).sum()), '%': round(z[z[v] == x][col].mean() * 100) if (z[v] == x).any() else None}
                                         for v in ('repo_alto', 'fails_alto') for x in (True, False)}
json.dump(out, open('anexo4.json', 'w'), ensure_ascii=False, indent=1, default=str); print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
