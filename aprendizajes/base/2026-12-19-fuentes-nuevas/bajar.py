"""Baja CFTC TFF y put/call de Cboe (python3 bajar.py base) o el tono de GDELT (python3 bajar.py gdelt) a datos/."""
import urllib.request, io, zipfile, json, time, os, sys
UA = {"User-Agent": "GuiverResearch-datos/1.0 (bot; estudio fuentes nuevas)"}
os.makedirs("datos", exist_ok=True); log = {}
def get(u, t=60):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
if sys.argv[1] == "base":
    mercados = ("E-MINI S&P 500", "NASDAQ MINI", "NASDAQ-100 STOCK INDEX (MINI)", "JAPANESE YEN", "AUSTRALIAN DOLLAR", "VIX FUTURES")
    filas = []; cab = None
    for a in range(2010, 2027):
        for nombre in (f"fut_fin_txt_{a}.zip", f"fin_fut_txt_{a}.zip"):
            try:
                z = zipfile.ZipFile(io.BytesIO(get("https://www.cftc.gov/files/dea/history/" + nombre)))
                txt = z.read(z.namelist()[0]).decode("latin-1").splitlines()
                if cab is None: cab = txt[0]
                filas += [l for l in txt[1:] if any(m in l.upper() for m in mercados)]
                log[f"cftc_{a}"] = nombre; break
            except Exception as e: log[f"cftc_{a}_{nombre}"] = str(e)[:120]
    if cab: open("datos/cftc_tff.csv", "w").write(cab + "\n" + "\n".join(filas) + "\n")
    for k in ("totalpc", "equitypc", "indexpc", "vixpc"):
        try: open(f"datos/cboe_{k}.csv", "wb").write(get(f"https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/{k}.csv")); log[k] = "ok"
        except Exception as e: log[k] = str(e)[:120]
    json.dump(log, open("datos/descarga_base.json", "w"), indent=1)
else:
    t0 = time.time()
    q = urllib.request.quote('(war OR crisis OR recession OR tariffs OR selloff) sourcelang:english')
    for modo in ("timelinetone", "timelinevolraw"):
        partes = []
        for a in range(2017, 2027):
            for h in (("0101", "0630"), ("0701", "1231")):
                if time.time() - t0 > 540: log["corte"] = "parado a los 9 minutos"; break
                u = (f"https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode={modo}&format=json&timelinesmooth=0"
                     f"&startdatetime={a}{h[0]}000000&enddatetime={a}{h[1]}235959")
                try:
                    js = json.loads(get(u, 40)); partes += js.get("timeline", [{}])[0].get("data", []); log[f"{modo}_{a}{h[0]}"] = "ok"
                except Exception as e: log[f"{modo}_{a}{h[0]}"] = str(e)[:120]
                time.sleep(6)
        with open(f"datos/gdelt_{modo}.csv", "w") as f:
            f.write("fecha,valor\n")
            for p in partes: f.write(f"{p['date'][:8]},{p['value']}\n")
        if time.time() - t0 > 540: break
    json.dump(log, open("datos/descarga_gdelt.json", "w"), indent=1)
print(json.dumps(log, indent=1))
