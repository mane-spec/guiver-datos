"""Datos para la ronda de transmisión: OFR (FSI, repo por segmento, repo patrocinado), NY Fed primary dealers, Cboe, FRED (IOER) y calendario del Tesoro."""
import urllib.request, urllib.parse, json, os, time, csv
UA = {"User-Agent": "GuiverResearch-datos/1.0 (bot; estudio funding)"}
os.makedirs("datos", exist_ok=True); log = {}
def get(u, t=120):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except Exception as e: err = e; time.sleep(3 * (k + 1))
    raise err
def guarda(nombre, u):
    try: b = get(u); open("datos/" + nombre, "wb").write(b); log[nombre] = len(b)
    except Exception as e: log[nombre] = "ERROR " + str(e)[:150]
guarda("ofr_fsi.csv", "https://www.financialresearch.gov/financial-stress-index/data/fsi.csv")
filas = []
for m in ("REPO-TRI_AR_OO-P", "REPO-TRIV1_AR_OO-P", "REPO-GCF_AR_OO-P", "REPO-DVP_AR_OO-P", "REPO-TRI_TV_OO-P", "REPO-GCF_TV_OO-P", "REPO-DVP_TV_OO-P"):
    try:
        js = json.loads(get(f"https://data.financialresearch.gov/v1/series/timeseries?mnemonic={m}&start_date=2018-01-01")); filas += [[m, d, v] for d, v in js]; log[m] = len(js)
    except Exception as e: log[m] = "ERROR " + str(e)[:150]
    time.sleep(1)
for m in ("FICC-SPONSORED_REPO_VOL", "FICC-SPONSORED_REVREPO_VOL"):
    try:
        js = json.loads(get(f"https://data.financialresearch.gov/hf/v1/series/timeseries?mnemonic={m}&start_date=2018-01-01")); filas += [[m, d, v] for d, v in js]; log[m] = len(js)
    except Exception as e: log[m] = "ERROR " + str(e)[:150]
    time.sleep(1)
with open("datos/ofr_repo.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["serie", "fecha", "valor"]); w.writerows(filas)
guarda("nyfed_pd.json", "https://markets.newyorkfed.org/api/pd/get/PDPOSGS-B_PDSORA-UTSETTOT_PDSIRRA-UTSETTOT_PDFTD-USTET_PDFTR-USTET.json")
for i in ("COR3M", "VXTLT", "VIX3M", "VIX"): guarda(f"cboe_{i}.csv", f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{i}_History.csv"); time.sleep(1)
guarda("tesoro_calendario.xml", "https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.xml")
clave = os.environ.get("FRED_API_KEY", "").strip()
for s in ("IOER", "WRESBAL", "BAMLH0A0HYM2", "BAMLC0A0CM"):
    try:
        q = urllib.parse.urlencode({"series_id": s, "api_key": clave, "file_type": "json", "observation_start": "2017-01-01"})
        js = json.loads(get("https://api.stlouisfed.org/fred/series/observations?" + q))
        with open(f"datos/fred_{s}.csv", "w") as f:
            f.write("fecha,valor\n"); f.writelines(f"{o['date']},{o['value']}\n" for o in js["observations"] if o["value"] != ".")
        log["fred_" + s] = len(js["observations"])
    except Exception as e: log["fred_" + s] = "ERROR " + str(e)[:80].replace(clave or "~", "***")
json.dump(log, open("datos/descarga2.json", "w"), indent=1); print(log)
