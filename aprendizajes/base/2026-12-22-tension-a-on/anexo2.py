exec(open('medir.py').read().split("res = {}\nif __name__")[0])
def show(n, ds, h=0):
    ds=[d for d in ds if not fomc[d] and d>=pd.Timestamp('2018-04-03')]; Z, C = tab(ds, h), tab(C0, h); print(n)
    for col in ('on_lat','off_lat','on','off','S&P','AUDJPY'): print('  ', col, {p or 'T': [float(x) for x in medir(Z, C, col, p).values()] for p in (None,'A','B')})
z=[];m=[]
for e,g in sp[T].groupby(ep[T]):
    i=idx.get_loc(g.index[0]); mx=-99; hz=hm=False
    for j in range(i, min(i+60,len(idx))):
        s=sp.iloc[j]
        if j>i and ep.iloc[j]!=e: break
        mx=max(mx,s)
        if not hz and s<=-2: z.append(idx[j]); hz=True
        if not hm and mx>=3 and s<=mx/2: m.append(idx[j]); hm=True
show('cede <= -2 pb', z); show('mitad del pico', m)
R2=(sp>=0)&((sp>=5)|(sp.diff()>=2)); show('fin tension motor', idx[(~R2&R2.shift(1,fill_value=False)).values])
# D+1
def lado1(d):
    c=E.clase[ei[ei>d][0]] if (ei>d).any() else None; return c
for nom,a,b in (('B','2018-04-03','2025-12-10'),('A','2025-12-11','2026-12-10')):
    t=[d for d in D1 if pd.Timestamp(a)<=d<=pd.Timestamp(b)]; c=[d for d in C0 if pd.Timestamp(a)<=d<=pd.Timestamp(b)]
    for q,f in (('ambos bajan',baja),('ambos suben',sube),('cesta off/lat',lambda d:lado1(d) in('off','lateral bajista')),('cesta on/lat',lambda d:lado1(d) in('on','lateral alcista')),('cesta off fuerte',lambda d:lado1(d)=='off')):
        x=np.array([f(d) for d in t]);y=np.array([f(d) for d in c]);dr=rng.choice(y,(10000,len(x))).mean(1)
        print(nom,q,len(x),int(x.sum()),'%.0f vs %.0f (n %d) p %.4f'%(100*x.mean(),100*y.mean(),len(y),(abs(dr-y.mean())>=abs(x.mean()-y.mean())-1e-9).mean()))
best=[]
for s in pd.date_range('2018-05-01','2024-12-01',freq='MS'):
    f=s+pd.DateOffset(months=12); t=[d for d in D1 if s<=d<f]; c=[d for d in C0 if s<=d<f]
    if len(t)>=8 and len(c)>=8: best.append((round(100*(np.mean([baja(d) for d in t])-np.mean([baja(d) for d in c]))),str(s.date()),len(t)))
print('placebo D+1 ambos bajan:',len(best),sorted(best)[-4:])
