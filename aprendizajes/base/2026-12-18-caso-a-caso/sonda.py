#!/usr/bin/env python3
"""Sonda de fuentes para la fase 1 (datos en primera publicación). Solo comprueba qué URLs responden y guarda muestras."""
import json, os, re, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(AQUI, "sonda"); os.makedirs(D, exist_ok=True)
UA = "GuiverResearch-datos/1.0 (+github actions; estudio caso a caso)"
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60)
        b = r.read(); return r.status, b
    except Exception as e: return str(e)[:120], b""
URLS = {
 "fredgraph_vintage": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=PAYEMS&vintage_date=2018-03-01",
 "alfredgraph_vintage": "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=PAYEMS&vintage_date=2018-03-01",
 "alfred_series_page": "https://alfred.stlouisfed.org/series?seid=PAYEMS",
 "philly_employ_page": "https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/employ",
 "philly_cpi_page": "https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/cpi",
 "philly_rtdsm_page": "https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/real-time-data-set-for-macroeconomists",
 "gpr_daily": "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls",
 "gpr_page": "https://www.matteoiacoviello.com/gpr.htm",
 "cleveland_nowcast": "https://www.clevelandfed.org/indicators-and-data/inflation-nowcasting",
 "fred_epu": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXD&cosd=2024-01-01",
 "fred_philly_pmi": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GACDFSA066MSFRBPHI&cosd=2024-01-01",
 "fred_empire": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GACDISA066MSFRBNY&cosd=2024-01-01",
}
out = {}
for k, u in URLS.items():
    s, b = get(u); txt = b[:400].decode("utf-8", "replace")
    links = sorted(set(re.findall(rb'href="([^"]+\.(?:xlsx|xls|csv|txt|json)[^"]*)"', b)))[:60]
    out[k] = {"url": u, "status": s, "bytes": len(b), "inicio": txt, "enlaces_datos": [l.decode("utf-8", "replace") for l in links]}
    if b and len(b) < 3_000_000: open(os.path.join(D, k + (".html" if b.lstrip()[:1] == b"<" else ".bin")), "wb").write(b)
json.dump(out, open(os.path.join(AQUI, "sonda.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: [v["status"], v["bytes"], len(v["enlaces_datos"])] for k, v in out.items()}, indent=1))
