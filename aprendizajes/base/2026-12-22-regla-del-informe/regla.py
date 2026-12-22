"""H1 con la regla del informe (PREREGISTRO.md). Uso: python3 -I regla.py <aprendizajes/base>"""
import sys, json
B = sys.argv[1].rstrip('/') + '/'
src = open(B + '2026-12-21-tension-regimen-nuevo/regimen.py').read()
src = src.split("res = {}; casos = []")[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
exec(src)
tgp = (tg - top) * 100
spb = sp   # ya en pb (rebote.py)
cond = {'R1 presión del informe': (sp >= 0) & ((tgp >= 0) | (repo >= 1)),
        'R2 tenso P-065': (spb >= 5) | (spb.diff() >= 2),
        'R2b tenso P-065 con SOFR>=IORB (hallado al revisar casos)': (sp >= 0) & ((spb >= 5) | (spb.diff() >= 2)),
        'T0 SOFR>=IORB (referencia)': sp >= 0}
res = {}; casos = []
for per, (a, b) in PER.items():
    ok = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b)) & ~idx.isin(list(fx))
    for nom, cnd in cond.items():
        cnd = cnd.fillna(False); d1 = cnd & ~cnd.shift(1, fill_value=False)
        Z = pd.DataFrame([r for r in (fila(d) for d in idx[(d1 & ok).values]) if r])
        C = pd.DataFrame([r for r in (fila(d) for d in idx[(~cnd & ok).values]) if r])
        if len(Z) < 3: res[f'{per} | {nom}'] = {'n': len(Z)}; continue
        Z['srf_D'] = [float(repo.get(d, 0)) for d in Z.fecha]
        o = {col: medir(Z, C, col) for col in ('on_lat', 'off_lat')}
        if nom.startswith('R1'):
            for g, Zg in (('con SRF', Z[Z.srf_D >= 1]), ('sin SRF', Z[Z.srf_D < 1])):
                if len(Zg) >= 3: o[g] = {col: medir(Zg, C, col) for col in ('on_lat', 'off_lat')}
                else: o[g] = {'n': len(Zg)}
        res[f'{per} | {nom}'] = o
        if per.startswith('A'): casos += [dict(r, definicion=nom) for r in Z.to_dict('records')]
json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1, default=str)
pd.DataFrame(casos).to_csv('casos.csv', index=False)
print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
