import pandas as pd, numpy as np
m=pd.concat([pd.read_csv(f) for f in ['datos/mkt_2016_2018.csv','datos/mkt_2019_2021.csv','datos/mkt_2022_2023.csv','datos/mkt_2024_2026.csv']])
m['date']=pd.to_datetime(m['date']); m=m.drop_duplicates('date').sort_values('date').set_index('date')
p=pd.read_csv('datos/payems.csv',parse_dates=['date']).set_index('date')['v']; ch=p.diff()
ff=pd.read_csv('datos/ffr.csv'); ff=dict(zip(ff.mes,ff.ffr))
fechas=open('datos/fechas.txt').read().split()
# primeras lecturas 2026 (Investing): actual, previous
fp={'2026-02-11':(130,48),'2026-03-06':(-92,126),'2026-04-03':(178,-133),'2026-05-08':(115,185),'2026-06-05':(172,179),'2026-07-02':(57,129),'2026-08-07':(-23,20),'2026-09-04':(162,21),'2026-10-02':(29,133)}
def ref(d):
    if d=='2025-11-20': return pd.Timestamp('2025-09-01')
    t=pd.Timestamp(d); r=(t-pd.offsets.MonthBegin(1)) if t.day>1 else t; r=pd.Timestamp(t.year,t.month,1)-pd.offsets.MonthBegin(1); return r
def val(col,d,k):
    s=m[col].dropna(); idx=s.index
    if k==0: return s.get(d,np.nan)
    if k<0: b=idx[idx<d]; return s[b[-1]] if len(b) else np.nan
    a=idx[idx>d]; return s[a[k-1]] if len(a)>=k else np.nan
rows=[]
for d in fechas:
    t=pd.Timestamp(d); r=ref(d)
    a,b=ch.get(r,np.nan),ch.get(r-pd.offsets.MonthBegin(1),np.nan)
    mes=t.strftime('%Y-%m'); m6=(t-pd.DateOffset(months=6)).strftime('%Y-%m')
    f0,f6=ff.get(mes),ff.get(m6,0.25)
    reg='subidas' if f0>f6+0.01 else ('bajadas' if f0<f6-0.01 else 'pausa')
    if d>='2026-10-01': reg='subidas'
    o={'fecha':d,'ref':r.strftime('%Y-%m'),'nfp':a,'nfp_prev':b,'regimen':reg}
    if d in fp: o['nfp1'],o['prev1']=fp[d]
    for c,n in [('SP500','sp'),('NASDAQ100','ndx')]:
        x0=val(c,t,-1); x1=val(c,t,0); x5=val(c,t,5)
        if np.isnan(x1): x1=np.nan
        o[n+'_dia']=(x1/x0-1)*100; o[n+'_sem']=(x5/x1-1)*100 if not np.isnan(x1) else (x5/x0-1)*100
    y0=val('DGS2',t,-1); y1=val('DGS2',t,0); y5=val('DGS2',t,5)
    o['d2y_dia']=(y1-y0)*100; o['d2y_sem']=(y5-y0)*100
    rows.append(o)
df=pd.DataFrame(rows)
df['eq_dia']=df.sp_dia.fillna(df.ndx_dia); df['eq_sem']=df.sp_sem.fillna(df.ndx_sem)
df['baja']=df.nfp<df.nfp_prev
df.to_csv('datos/tabla_nfp.csv',index=False)
covid=df.fecha.between('2020-03-01','2021-06-30')
d=df[~covid]
def res(g,lab):
    g=g.dropna(subset=['eq_dia'])
    return dict(grupo=lab,n=len(g),d2y_dia=g.d2y_dia.mean().round(1),pct_2y_baja=(g.d2y_dia<0).mean().round(2),
      eq_dia=g.eq_dia.mean().round(2),pct_eq_cae05=(g.eq_dia<=-0.5).mean().round(2),pct_eq_sube=(g.eq_dia>0).mean().round(2),
      eq_sem=g.eq_sem.mean().round(2),pct_sem_cae1=(g.eq_sem<=-1).mean().round(2),ndx_dia=g.ndx_dia.mean().round(2))
out=[]
for reg in ['subidas','pausa','bajadas','todos']:
    g=d if reg=='todos' else d[d.regimen==reg]
    out+= [res(g[g.baja],reg+' · NFP<anterior'),res(g[~g.baja],reg+' · NFP≥anterior')]
print(pd.DataFrame(out).to_string(index=False))
print()
# correlación 2Y vs bolsa el día por régimen
for reg in ['subidas','pausa','bajadas']:
    g=d[d.regimen==reg].dropna(subset=['eq_dia','d2y_dia'])
    print(reg,'corr(Δ2Y, bolsa día)=',round(g.d2y_dia.corr(g.eq_dia),2),'n=',len(g))
print()
# dentro de subidas con NFP<anterior: según si el 2Y baja o no
g=d[(d.regimen=='subidas')&d.baja].dropna(subset=['eq_dia'])
for lab,s in [('2Y baja',g[g.d2y_dia<0]),('2Y sube o igual',g[g.d2y_dia>=0])]:
    print(lab,len(s),'bolsa día',round(s.eq_dia.mean(),2),'semana',round(s.eq_sem.mean(),2),'caídas≤-0.5%',(s.eq_dia<=-0.5).sum())
print()
print(df[(df.regimen=='subidas')][['fecha','ref','nfp','nfp_prev','baja','d2y_dia','eq_dia','ndx_dia','eq_sem','d2y_sem']].round(2).to_string(index=False))
