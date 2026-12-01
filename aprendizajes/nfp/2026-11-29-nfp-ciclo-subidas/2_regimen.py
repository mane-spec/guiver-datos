import pandas as pd, numpy as np
df=pd.read_csv('datos/tabla_nfp.csv'); ff=pd.read_csv('datos/ffr.csv'); F=dict(zip(ff.mes,ff.ffr))
def g(t,k):
    x=(pd.Timestamp(t)+pd.DateOffset(months=k)).strftime('%Y-%m'); return F.get(x)
def reg(d):
    if d>='2026-08-01': return 'subidas'   # FedWatch hawkish: subidas sep/oct-26 y se espera otra en dic
    f0=g(d,0); fb=g(d,-3) or 0.25; fa=g(d,3)
    if f0>fb+0.01 or (fa is not None and fa>f0+0.01): return 'subidas'
    if f0<fb-0.01 or (fa is not None and fa<f0-0.01): return 'bajadas'
    return 'pausa'
df['regimen']=[reg(d) for d in df.fecha]
df=df[~df.fecha.between('2020-03-01','2021-06-30')].dropna(subset=['eq_dia'])
df['caida_nfp']=df.nfp_prev-df.nfp
def R(x,lab):
    return dict(grupo=lab,n=len(x),d2y=round(x.d2y_dia.mean(),1),p2y_baja=round((x.d2y_dia<0).mean(),2),
      bolsa_dia=round(x.eq_dia.mean(),2),mediana=round(x.eq_dia.median(),2),p_cae05=round((x.eq_dia<=-0.5).mean(),2),
      p_sube=round((x.eq_dia>0).mean(),2),ndx=round(x.ndx_dia.mean(),2),sem=round(x.eq_sem.mean(),2))
o=[]
for r in ['subidas','pausa','bajadas']:
    s=df[df.regimen==r]
    o+=[R(s[s.baja],f'{r} · NFP<anterior'),R(s[~s.baja],f'{r} · NFP≥anterior'),R(s[s.caida_nfp>=75],f'{r} · NFP cae ≥75k')]
print(pd.DataFrame(o).to_string(index=False)); print()
s=df[(df.regimen=='subidas')&df.baja]
for lab,x in [('2Y −5 pb o más',s[s.d2y_dia<=-5]),('2Y entre −4 y +4',s[s.d2y_dia.abs()<5]),('2Y +5 pb o más',s[s.d2y_dia>=5])]:
    print(R(x,'subidas+NFP<ant · '+lab))
print()
for r in ['subidas','pausa','bajadas']:
    s=df[df.regimen==r]; print(r,'corr(Δ2Y,bolsa)=',round(s.d2y_dia.corr(s.eq_dia),2),'n',len(s))
print()
print(df[(df.regimen=='subidas')&df.baja][['fecha','nfp','nfp_prev','d2y_dia','eq_dia','ndx_dia','eq_sem']].round(2).to_string(index=False))
df.to_csv('datos/tabla_nfp_v2.csv',index=False)
