"""Baja a datos/: subastas del Tesoro (fiscaldata), páginas de reuniones del BoJ y DIX/GEX de SqueezeMetrics."""
import urllib.request, json, os, time
UA = {"User-Agent": "GuiverResearch-datos/1.0 (bot; estudio ronda 6)"}
os.makedirs("datos", exist_ok=True); log = {}
def get(u, t=60): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
# 1. Tesoro
filas = []; pag = 1
campos = "cusip,security_type,security_term,auction_date,issue_date,maturity_date,offering_amt,total_accepted,soma_accepted,reopening"
try:
    while True:
        u = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
             f"?fields={campos}&filter=issue_date:gte:1979-01-01&sort=issue_date&page[size]=10000&page[number]={pag}")
        js = json.loads(get(u, 120)); filas += js["data"]
        if pag >= int(js["meta"]["total-pages"]): break
        pag += 1; time.sleep(1)
    with open("datos/subastas.csv", "w") as f:
        cs = campos.split(","); f.write(campos + "\n")
        for r in filas: f.write(",".join(str(r.get(c, "")).replace(",", " ") for c in cs) + "\n")
    log["tesoro"] = f"{len(filas)} subastas"
except Exception as e: log["tesoro"] = "ERROR " + str(e)[:200]
# 2. BoJ: páginas oficiales con las fechas de reunión (se guardan en bruto y se leen después)
urls = {"boj_calendario": "https://www.boj.or.jp/en/mopo/mpmsche_minu/index.htm", "boj_pasadas": "https://www.boj.or.jp/en/mopo/mpmsche_minu/past.htm"}
for a in range(2011, 2027):
    urls[f"boj_minu_{a}"] = f"https://www.boj.or.jp/en/mopo/mpmsche_minu/minu_{a}/index.htm"
    urls[f"boj_deci_{a}"] = f"https://www.boj.or.jp/en/mopo/mpmdeci/mpr_{a}/index.htm"
for k, u in urls.items():
    try: open(f"datos/{k}.htm", "wb").write(get(u)); log[k] = "ok"
    except Exception as e: log[k] = "ERROR " + str(e)[:120]
    time.sleep(1)
# 3. SqueezeMetrics (autorizado por Mario el 19-dic-2026 solo para este estudio)
try: open("datos/squeezemetrics_dix.csv", "wb").write(get("https://squeezemetrics.com/monitor/static/DIX.csv")); log["squeezemetrics"] = "ok"
except Exception as e: log["squeezemetrics"] = "ERROR " + str(e)[:200]
json.dump(log, open("datos/descarga.json", "w"), indent=1); print(json.dumps(log, indent=1))
