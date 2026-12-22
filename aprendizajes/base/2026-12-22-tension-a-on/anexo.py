exec(open('medir.py').read().split("res = {}\nif __name__")[0])
v = CANi['HY'][0]; C_ = [d for d in C0 if d >= CORTE]; a_ = [d for d in al if d >= CORTE]
def pct(ds, a, b):
    x = np.array([v.iloc[idx.get_loc(d) + b] - v.iloc[idx.get_loc(d) + a] for d in ds if idx.get_loc(d) + b < len(idx)]); return len(x), f"baja {100*(x<0).mean():.0f} igual {100*(x==0).mean():.0f} sube {100*(x>0).mean():.0f} media {100*x.mean():.1f} pb"
for a, b in ((-1, 0), (0, 1), (1, 3), (0, 3)): print('HY', a, b, 'alivio', pct(a_, a, b), '| control', pct(C_, a, b))
def show(n, ds, h, c, cols=('on_lat', 'off_lat', 'on', 'off', 'S&P', 'Nasdaq', 'AUDJPY')):
    Z, C = tab(ds, h), tab(c, h); print(n)
    if not len(Z): return
    for col in cols: print('  ', col, {p or 'T': tuple(medir(Z, C, col, p).values()) for p in (None, 'A', 'B')})
show('pico D+2..4', idx[pico.values & ok], 1, C0)
for nom, p0, p1 in (('B', '2018-04-03', '2025-12-10'), ('A', '2025-12-11', '2026-12-10')):
    f = lambda ds: [d for d in ds if pd.Timestamp(p0) <= d <= pd.Timestamp(p1)]
    for q, ds in (('tension', f(D1)), ('normal', f(C0))): print(nom, q, len(ds), 'ambos suben %.0f ambos bajan %.0f' % (100*np.mean([sube(d) for d in ds]), 100*np.mean([baja(d) for d in ds])))
dur = {d: int(((ep == ep[d]) & T).sum()) for d in al}; sm = {d: repo[(ep == ep[d]) & T].max() for d in al}
pos = pd.Series(idx, index=idx).groupby(idx.to_period('M')).cumcount() + 1; d10f = d10.ffill()
show('SRF usado', [d for d in al if sm[d] >= 1], 0, C0); show('sin SRF', [d for d in al if sm[d] < 1], 0, C0)
show('1-2 dias', [d for d in al if dur[d] <= 2], 0, C0); show('3+ dias', [d for d in al if dur[d] > 2], 0, C0)
show('inicio de mes', [d for d in al if pos[d] <= 5], 0, C0); show('resto', [d for d in al if pos[d] > 5], 0, C0)
bj = lambda d: d10f[d] < d10f.shift(1)[ini[ep[d]]]
show('10a bajando', [d for d in al if bj(d)], 0, C0); show('10a subiendo', [d for d in al if not bj(d)], 0, C0)
Z = tab(idx[pico.values & ok]); print(Z[['fecha', 'clases', 'S&P', 'AUDJPY']].to_string())
