s=open('capas.py').read().split("json.dump(res")[0].replace("AQUI = os.path.dirname(os.path.abspath(__file__))","AQUI='.'"); import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(s)
a=c['crédito +15 pb'].shift(1).reindex(fu.index).dropna().astype(bool); b=fu.reindex(a.index); p=fu.shift(1).reindex(a.index).fillna(False).astype(bool)
for y_ in (2024,2025,2026): q=a.index.year==y_; print(y_,'tras crédito',int(b[q&a].sum()),int((q&a).sum()),'sin',int(b[q&~a].sum()),int((q&~a).sum()))
for v in (True,False): print('funding ya tenso',v,int(b[a&(p==v)].sum()),int((a&(p==v)).sum()),'sin crédito',int(b[~a&(p==v)].sum()),int((~a&(p==v)).sum()))
print([str(x.date()) for x in a.index[a]])
