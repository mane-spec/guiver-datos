# uso: python3 -I candidata.py <carpeta REPORTES POR PARTES> <motor.py de main>
import json,sys,importlib.util,random,math
R,MP=sys.argv[1],sys.argv[2]
sp=importlib.util.spec_from_file_location('motor',MP); M=importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
h=json.load(open(R+'/registro/historial.json'))
fd=sorted(h['funding_dias'],key=lambda x:x['fecha'])
def pb(a,b): return None if a is None or b is None else round((a-b)*100)
est={};prev=None
for f in fd:
    si,ti=pb(f.get('sofr'),f.get('iorb')),pb(f.get('tgcr'),f.get('iorb'))
    if si is None: continue
    dl=None if prev is None else si-prev; prev=si
    fuerte= si>=10 or (f.get('srf_bn') or 0)>=1
    tenso= fuerte or si>=5 or (dl is not None and dl>=2)
    pres= tenso or (si>=0 and ti is not None and ti>=0)
    est[f['fecha']]=dict(L1=int(pres),L2=int(tenso),si=si,ti=ti)
RES={x['fecha']:x['resultado'] for w in h['semanas'] for x in w.get('resultados_rev',[])}
CAT=set(M.CATALIZADORES_CAJA); FUND={k for k,v in M.FONDO.items() if v[0]=='funding' and v[1]=='off'}

def prob(f,fuerza=0.2,c=None,tension=None):
    c=c or f['componentes']; t=f['modo'].startswith('tens') if tension is None else tension
    if fuerza!=0.2:
        k=fuerza/0.2; return M.probabilidades(k*(c['disp']+c['dir_off']+c['fondo_off']),k*(c['disp']+c['dir_on']+c['fondo_on']),t,f['confianza'],tuple(f['base']))
    return M.probabilidades(c['disp']+c['dir_off']+c['fondo_off'],c['disp']+c['dir_on']+c['fondo_on'],t,f['confianza'],tuple(f['base']))
rows=[];malos=0
for s_ in h['semanas']:
    for f in s_['factores_dias']:
        p=prob(f); ok=all(p[k]==f['prob'][k] for k in ('on','neu','off')); malos+=not ok
        if not ok: print('NO CUADRA',f['fecha'],f['prob'],{k:p[k] for k in ('on','neu','off')},f['modo'],f['confianza'],f['componentes'])
        rows.append(f)
print('días que no cuadran:',malos,'de',len(rows))

# ---------- liquidez
random.seed(7)
def auc(sc,y):
    pos=[s for s,t in zip(sc,y) if t]; neg=[s for s,t in zip(sc,y) if not t]
    if not pos or not neg: return None
    return sum((a>b)+0.5*(a==b) for a in pos for b in neg)/(len(pos)*len(neg))
def ic(sc,y,n=4000):
    v=[]
    for _ in range(n):
        ix=[random.randrange(len(y)) for _ in y]; a=auc([sc[i] for i in ix],[y[i] for i in ix])
        if a is not None: v.append(a)
    v.sort(); return v[int(.05*len(v))],v[int(.95*len(v))]
fechas=sorted(est)
def jueves_previo(fe, sem_obj):
    c=[d for d in fechas if d<sem_obj]   # el domingo solo se conoce hasta el jueves
    c=[d for d in c][:-1] if c and (__import__('datetime').date.fromisoformat(c[-1]).weekday()==4) else c
    return est[c[-1]] if c else None
D=[]
for s_ in h['semanas']:
    obj=s_['obj'][0]
    for f in s_['factores_dias']:
        fe=f['fecha']
        if fe not in est: continue
        j=jueves_previo(fe,obj); c=f['componentes']
        fund=[x for x in f['fondo'] if x in FUND]; cat=[x for x in f['direccion'] if x in CAT]
        pf=M.puntos_fondo(fund,False,False)['off']; pc=sum(M.DIRECCION[x][1] for x in cat)
        D.append(dict(fecha=fe,L1=est[fe]['L1'],L2=est[fe]['L2'],res=RES.get(fe),
            V0=f['prob']['off']-f['prob']['on'],V1=pf+pc,V2=(pf if (j and j['L1']) else 0)+pc,V3=(j['L1'] if j else 0),V4=pc,
            jL1=j['L1'] if j else None,cat=bool(cat),f=f))
out={'n':len(D),'L1':sum(d['L1'] for d in D),'L2':sum(d['L2'] for d in D),'variantes':{}}
print('\ndías con dato',len(D),'L1',out['L1'],'L2',out['L2'])
for v in ('V0','V1','V2','V3','V4'):
    o={}
    for L in ('L1','L2'):
        sc=[d[v] for d in D]; y=[d[L] for d in D]; a=auc(sc,y); lo,hi=ic(sc,y)
        o[L]=dict(auc=round(a,3),ic90=[round(lo,3),round(hi,3)])
    out['variantes'][v]=o; print(v,o)
# tabla 2x2: jueves con presión × catalizador
print('\ncelda (presión el jueves, catalizador ese día): n, L1, L2')
tab={}
for d in D:
    k=(d['jL1'],d['cat']); t=tab.setdefault(k,[0,0,0]); t[0]+=1; t[1]+=d['L1']; t[2]+=d['L2']
for k in sorted(tab,key=str): print(k,tab[k])
out['celdas']={str(k):v for k,v in tab.items()}
for d in D: print(d['fecha'],'L1',d['L1'],'L2',d['L2'],'V0',d['V0'],'V1',d['V1'],'V2',d['V2'],'jue',d['jL1'],'cat',d['cat'])

# ---------- cesta (mercado)
def brier3(p,o):
    t={'on':(1,0,0),'neu':(0,1,0),'off':(0,0,1)}[o]
    return sum((p[k]/100-t[i])**2 for i,k in enumerate(('on','neu','off')))
P=[f for f in rows if RES.get(f['fecha']) in ('on','neu','off')]
def med(fn): return round(sum(brier3(fn(f),RES[f['fecha']]) for f in P)/len(P),4)
def m2(f,fuerza=0.2):
    # tensión solo con 2.ª capa fuera del funding: sin ella, puntos de fondo en modo normal
    if not f['modo'].startswith('tens'): return prob(f,fuerza)
    otra=set(f['fondo'])&(set(M.CONFIRMA_TENSION)-{'srf_material','fails_subiendo_sobre_media','xeurbi_le_m5_ampliando3'})
    if otra: return prob(f,fuerza)
    ids=f['fondo'] if set(f['direccion'])&CAT else [i for i in f['fondo'] if i not in M.FUNDING_CON_CATALIZADOR]
    pf=M.puntos_fondo(ids,False,False); c=dict(f['componentes'],fondo_off=pf['off'],fondo_on=pf['on'])
    return prob(f,fuerza,c,False)
cesta={'dias':len(P),'emitido':med(lambda f:f['prob']),'formula_actual':med(prob),'base_usada':med(lambda f:dict(zip(('on','neu','off'),f['base']))),
 'M1_fuerza_0.1':med(lambda f:prob(f,0.1)),'M2_tension_2a_capa_fuera_funding':med(m2),'M3_M1+M2':med(lambda f:m2(f,0.1))}
print('\ncesta',cesta)
def lado(fn):
    a=[(fn(f)['off']-fn(f)['on'],RES[f['fecha']]) for f in P]
    return {'inclinado_off':sum(x>0 for x,_ in a),'de_ellos_off':sum(x>0 and r=='off' for x,r in a),'inclinado_on':sum(x<0 for x,_ in a),'de_ellos_on':sum(x<0 and r=='on' for x,r in a)}
cesta['lado_emitido']=lado(lambda f:f['prob']); cesta['lado_M3']=lado(lambda f:m2(f,0.1)); print(cesta['lado_emitido'],cesta['lado_M3'])
out['cesta']=cesta; out['no_cuadran']=malos
json.dump(out,open('resultados.json','w'),ensure_ascii=False,indent=1)
