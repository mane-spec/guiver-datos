"""Uso: python3 -I h1.py <aprendizajes/base> <carpeta velas H1>"""
import glob
exec(open('medir.py').read().split("res = {}\nif __name__")[0])
H = sys.argv[2]; S = {'S&P': 'SP500.', 'Nasdaq': 'NAS100.', 'AUDJPY': 'AUDJPY-STD', 'NZDJPY': 'NZDJPY-STD', 'GBPAUD': 'GBPAUD-STD', 'AUDNZD': 'AUDNZD-STD'}
per = {'nov24-10dic25': ('2024-11-01', '2025-12-10'), 'A': ('2025-12-11', '2026-12-11')}
for n, p in S.items():
    fs = glob.glob(f'{H}/{p}_H1_*.csv')
    if not fs: print(n, 'sin archivo'); continue
    h = pd.read_csv(fs[0], sep='\t'); h.index = pd.to_datetime(h['<DATE>'] + ' ' + h['<TIME>'], format='%Y.%m.%d %H:%M:%S'); h = h[h.index >= '2024-10-01']
    dia = h.index.normalize(); cie = h.groupby(dia)['<CLOSE>'].last(); m = h[h.index.hour == 15]; med = m['<OPEN>']; med.index = med.index.normalize()
    for q, (a, b) in per.items():
        R = {}
        for g, ds in (('tension', D1), ('normal', C0)):
            r = []
            for d in ds:
                i = idx.get_loc(d)
                if not (pd.Timestamp(a) <= d <= pd.Timestamp(b)) or i + 3 >= len(idx): continue
                e = idx[i + 1:i + 4]
                if d not in cie.index or any(x not in cie.index for x in e) or e[0] not in med.index: continue
                o = med[e[0]]; r.append([o / cie[d] - 1] + [cie[x] / o - 1 for x in e])
            R[g] = np.array(r) * 100
        t, c = R['tension'], R['normal']; out = []
        for k, lab in enumerate(('antes', 'D+1', 'D+2', 'D+3')):
            x, y = t[:, k] > 0, c[:, k] > 0; dr = rng.choice(y, (10000, len(x))).mean(1)
            out.append(f"{lab} sube {100*x.mean():.0f}/{100*y.mean():.0f} med {np.median(t[:,k]):+.2f}/{np.median(c[:,k]):+.2f} p{(abs(dr-y.mean())>=abs(x.mean()-y.mean())-1e-9).mean():.3f}")
        print(n, q, f'n{len(t)}/{len(c)}', ' | '.join(out))
