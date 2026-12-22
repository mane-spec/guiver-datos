exec(open('comun.py').read())
for nom,a,b in (('2018-10dic25','2018-04-03','2025-12-10'),('desde 11dic25','2025-12-11','2026-12-31')):
    m=(idx>=a)&(idx<=b)
    print(nom,'dias',m.sum(),'tensos',(T&m).sum(),'inicios',(T&~prev&m).sum(),'alivios',(alivio&m).sum(),'sin FOMC',(alivio&m&~fomc).sum(),'con cal',(alivio&m&~fomc&cal).sum(),'pico',(pico&m&~fomc).sum())
print(alivio[alivio].index.year.value_counts().sort_index().to_dict())
i=[d.date().isoformat() for d in idx[(alivio&(idx>=CORTE)).values]]; print(i)
print(sp[sp.index>='2026-11-01'].to_string())
