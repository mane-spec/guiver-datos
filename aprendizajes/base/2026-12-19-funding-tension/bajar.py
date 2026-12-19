"""Histórico de repo y fails (NY Fed, OFR, fiscaldata) a datos/. Fuentes oficiales."""
import urllib.request, json, os, time, csv
UA = {"User-Agent": "GuiverResearch-datos/1.0 (bot; estudio funding)"}
os.makedirs("datos", exist_ok=True); log = {}
def get(u, t=90):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except Exception as e: err = e; time.sleep(3 * (k + 1))
    raise err
NY = "https://markets.newyorkfed.org/api"
# 1. tipos (SOFR, TGCR, BGCR, EFFR, OBFR) por años
filas = []
for a in range(2018, 2027):
    try:
        js = json.loads(get(f"{NY}/rates/all/search.json?startDate={a}-01-01&endDate={a}-12-31"))
        for r in js.get("refRates", []):
            filas.append([r.get("effectiveDate"), r.get("type"), r.get("percentRate"), r.get("percentPercentile1"), r.get("percentPercentile25"),
                          r.get("percentPercentile75"), r.get("percentPercentile99"), r.get("volumeInBillions")])
        log[f"tipos_{a}"] = len(js.get("refRates", []))
    except Exception as e: log[f"tipos_{a}"] = "ERROR " + str(e)[:150]
    time.sleep(1)
with open("datos/nyfed_tipos.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["fecha", "tipo", "tasa", "p1", "p25", "p75", "p99", "volumen_bn"]); w.writerows(sorted(x for x in filas if x[0]))
# 2. operaciones de repo y repo inverso (SRF, ON RRP)
ops = []; muestra = None
for a in range(2019, 2027):
    for u in (f"{NY}/rp/all/all/results/search.json?startDate={a}-01-01&endDate={a}-12-31", f"{NY}/rp/results/search.json?startDate={a}-01-01&endDate={a}-12-31"):
        try:
            js = json.loads(get(u, 180)); lista = (js.get("repo") or {}).get("operations", [])
            if not lista: raise ValueError("sin operaciones")
            if muestra is None: muestra = lista[:3]
            for o in lista:
                ops.append([o.get("operationDate"), o.get("operationType"), o.get("operationMethod"), o.get("term"), o.get("termCalenderDays"),
                            o.get("totalAmtSubmitted"), o.get("totalAmtAccepted"), o.get("releaseTime") or o.get("closeTime")])
            log[f"rp_{a}"] = len(lista); break
        except Exception as e: log[f"rp_{a}"] = "ERROR " + str(e)[:150]
    time.sleep(1)
with open("datos/nyfed_operaciones.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["fecha", "tipo", "metodo", "plazo", "dias", "ofrecido", "aceptado", "hora"]); w.writerows(sorted((x for x in ops if x[0]), key=lambda x: (x[0], str(x[1]), str(x[7]))))
json.dump(muestra, open("datos/nyfed_operaciones_muestra.json", "w"), indent=1)
# 3. fails (OFR, FR 2004)
with open("datos/ofr_fails.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["serie", "fecha", "valor"])
    for mn in ("NYPD-PD_AFtD_T-A", "NYPD-PD_AFtR_T-A", "NYPD-PD_AFtD_TOT-A", "NYPD-PD_AFtR_TOT-A"):
        try:
            js = json.loads(get(f"https://data.financialresearch.gov/v1/series/timeseries?mnemonic={mn}&start_date=2013-01-01"))
            for d, v in js: w.writerow([mn, d, v])
            log[mn] = len(js)
        except Exception as e: log[mn] = "ERROR " + str(e)[:150]
        time.sleep(1)
# 4. TGA diario (Daily Treasury Statement)
filas = []; pag = 1
try:
    while True:
        u = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance"
             f"?filter=record_date:gte:2021-01-01&sort=record_date&page[size]=10000&page[number]={pag}")
        js = json.loads(get(u, 120)); filas += js["data"]
        if pag >= int(js["meta"]["total-pages"]): break
        pag += 1; time.sleep(1)
    cs = sorted({k for r in filas for k in r})
    with open("datos/dts_caja.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cs); w.writeheader(); w.writerows(filas)
    log["dts"] = len(filas)
except Exception as e: log["dts"] = "ERROR " + str(e)[:150]
json.dump(log, open("datos/descarga.json", "w"), indent=1); print(json.dumps(log, indent=1))
