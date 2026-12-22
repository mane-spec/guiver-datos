import json, numpy as np, pandas as pd
R=pd.read_pickle('/tmp/w/R.pkl');D=pd.read_pickle('/tmp/w/D2.pkl');res={}
src=open('nivel.py').read()
# coeficientes congelados en dic-2025 aplicados al último año
c=src.split("R = pd.DataFrame(r)")[0].replace("if k not in cache: cache[k] = ajusta(k)","K0 = min(k, D.index.searchsorted(pd.Timestamp('2025-12-10')))\n    if k not in cache: cache[k] = ajusta(K0)").replace('.year < 2024','.year < 2026 and D.index[i] < pd.Timestamp("2025-12-11")')
ns={};exec(c,ns);Q=pd.DataFrame(ns['r']).set_index('f');y=Q.y.values
tb=lambda a:(int(a.sum()),int(y[a].sum()),int((1-y[a]).sum()+y[~a].sum()))
res['congelado dic-25 (avisos, aciertos, errores)']={'D50':tb((Q.D>=.5).values),'D30':tb((Q.D>=.3).values),'E50':tb((Q.E>=.5).values),'E30':tb((Q.E>=.3).values),'brier D':round(((Q.D-y)**2).mean(),4),'brier E':round(((Q.E-y)**2).mean(),4)}
# ¿el crédito de la semana anterior añade algo a D?
z=pd.read_csv('../2026-12-18-base-historica/datos/BAMLH0A0HYM2.csv');hy=pd.Series(pd.to_numeric(z.iloc[:,1],errors='coerce').values,pd.to_datetime(z.iloc[:,0])).dropna()*100
import glob
q=pd.concat([pd.read_csv(p) for p in sorted(glob.glob('/home/user/guiver-datos/paquete/*/series.csv'))]);q=q[q.serie=='BAMLH0A0HYM2'];h2=pd.Series(pd.to_numeric(q.valor,errors='coerce').values,pd.to_datetime(q.fecha)).dropna().groupby(level=0).last()*100
hy=h2.combine_first(hy);hy=hy[hy.index.dayofweek<5]
def f(d):
    a=hy[hy.index<d-pd.Timedelta(days=d.dayofweek)]; return a.iloc[-1]-a.iloc[-6]>=15 if len(a)>6 else False
for n,T in(('último año',R[R.index>='2025-12-11']),('2025',R[(R.index>='2025')&(R.index<'2025-12-11')])):
    a=np.array([f(d) for d in T.index]);res['crédito +15 '+n]={'con: real / D (%)':(round(100*T.y[a].mean()),round(100*T.D[a].mean()),int(a.sum())),'sin':(round(100*T.y[~a].mean()),round(100*T.D[~a].mean()),int((~a).sum()))}
W=R[(R.index>='2026-11-02')];y=W.y.values;res['nov-dic']={k:(int(a.sum()),int(y[a].sum()),int((1-y[a]).sum()+y[~a].sum())) for k,a in(('informe',(W.inf==1).values),('D50',(W.D>=.5).values),('D30',(W.D>=.3).values),('E50',(W.E>=.5).values),('E30',(W.E>=.3).values))}
A=R[(R.index>='2025-12-11')&(R.y==1)&(R.inf==0)];res['las 14']=[(str(i.date()),round(100*a.D),round(100*a.E)) for i,a in A.iterrows()]
print(json.dumps(res,ensure_ascii=False,indent=1,default=str));json.dump(res,open('resultados_extra.json','w'),ensure_ascii=False,indent=1,default=str)
