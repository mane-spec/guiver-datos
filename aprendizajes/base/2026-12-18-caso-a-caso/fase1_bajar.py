#!/usr/bin/env python3
"""Fase 1: datos tal como se conocían. Para cada evento (IPC, empleo, FOMC 2006-2026) baja de FRED la vintage de la víspera
(D-1) y la del día (D) de las series macro revisables, más las series diarias/semanales completas y el GPR.
Reanudable: guarda cada vintage en datos/vint/AAAA-MM-DD.csv y salta las que ya existen; corta a los 38 minutos."""
import csv, json, os, time, datetime as dt, urllib.request, urllib.parse
AQUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(AQUI, "datos"); V = os.path.join(D, "vint")
os.makedirs(V, exist_ok=True)
UA = "GuiverResearch-datos/1.0 (+github actions; estudio caso a caso)"
CAL = os.path.join(AQUI, "..", "2026-12-18-datos-opciones-calendario", "calendario_eventos.json")
# revisables (mensuales/semanales) -> vintage por fecha
REVISABLES = ["CPIAUCSL", "CPILFESL", "PCEPILFE", "PAYEMS", "UNRATE", "CES0500000003", "INDPRO", "RSAFS", "UMCSENT",
              "CFNAI", "HOUST", "ICSA", "PCEC96", "DGORDER"]
# diarias/semanales casi sin revisión -> serie actual completa
ACTUALES = ["DGS2", "DGS10", "DGS3MO", "DTB3", "DFF", "DFEDTAR", "DFEDTARU", "DFEDTARL", "VIXCLS", "T10YIE", "T5YIFR",
            "WALCL", "WTREGEN", "RRPONTSYD", "NFCI", "ANFCI", "STLFSI4", "USEPUINDXD", "DTWEXBGS", "DTWEXB", "DCOILWTICO",
            "ECBDFR", "BAA10Y", "T10Y2Y", "NASDAQCOM", "GACDFSA066MSFRBPHI", "GACDISA066MSFRBNY", "IR3TIB01DEM156N",
            "IRLTLT01DEM156M", "TOTCI", "M2SL", "SAHMREALTIME"]
INICIO = time.time(); LIMITE = 38 * 60
def get(u, intentos=4):
    for i in range(intentos):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90).read()
        except Exception as e:
            print("reintento", u[:110], e); time.sleep(4 * (i + 1))
    return None
def fredgraph(ids, **kw):
    q = {"id": ",".join(ids), **kw}
    return get("https://fred.stlouisfed.org/graph/fredgraph.csv?" + urllib.parse.urlencode(q, safe=","))
def main():
    # 1) series actuales completas
    for s in ACTUALES + ["GPR"]:
        p = os.path.join(D, f"{s}.csv" if s != "GPR" else "gpr_daily.xls")
        if os.path.exists(p): continue
        b = get("https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls") if s == "GPR" else fredgraph([s], cosd="1995-01-01")
        if b: open(p, "wb").write(b); print("ok", s)
        else: print("FALLO", s)
    # 2) vintages
    cal = json.load(open(CAL))
    ev = sorted({f for k in ("cpi", "nfp", "fomc") for f in cal[k] if "2006-01-01" <= f <= "2026-12-17"})
    fechas = sorted({(dt.date.fromisoformat(f) - dt.timedelta(days=1)).isoformat() for f in ev} | set(ev))
    hechas = 0
    for f in fechas:
        p = os.path.join(V, f + ".csv")
        if os.path.exists(p): continue
        if time.time() - INICIO > LIMITE: print("corte por tiempo; faltan", len([x for x in fechas if not os.path.exists(os.path.join(V, x + '.csv'))])); break
        cosd = (dt.date.fromisoformat(f) - dt.timedelta(days=4 * 366)).isoformat()
        b = fredgraph(REVISABLES, vintage_date=f, cosd=cosd, coed=f)
        if b and b.startswith(b"observation_date"): open(p, "wb").write(b); hechas += 1
        else: print("FALLO vintage", f)
        time.sleep(0.4)
    faltan = [x for x in fechas if not os.path.exists(os.path.join(V, x + ".csv"))]
    json.dump({"eventos": len(ev), "vintages": len(fechas), "hechas_ahora": hechas, "faltan": len(faltan)},
              open(os.path.join(AQUI, "fase1_estado.json"), "w"), indent=1)
    print("hechas", hechas, "faltan", len(faltan))
if __name__ == "__main__": main()
