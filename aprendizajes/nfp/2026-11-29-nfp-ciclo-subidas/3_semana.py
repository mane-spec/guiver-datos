import pandas as pd, numpy as np
fs=['datos/mkt_2016_2018.csv','datos/mkt_2019_2021.csv','datos/mkt_2022_2023.csv','datos/mkt_2024_2026.csv','datos/pre_a.csv','datos/pre_b.csv']
m=pd.concat([pd.read_csv(f) for f in fs]); m['date']=pd.to_datetime(m['date'])
m=m.groupby('date').first().sort_index()
m['EQ']=m.SP500.where(m.SP500.notna(), np.nan)
t=pd.read_csv('datos/tabla_nfp_v2.csv')
def serie(c):
    s=m[c].dropna(); return s
def win(c,D,k):  # cierre del k-ésimo día hábil antes (k<0) o D (0)
    s=serie(c); i=s.index
    if k==0: return s.get(D,np.nan)
    b=i[i<D]; return s[b[k]] if len(b)>=-k else np.nan
rows=[]
for _,r in t.iterrows():
    D=pd.Timestamp(r.fecha); o={'fecha':r.fecha,'regimen':r.regimen,'baja':r.baja,'eq_dia':r.eq_dia,'eq_sem':r.eq_sem,'d2y_dia':r.d2y_dia}
    c='SP500' if not np.isnan(win('SP500',D,-5)) else 'NASDAQ100'
    # que el día -5 sea de verdad <= D-5 calendario (hay datos)
    p5=win(c,D,-5); p1=win(c,D,-1); p2=win(c,D,-2); p3=win(c,D,-3); p4=win(c,D,-4)
    o['pre4']=(p1/p5-1)*100      # 4 sesiones previas (normalmente lun-jue)
    for k,(a,b) in {'d-4':(p5,p4),'d-3':(p4,p3),'d-2':(p3,p2),'d-1':(p2,p1)}.items(): o[k]=(b/a-1)*100
    o['semana_total']=(win(c,D,0)/p5-1)*100 if not np.isnan(win(c,D,0)) else np.nan
    y5=win('DGS2',D,-5); y1=win('DGS2',D,-1); o['pre4_2y']=(y1-y5)*100
    n5=win('NASDAQ100',D,-5); n1=win('NASDAQ100',D,-1); o['pre4_ndx']=(n1/n5-1)*100
    rows.append(o)
x=pd.DataFrame(rows); x.to_csv('datos/tabla_semana.csv',index=False)
# referencia: semana normal de 4 sesiones = media incondicional aprox. usando todas las ventanas (no ideal)
def R(g,lab):
    return dict(grupo=lab,n=len(g),pre4=round(g.pre4.mean(),2),pre4_med=round(g.pre4.median(),2),p_pre_cae1=round((g.pre4<=-1).mean(),2),
      d4=round(g['d-4'].mean(),2),d3=round(g['d-3'].mean(),2),d2=round(g['d-2'].mean(),2),d1=round(g['d-1'].mean(),2),p_d1_cae05=round((g['d-1']<=-0.5).mean(),2),
      dia=round(g.eq_dia.mean(),2),sem_total=round(g.semana_total.mean(),2),pre_2y=round(g.pre4_2y.mean(),1),pre_ndx=round(g.pre4_ndx.mean(),2),post=round(g.eq_sem.mean(),2))
o=[]
for reg in ['subidas','pausa','bajadas','todos']:
    g=x if reg=='todos' else x[x.regimen==reg]
    o+=[R(g,reg+' · todas'),R(g[g.baja],reg+' · NFP<ant'),R(g[~g.baja],reg+' · NFP≥ant')]
pd.set_option('display.width',250)
print(pd.DataFrame(o).to_string(index=False))
s=x[x.regimen=='subidas']
print('\ncorr(pre4, dia) subidas', round(s.pre4.corr(s.eq_dia),2), '| corr(pre4_2y, d2y_dia)', round(s.pre4_2y.corr(s.d2y_dia),2))
# si la semana previa cayó >1%, ¿qué hizo el día NFP?
for lab,g in [('pre cae ≥1%',s[s.pre4<=-1]),('pre entre',s[(s.pre4>-1)&(s.pre4<1)]),('pre sube ≥1%',s[s.pre4>=1])]:
    print(lab,len(g),'dia',round(g.eq_dia.mean(),2),'p cae0.5',round((g.eq_dia<=-0.5).mean(),2),'post',round(g.eq_sem.mean(),2))
print(x[x.fecha>='2026-01-01'].round(2).to_string(index=False))
