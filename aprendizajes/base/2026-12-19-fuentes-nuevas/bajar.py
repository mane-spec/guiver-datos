"""Baja CFTC TFF, put/call de Cboe y tono de GDELT a datos/. Se ejecuta en GitHub Actions (el contenedor no llega)."""
import urllib.request, io, zipfile, json, time, os, datetime as dt
UA = {"User-Agent": "GuiverResearch-datos/1.0 (bot; estudio fuentes nuevas)"}
os.makedirs("datos", exist_ok=True); log = {}
def get(u, t=120):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
# CFTC TFF futures-only, por años
mercados = ("E-MINI S&P 500", "NASDAQ MINI", "NASDAQ-100 STOCK INDEX (MINI)", "JAPANESE YEN", "AUSTRALIAN DOLLAR", "VIX FUTURES")
filas = []; cab = None
for a in range(2010, 2027):
    ok = False
    for nombre in (f"fut_fin_txt_{a}.zip", f"fin_fut_txt_{a}.zip"):
        try:
            z = zipfile.ZipFile(io.BytesIO(get("https://www.cftc.gov/files/dea/history/" + nombre)))
            txt = z.read(z.namelist()[0]).decode("latin-1").splitlines()
            if cab is None: cab = txt[0]
            filas += [l for l in txt[1:] if any(m in l.upper() for m in mercados)]
            log[f"cftc_{a}"] = nombre; ok = True; break
        except Exception as e: log[f"cftc_{a}_{nombre}"] = str(e)[:120]
    time.sleep(1)
if cab: open("datos/cftc_tff.csv", "w").write(cab + "\n" + "\n".join(filas) + "\n")
# Cboe put/call
for k in ("totalpc", "equitypc", "indexpc", "vixpc"):
    try: open(f"datos/cboe_{k}.csv", "wb").write(get(f"https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/{k}.csv")); log[k] = "ok"
    except Exception as e: log[k] = str(e)[:120]
# GDELT tono y volumen diarios (por años para no pasar el límite)
q = urllib.request.quote('(war OR crisis OR recession OR tariffs OR "central bank" OR selloff OR default) sourcelang:english')
for modo in ("timelinetone", "timelinevolraw"):
    partes = []
    for a in range(2017, 2027):
        u = (f"https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode={modo}&format=json&timelinesmooth=0"
             f"&startdatetime={a}0101000000&enddatetime={a}1231235959")
        for i in range(3):
            try:
                js = json.loads(get(u, 180)); partes += js.get("timeline", [{}])[0].get("data", []); log[f"{modo}_{a}"] = "ok"; break
            except Exception as e: log[f"{modo}_{a}"] = str(e)[:120]; time.sleep(10)
        time.sleep(6)
    with open(f"datos/gdelt_{modo}.csv", "w") as f:
        f.write("fecha,valor\n")
        for p in partes: f.write(f"{p['date'][:8]},{p['value']}\n")
json.dump(log, open("datos/descarga.json", "w"), indent=1); print(json.dumps(log, indent=1))
