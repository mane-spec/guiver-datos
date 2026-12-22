"""Tabla diaria: tensión, neto del Tesoro por familia (con letras) y lo conocido cada domingo. Uso: base.py <base> <paquete>"""
import sys, glob, os
import numpy as np, pandas as pd
BASE, PAQ = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
FT = BASE + '/2026-12-19-funding-tension/datos/'
t = pd.read_csv(FT + 'nyfed_tipos.csv', parse_dates=['fecha'])
pv = lambda c: t.pivot_table(index='fecha', columns='tipo', values=c, aggfunc='first')
T, P1, P25, P75, P99, V = (pv(c) for c in ('tasa', 'p1', 'p25', 'p75', 'p99', 'volumen_bn'))
io = pd.read_csv(BASE + '/2026-12-18-base-historica/datos/IORB.csv'); io.columns = ['f', 'v']; io = io.assign(f=pd.to_datetime(io.f), v=pd.to_numeric(io.v, errors='coerce')).dropna().set_index('f').v
ser = pd.read_csv(PAQ + '/2026-12-18/series.csv'); x = ser[(ser.serie == 'IORB')]; x = pd.Series(pd.to_numeric(x.valor, errors='coerce').values, pd.to_datetime(x.fecha)).dropna(); io = x.combine_first(io)
D = pd.DataFrame({'sofr': T.SOFR, 'tgcr': T.TGCR, 'effr': T.EFFR, 'p75': P75.SOFR, 'p99': P99.SOFR, 'vol': V.SOFR}).dropna(subset=['sofr'])
D['iorb'] = io.reindex(D.index, method='ffill'); D = D[D.index >= '2021-07-29']
for c in ('sofr', 'tgcr', 'effr', 'p75', 'p99'): D[c] = ((D[c] - D.iorb) * 100).round(1)
D['ch'] = D.sofr.diff().round(1); D['Y'] = ((D.sofr >= 0) & ((D.sofr >= 5) | (D.ch >= 2))).astype(int)
o = pd.read_csv(FT + 'nyfed_operaciones.csv', parse_dates=['fecha'])
D['srf'] = (o[o.tipo == 'Repo'].groupby('fecha').aceptado.sum() / 1e9).reindex(D.index).fillna(0)
D['rrp'] = (o[(o.tipo == 'Reverse Repo') & (o.plazo == 'Overnight')].groupby('fecha').aceptado.sum() / 1e9).reindex(D.index)
c = pd.read_csv(FT + 'dts_caja.csv', parse_dates=['record_date'])
a = c[c.account_type == 'Treasury General Account (TGA) Closing Balance'].set_index('record_date').open_today_bal
b = c[c.account_type.isin(['Treasury General Account (TGA)', 'Federal Reserve Account'])].set_index('record_date').close_today_bal
g = pd.to_numeric(pd.concat([b, a]), errors='coerce').dropna().sort_index() / 1000; D['tga'] = g[~g.index.duplicated(keep='last')].reindex(D.index, method='ffill')
# emisión: fiscaldata del paquete (con PHM) y, fuera de su periodo, estudio ronda6 / TreasuryDirect con PHM estimado (ruta 3b)
F = pd.concat([pd.read_csv(p, low_memory=False) for p in sorted(glob.glob(PAQ + '/*/subastas.csv'))]).drop_duplicates('cusip issue_date'.split(), keep='last')
n = lambda s: pd.to_numeric(s, errors='coerce') / 1e9
F = pd.DataFrame({'cusip': F.cusip, 'iss': pd.to_datetime(F.issue_date), 'mat': pd.to_datetime(F.maturity_date), 'ann': pd.to_datetime(F.announcemt_date), 'of': n(F.offering_amt), 'acc': n(F.total_accepted), 'soma': n(F.soma_accepted), 'phm': n(F.est_pub_held_mat_by_type_amt), 'fam': np.where(F.security_type == 'Bill', 'L', 'C'), 'term': F.security_term})
R = pd.read_csv(BASE + '/2026-12-19-ronda6-tesoro-boj-gamma/datos/subastas.csv')
R = pd.DataFrame({'cusip': R.cusip, 'iss': pd.to_datetime(R.issue_date), 'mat': pd.to_datetime(R.maturity_date), 'of': n(R.offering_amt), 'acc': n(R.total_accepted), 'soma': n(R.soma_accepted), 'fam': np.where(R.security_type == 'Bill', 'L', 'C'), 'term': R.security_term})
Q = pd.concat([pd.read_csv(p, low_memory=False) for f in ('subastas_td', 'anunciadas_td') for p in sorted(glob.glob(PAQ + f'/*/{f}.csv'))])
Q = pd.DataFrame({'cusip': Q.cusip, 'iss': pd.to_datetime(Q.issueDate).dt.normalize(), 'mat': pd.to_datetime(Q.maturityDate).dt.normalize(), 'ann': pd.to_datetime(Q.announcementDate).dt.normalize(), 'of': n(Q.offeringAmount), 'acc': n(Q.totalAccepted) if 'totalAccepted' in Q else np.nan, 'soma': n(Q.somaAccepted) if 'somaAccepted' in Q else np.nan, 'fam': np.where(Q.type.isin(['Bill', 'CMB']), 'L', 'C'), 'term': Q.securityTerm}).sort_values('acc').drop_duplicates(['cusip', 'iss'], keep='first')
E = pd.concat([F, Q, R]).drop_duplicates(['cusip', 'iss'], keep='first').sort_values('iss')
E = E.assign(vm=E.acc.fillna(E.of) - E.soma.fillna(0))
ven = E.groupby(['mat', 'fam']).vm.sum().unstack().fillna(0); of = E.groupby(['iss', 'fam']).of.sum().unstack().fillna(0); ph = E.groupby(['iss', 'fam']).phm.max().unstack()
def hab(d, idx):                      # vencimiento en festivo → siguiente sesión
    i = idx.searchsorted(d); return idx[i] if i < len(idx) else d
fut = pd.bdate_range(D.index[-1] + pd.Timedelta(days=1), '2027-01-15'); IDX = D.index.append(fut)
v2 = ven.groupby([hab(d, IDX) for d in ven.index]).sum()
for f in 'LC':
    o_, v_ = of[f].reindex(D.index).fillna(0), v2[f].reindex(D.index).fillna(0); h = ph[f].reindex(D.index)
    D['of' + f] = o_; D['net' + f] = (o_ - np.where((h > 0), h, v_)).round(1)
D['net'] = D.netL + D.netC
pm = D.index.to_period('M'); D['fin'] = np.r_[pm[:-1] != pm[1:], False]; D['ini'] = np.r_[False, pm[1:] != pm[:-1]]
q = {hab(pd.Timestamp(y, m, 15), IDX) for y in range(2021, 2028) for m in (1, 4, 6, 9, 12)}; D['tax'] = [d in q for d in D.index]
D['dow'] = D.index.dayofweek
lun = D.index - pd.to_timedelta(D.dow, unit='D'); D['kd'] = np.clip(np.searchsorted(D.index, lun) - 2, 0, None)     # última sesión con SOFR publicado el domingo
D.to_pickle('/tmp/w/D.pkl'); E.to_pickle('/tmp/w/E.pkl')
if __name__ == '__main__':
    A = D[D.index >= '2025-12-11']; print(len(A), A.Y.sum(), D.index[-1])
    A = A.assign(inf=(A.fin | (A.netC >= 20)), inf2=(A.fin | A.tax | (A.net >= 20)))
    for k in ('inf', 'inf2'): print(k, A[k].sum(), (A[k] & (A.Y == 1)).sum())
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 300); pd.set_option('display.max_columns', 40)
    print(A[(A.Y == 1)][['dow', 'sofr', 'ch', 'tgcr', 'p99', 'srf', 'rrp', 'netL', 'netC', 'net', 'fin', 'ini', 'tax', 'inf', 'inf2']].to_string())
