import urllib.request, json
UA = "GuiverResearch-datos/1.0 (+github actions; estudio caso a caso)"
U = ["https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL,PAYEMS&vintage_date=2018-03-01&cosd=2014-03-01&coed=2018-03-01",
     "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL,PAYEMS&vintage_date=2018-03-01,2018-03-01",
     "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL&vintage_date=2018-03-01&cosd=2014-03-01&coed=2018-03-01",
     "https://fred.stlouisfed.org/graph/fredgraph.csv?id=ICSA&vintage_date=2018-03-01&cosd=2014-03-01",
     "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL&vintage_date=2006-01-05&cosd=2002-01-01",
     "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=CPIAUCSL,PAYEMS&vintage_date=2018-03-01,2018-03-01&cosd=2014-03-01"]
out = {}
for u in U:
    try: b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60).read(); out[u] = b[:300].decode("utf-8", "replace") + f" ... [{len(b)} bytes]"
    except Exception as e: out[u] = str(e)
json.dump(out, open("sonda2.json", "w"), indent=1); print(json.dumps(out, indent=1))
