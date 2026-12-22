"""Uso: python3 -I medir.py <aprendizajes/base>"""
exec(open('comun.py').read())
rng = np.random.default_rng(22)
E = E[~E.index.duplicated()]
nota = E.nota; ei = E.index
A = lambda p: fred('2026-12-18-base-historica/datos/' + p + '.csv')
CAN = {'S&P': (A('SP500'), 1), 'Nasdaq': (A('NASDAQ100'), 1), 'VIX': (A('VIXCLS'), -1), 'AUDJPY': (aj, 1), 'dólar': (A('DTWEXBGS'), -1), '10 años': (A('DGS10'), 1), 'WTI': (A('DCOILWTICO'), 1), 'HY': (A('BAMLH0A0HYM2'), -1)}
CANi = {k: (v.reindex(idx.union(v.index)).ffill().reindex(idx), s) for k, (v, s) in CAN.items()}
ini = {}; 
for d in idx[(T & ~prev).values]: ini[ep[d]] = d
def fila(d, desde=0):
    i = idx.get_loc(d); nx = ei[ei > d][desde:desde + 3]
    if len(nx) < 3 or i < 5: return None
    c = E.loc[nx, 'clase']; o = {'fecha': d, 'on_lat': c.isin(['on', 'lateral alcista']).sum() >= 2, 'off_lat': c.isin(['off', 'lateral bajista']).sum() >= 2,
         'on': (c == 'on').any(), 'off': (c == 'off').any(), 'clases': ' / '.join(c), 'cal': bool(calb.iloc[i]),
         'bolsa': 'bajista' if spx_p.iloc[i - 1] < ma_p.iloc[i - 1] else 'alcista', 'per': 'A' if d >= CORTE else 'B'}
    for k, (v, s) in CANi.items():
        j = i + desde
        if j + 3 < len(idx) and not np.isnan(v.iloc[j]) and v.index[j + 3] <= CAN[k][0].index[-1]: o[k] = float(np.sign(v.iloc[j + 3] - v.iloc[j]) * s > 0)
        else: o[k] = np.nan
    return o
def tab(ds, desde=0): return pd.DataFrame([r for r in (fila(d, desde) for d in ds) if r])
def medir(Z, C, col, per=None):
    if per: Z = Z[Z.per == per]; C = C[C.per == per]
    Z = Z.dropna(subset=[col]); C = C.dropna(subset=[col])
    if len(Z) < 3 or len(C) < 8: return {'n': len(Z)}
    pools = {k: g[col].astype(float).values for k, g in C.groupby(['per', 'cal', 'bolsa'])}; pp = {k: g[col].astype(float).values for k, g in C.groupby('per')}
    e, dr = [], []
    for _, r in Z.iterrows():
        v = pools.get((r.per, r.cal, r.bolsa)); v = v if v is not None and len(v) >= 8 else pp.get(r.per, C[col].astype(float).values)
        e.append(v.mean()); dr.append(rng.choice(v, 10000))
    ob = Z[col].astype(float).mean() * 100; e = np.mean(e) * 100; sim = np.mean(dr, axis=0) * 100
    return {'n': len(Z), 'obs': round(ob), 'normal': round(e), 'dif': round(ob - e), 'p': round((np.abs(sim - e) >= abs(ob - e) - 1e-9).mean(), 4)}
ok = (idx >= '2018-04-03') & (~fomc.values)
rec = alivio.rolling(4).sum().fillna(0) > 0
limpio = ok & (~T).values & (~rec).values & sp.notna().values
nn = nota.reindex(idx)
acum = pd.Series(np.nan, index=idx)
for d in idx[alivio.values]:
    a = ini.get(ep[d]); acum[d] = nota[(ei >= a) & (ei <= d)].sum()
prev4 = nota.rolling(4).sum().reindex(idx)
D1 = idx[(T & ~prev).values & ok]
def sube(d):
    i = idx.get_loc(d)
    if i + 1 >= len(idx): return False
    return all(CANi[k][0].iloc[i + 1] > CANi[k][0].iloc[i] for k in ('AUDJPY', 'S&P'))
def baja(d):
    i = idx.get_loc(d)
    if i + 1 >= len(idx): return False
    return all(CANi[k][0].iloc[i + 1] < CANi[k][0].iloc[i] for k in ('AUDJPY', 'S&P'))
al = idx[alivio.values & ok]; C0 = idx[limpio]
G = {'H1 alivio': (al, 0, C0), 'H2 alivio con daño': (al[(acum[al] < 0).values], 0, C0[(prev4[C0] < 0).values]),
     '   (alivio sin daño)': (al[(acum[al] >= 0).values], 0, C0[(prev4[C0] >= 0).values]),
     'H3 aguanta (sube D+1)': ([d for d in D1 if sube(d)], 1, [d for d in C0 if sube(d)]), '   (cede: baja D+1)': ([d for d in D1 if baja(d)], 1, [d for d in C0 if baja(d)]),
     'H4 pico': (idx[pico.values & ok], 0, C0), '   (pico vs otros tensos)': (idx[pico.values & ok], 0, idx[(T & prev & ~pico).values & ok]),
     'H1 vs días aún tensos': (al, 0, idx[(T & prev).values & ok]), 'H1 en D+2..D+4': (al, 1, C0)}
res = {}
if __name__ == '__main__':
    for g, (z, h, c) in G.items():
        Z, C = tab(z, h), tab(c, h); res[g] = {}
        for col in ['on_lat', 'off_lat', 'on', 'off'] + list(CAN):
            res[g][col] = {p or 'total': medir(Z, C, col, p) for p in (None, 'A', 'B')}
        print('\n' + g)
        for col, v in res[g].items(): print(f'  {col:8}', ' | '.join(f"{p}: n{x['n']} {x.get('obs')}/{x.get('normal')} ({x.get('dif')}) p{x.get('p')}" for p, x in v.items()))
    json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1)
    Z = tab(al); Z['inicio'] = [ini[ep[d]].date() for d in Z.fecha]; Z['dias_tensos'] = [int(((ep == ep[d]) & T).sum()) for d in Z.fecha]
    Z['pico_pb'] = [sp[(ep == ep[d]) & T].max() for d in Z.fecha]; Z['srf_max'] = [round(repo[(ep == ep[d]) & T].max(), 1) for d in Z.fecha]
    Z['nota_episodio'] = [round(acum[d], 2) for d in Z.fecha]; Z['aud_3d'] = [round(ajr.get(d, np.nan), 2) for d in Z.fecha]
    Z.to_csv('casos_alivio.csv', index=False)
    print(Z[Z.per == 'A'][['inicio', 'fecha', 'dias_tensos', 'pico_pb', 'srf_max', 'nota_episodio', 'clases', 'aud_3d', 'bolsa', 'cal']].to_string())
