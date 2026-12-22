import sys
import os
src=open(os.path.dirname(os.path.abspath(__file__))+'/comparar.py').read().split("res = {}; W =")[0]
exec(src)
MI=INF.copy(); ns=ini&(INF==0); per=np.array([Y[max(prev(i,False),0)] for i in range(len(S))])
def g(a,b,c): 
    z=c&(S>=a)&(S<=b)&~np.isnan(pb); return f"{int(Y[z].sum())}/{int(z.sum())}"
for a,b in(('2022-01-01','2022-12-31'),('2023-01-01','2023-12-31'),('2024-01-01','2024-12-31'),('2025-01-01','2025-12-10'),('2025-12-11','2026-12-18')):
    n=full['netc'].values; print(a[:7],'fin mes',g(a,b,fin),'cupones≥20',g(a,b,INF==1),'fin sin cup',g(a,b,fin&(n<20)),'primer día solo',g(a,b,ns),'primer día todos',g(a,b,ini),'nada',g(a,b,(INF==0)&~ini),'nada+persist',g(a,b,(INF==0)&~ini&(per==1)),'persist en marcado',g(a,b,(INF==1)&(per==1)))
def br(m,u,a,b,di=False):
    e=[];av=ac=0
    for i,d in enumerate(S):
        if d<pd.Timestamp(a) or d>pd.Timestamp(b) or np.isnan(pb[i]): continue
        p=P(i,m,u,di)[0]; e.append((p-Y[i])**2); av+=p>=.3; ac+=(p>=.3)*Y[i]
    return round(np.mean(e),4),f"{int(ac)}/{int(av)}"
for a,b in(('2023-01-01','2024-12-31'),('2025-01-01','2025-12-10'),('2025-12-11','2026-12-18')):
    print(a,'marca informe',br(MI,False,a,b),'informe+persist',br(MI,True,a,b),'línea',br(M,True,a,b),'diaria informe',br(MI,True,a,b,True),'diaria línea',br(M,True,a,b,True))
