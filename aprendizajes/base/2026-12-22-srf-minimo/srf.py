"""Umbral de SRF «material»: solo lo sabido al cierre de D. Tensión = definición única del motor."""
import sys,numpy as np,pandas as pd
B=sys.argv[1]+'/'
import io,contextlib
src=open(B+'2026-12-21-tension-regimen-nuevo/regimen.py').read().split("PER = {")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
dl=sp.diff(); T=((sp>=0)&((sp>=5)|(dl>=2))); T=T.where(sp.notna())
print('ultimo',sp.dropna().index[-1].date(),'repo max',repo.idxmax().date(), 'unidad sp',sp.dropna().tail(3).tolist())
E_=E['clase']
def resumen(m,ini,fin):
    d=[x for x in idx[m.fillna(False).values] if pd.Timestamp(ini)<=x<=pd.Timestamp(fin)]
    n1=[];n3=[];of=[];on=[];t0=[]
    for x in d:
        i=idx.get_loc(x); s=T.iloc[i+1:i+4]
        if len(s)<3 or s.isna().any(): continue
        t0.append(bool(T.iloc[i])); n1.append(bool(s.iloc[0])); n3.append(bool(s.any()))
        nx=E_.index[E_.index>x][:3]
        if len(nx)==3: of.append(E_.loc[nx].isin(['off','lateral bajista']).sum()>=2)
    f=lambda v:f'{100*np.mean(v):.0f}%' if v else '—'
    return f'n={len(n1):3d} tenso D {f(t0)} D+1 {f(n1)} algún D+1..3 {f(n3)} lado off {f(of)}'
bins=[(-1,0.0001),(0.0001,0.1),(0.1,1),(1,2),(2,5),(5,10),(10,999)]
for a,b in (('2025-12-11','2026-12-18'),('2024-01-01','2025-12-10')):
    print(a,b)
    for lo,hi in bins: print(f'  SRF {lo:g}–{hi:g} bn', resumen((repo>lo)&(repo<=hi) if lo>=0 else repo<=hi,a,b))
    for u in (0.5,1,2,3,5,10):
        nm=~cal.values.astype(bool); nm=pd.Series(nm,index=idx)
        print(f'  ≥{u}', resumen(repo>=u,a,b),'| sin calendario',resumen((repo>=u)&nm,a,b),'| <',resumen(repo<u,a,b))
print(repo['2026-11-15':].round(3)[lambda s:s>0].to_string())
