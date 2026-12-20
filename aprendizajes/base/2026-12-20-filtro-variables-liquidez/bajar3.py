"""Series de FRED para las capas que faltaban (banca y volatilidad de tipos)."""
import urllib.request, urllib.parse, json, os, time
UA = {"User-Agent": "GuiverResearch-datos/1.0 (bot; estudio filtro)"}
os.makedirs("datos", exist_ok=True); log = {}; clave = os.environ.get("FRED_API_KEY", "").strip()
for s in ("WLCFLPCL", "DPSACBW027SBOG", "H8B3094NCBA", "NASDAQBANK", "DGS10", "SP500"):
    try:
        q = urllib.parse.urlencode({"series_id": s, "api_key": clave, "file_type": "json", "observation_start": "2017-01-01"})
        js = json.loads(urllib.request.urlopen(urllib.request.Request("https://api.stlouisfed.org/fred/series/observations?" + q, headers=UA), timeout=120).read())
        with open(f"datos/fred_{s}.csv", "w") as f:
            f.write("fecha,valor\n"); f.writelines(f"{o['date']},{o['value']}\n" for o in js["observations"] if o["value"] != ".")
        log[s] = len(js["observations"])
    except Exception as e: log[s] = "ERROR " + str(e)[:80].replace(clave or "~", "***")
    time.sleep(1)
json.dump(log, open("datos/descarga3.json", "w"), indent=1); print(log)
